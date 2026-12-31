"""What the GTM agent talks to. It asks for the next jobs, does them and hands them in.

    python -m factory.agent pick   FOLDER ids.json
    python -m factory.agent start  FOLDER companies.json
    python -m factory.agent next   FOLDER
    python -m factory.agent submit FOLDER answers.json --by NAME
    python -m factory.agent exam   FOLDER exam.json answers.json --by NAME
    python -m factory.agent check  FOLDER kept.json verdicts.json --by NAME
    python -m factory.agent note   FOLDER company_id
    python -m factory.agent report FOLDER

The agent never moves a company itself. The gates do.
"""
import argparse
import fcntl
import hashlib
import json
import re
from pathlib import Path

from . import find, gates, rank
from .line import Line

HERE = Path(__file__).parents[1]
JOBS = {
    "contact": "Pick the person who runs operations, or the owner. Return id, title and company_id. "
               "Return {} if nobody fits.",
    "write": "Write the email. Follow agent/WRITER.md. Return subject, body and claims, or {\"skip\": reason}.",
    "judge": "Judge the email. Follow agent/JUDGE.md. Return pass (true or false) and why. "
             "Must not be the agent that wrote it.",
}


def load(path, default):
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else default


def save(path, data):
    tmp = Path(f"{path}.tmp")
    tmp.write_text(json.dumps(data, indent=1))
    tmp.replace(path)


def customer_lines():
    """What the reader makes, the reason, the line and its source, from agent/CUSTOMERS.md."""
    rows = [[x.strip() for x in line.strip("|\n").split("|")]
            for line in (HERE / "agent/CUSTOMERS.md").read_text().splitlines() if "[story](" in line]
    return [(makes, why, line, re.search(r"\((.+)\)", link).group(1)) for makes, why, line, link in rows]


class Agent:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.policy = load(HERE / "policy.json", None)
        self.evidence = load(self.folder / "evidence.json", {})
        self.answers = load(self.folder / "answers.json", {})
        self.rules = hashlib.sha256(b"".join(
            (HERE / f).read_bytes() for f in ("policy.json", "agent/JUDGE.md", "agent/mistakes.json"))).hexdigest()
        if (self.evidence.get("judge") or {}).get("rules") != self.rules:
            self.evidence.pop("judge", None)
        self.line = Line(self.folder, self.policy, self.evidence)

    def _workers(self):
        def handed_in(station):
            def work(company, data, repairs):
                a = self.answers.get(f"{company}|{station}|{repairs}")
                if a and station == "judge" and a.get("rules") != self.rules:
                    return None
                return a and a["answer"]
            return work
        w = {s: handed_in(s) for s in JOBS}
        # There is no real sender yet. Live mode would stop here, on purpose.
        w["send"] = lambda *a: None
        return w

    def start(self, companies):
        """Add companies. One bad row doesn't block the others, and it is always reported."""
        customers = [find._words(n) for n in self.policy["find"]["customers"]]
        sites = {find.site(json.loads(d).get("domain")): c
                 for c, d in self.line.db.execute("SELECT company, data FROM item")}
        refused = []
        for c in companies:
            if not isinstance(c, dict) or not all(c.get(k) for k in ("id", "name", "batch")):
                refused.append(f"needs id, name and batch: {str(c)[:60]}")
                continue
            cid, name, web = gates.same_id(c["id"]), str(c["name"]), find.site(c.get("domain"))
            facts, people = c.get("facts"), c.get("people", [])
            if any(find._words(name)[:len(n)] == n for n in customers):
                refused.append(f"{name}: Formic customer")
            elif not web:
                refused.append(f"{name}: no website")
            elif sites.get(web, cid) != cid:
                refused.append(f"{name}: website already in this campaign")
            elif not isinstance(facts, dict) or not facts or not all(
                    isinstance(f, dict) and all(isinstance(f.get(k), str) and f[k].strip() for k in ("quote", "url")) for f in facts.values()):
                refused.append(f'{name}: facts must look like {{"C1": {{"quote": "", "url": ""}}}}')
            elif not isinstance(people, list) or not all(isinstance(p, dict) for p in people):
                refused.append(f"{name}: people must be a list of id, title and company_id")
            else:
                sites[web] = cid
                self.line.add(c["id"], {k: v for k, v in c.items() if k != "id"})
        return {"refused": refused}

    def pick(self, ids, size=10):
        """Choose the companies for this run. Random while the ranking has not passed its test."""
        return [c for c, _ in rank.pick_batch({gates.same_id(i): 0 for i in ids}, size, 0, False, str(self.folder.name))]

    def next(self):
        """Move everything that can move, then list the jobs that are left."""
        out = self.line.run(self._workers())
        jobs = []
        for company, station, repairs, raw in self.line.db.execute(
                "SELECT company, station, repairs, data FROM item ORDER BY rowid").fetchall():
            if out["stopped"] or station not in JOBS:
                continue
            if station == "judge" and not gates.judge_passed(self.policy, self.evidence):
                continue
            d = json.loads(raw)
            job = {"company": company, "station": station, "try": repairs, "task": JOBS[station],
                   "name": d.get("name")}
            if station == "contact":
                job["people"] = d.get("people", [])
            else:
                job["facts"] = d["facts"]
            if station == "write":
                job["title"] = d["contact"]["title"]
                if d.get("fix"):
                    job["fix"], job["last"] = d["fix"], d.get("draft")
            if station == "judge":
                job["email"] = {k: d["draft"].get(k) for k in ("subject", "body")}
                job["email"]["claims"] = [{k: c.get(k) for k in ("text", "fact")} for c in d["draft"]["claims"]]
            jobs.append(job)
        return {"stopped": out["stopped"], "judge_exam_needed": not gates.judge_passed(self.policy, self.evidence),
                "jobs": jobs}

    def submit(self, answers, by):
        """Accept answers only for jobs that are open now. A judge may not judge its own email."""
        if not by:
            raise SystemExit("say who did the work: --by NAME")
        jobs = self.next()["jobs"]
        open_jobs = {(j["company"], j["station"]): j["try"] for j in jobs}
        people = {j["company"]: {gates.same_id(p.get("id")): p for p in j.get("people", [])} for j in jobs}
        refused = []
        for a in answers:
            if not isinstance(a, dict) or not {"company", "station", "try", "answer"} <= a.keys():
                refused.append(f"needs company, station, try and answer: {str(a)[:60]}")
                continue
            company, station, answer = gates.same_id(a["company"]), str(a["station"]), a["answer"]
            if not isinstance(answer, dict):
                refused.append(f"{company} {station}: the answer must be an object")
                continue
            if (company, station) not in open_jobs:
                refused.append(f"{company} {station}: not an open job")
                continue
            n = open_jobs[company, station]
            if a["try"] != n:
                refused.append(f"{company} {station}: answer is for try {a['try']}, open try is {n}")
                continue
            if station == "contact" and answer:
                answer = people[company].get(gates.same_id(answer.get("id")))
                if not answer:
                    refused.append(f"{company}: that person is not in the job's list")
                    continue
            if station == "judge":
                if by != self.evidence["judge"].get("by"):
                    refused.append(f"{company}: only the judge that passed the exam may judge")
                    continue
                if self.answers.get(f"{company}|write|{n}", {}).get("by") == by:
                    refused.append(f"{company}: the writer may not judge its own email")
                    continue
            self.answers[f"{company}|{station}|{n}"] = {"by": by, "rules": self.rules, "answer": answer}
        save(self.folder / "answers.json", self.answers)
        return {"refused": refused, **self.next()}

    def exam(self, exam, answers, by):
        """Grade the judge. The code writes the score, never the agent."""
        said = {str(a["id"]): a.get("pass") for a in answers}
        bad = [str(e["id"]) for e in exam if e["bad"]]
        good = [str(e["id"]) for e in exam if not e["bad"]]
        seen = {gates.squash(str((e.get("email") or {}).get("body"))) for e in exam if e["bad"]}
        if missing := [m["what"] for m in load(HERE / "agent/mistakes.json", [])
                       if m["caught_by"] == "second agent" and gates.squash(m["email"]["body"]) not in seen]:
            raise SystemExit(f"the exam must include past mistakes, add: {missing}")
        if not by or len(set(bad)) < 8 or len(set(good)) < 8 or len(set(bad + good)) < len(exam):
            raise SystemExit("an exam needs --by and at least 8 good and 8 bad emails, each with its own id")
        self.evidence["judge"] = {
            "by": by, "rules": self.rules, "questions": len(exam),
            "planted_errors_caught": sum(said.get(i) is False for i in bad) / len(bad),
            "good_drafts_passed": sum(said.get(i) is True for i in good) / len(good)}
        save(self.folder / "evidence.json", self.evidence)
        return {**self.evidence["judge"], "passed": gates.judge_passed(self.policy, self.evidence)}

    def check(self, kept, verdicts, by):
        """Count the company check. Every kept company needs a verdict; only "right" is right.
        Every try is saved, so a failed test can't be hidden by a later one."""
        if not by:
            raise SystemExit("say who judged: --by NAME")
        said = {gates.same_id(v["id"]): v.get("verdict") for v in verdicts}
        ids = {gates.same_id(k) for k in kept}
        if missing := ids - said.keys():
            raise SystemExit(f"{len(missing)} kept companies have no verdict")
        self.evidence["check"] = {"right": sum(said[i] == "right" for i in ids), "of": len(ids), "by": by}
        self.evidence.setdefault("check_tries", []).append(self.evidence["check"])
        save(self.folder / "evidence.json", self.evidence)
        return self.evidence["check"]

    def note(self, company):
        """One page for the sales rep. Code puts it together from what is saved, so nothing is made up."""
        row = self.line.db.execute("SELECT data FROM item WHERE company=? AND station='done'",
                                   (gates.same_id(company),)).fetchone()
        if not row:
            raise SystemExit("no checked email for this company")
        d = json.loads(row[0])
        stopped = {r[0] for r in self.line.db.execute("SELECT id FROM stopped")}
        if stopped & (gates.marks(d["contact"]) | {gates.same_id(company)}):
            raise SystemExit("they asked us to stop")
        email, reason, story = d["draft"], None, None
        for makes, why, line, link in customer_lines():
            if gates.squash(line) in gates.squash(email["body"]):
                reason, story = why, f"{line} ({link})"
        asks = sorted(self.policy["call_questions"], key=lambda q: q["reason"] != reason)
        out = [f"# {d['name']}", "", f"Write to or call: {d['contact']['title']}", "",
               "## Why this company", "", "Its website says:", ""]
        out += [f"- \"{f['quote']}\" ({f['url']})" for f in d["facts"].values()]
        out += ["", "## What the email said", "", f"**{email['subject']}**", "", email["body"], ""]
        if story:
            out += ["## The Formic customer in the email", "", story, ""]
        out += ["## What to ask", ""] + [f"{i}. {q['ask']}" for i, q in enumerate(asks, 1)]
        out += [f"{len(asks) + 1}. Who else has to say yes?", "", "## What we don't know", "",
                "Unless it's quoted above, we don't know if they already have robots, how many people stack "
                "or what they can spend. Ask, don't assume.", ""]
        return "\n".join(out)

    def report(self):
        rows = dict(self.line.db.execute("SELECT station, COUNT(*) FROM item GROUP BY station").fetchall())
        names = {c: json.loads(d).get("name") or c for c, d in self.line.db.execute("SELECT company, data FROM item")}
        return {
            "companies": len(names), "passed_every_check": [names[c] for c, in self.line.db.execute(
                "SELECT company FROM item WHERE station='done' ORDER BY rowid")],
            "for_a_person": [{"company": names[c], "stopped_at": s, "why": w} for c, s, w in self.line.exceptions()],
            "sent_back": [{"company": names[c], "why": w} for c, w in self.line.db.execute(
                "SELECT company, why FROM log WHERE station IN ('code_check','judge') "
                "AND result IN ('repair','exception') ORDER BY rowid")],
            "still_open": sum(v for k, v in rows.items() if k not in ("done", "exception")),
            "really_sent": self.line.counts()["sent"],
            "why_nothing_is_sent": gates.live_blockers(self.policy, self.evidence),
            "line_stopped": self.line.why_stopped()}


def main(argv=None):
    p = argparse.ArgumentParser(prog="factory.agent")
    p.add_argument("command", choices=["pick", "start", "next", "submit", "exam", "check", "note", "report"])
    p.add_argument("folder")
    p.add_argument("files", nargs="*")
    p.add_argument("--by", default="")
    a = p.parse_args(argv)
    Path(a.folder).mkdir(parents=True, exist_ok=True)
    lock = open(Path(a.folder) / ".lock", "w")
    fcntl.flock(lock, fcntl.LOCK_EX)
    agent = Agent(a.folder)
    if a.command == "pick":
        out = agent.pick(load(a.files[0], None))
    elif a.command == "start":
        out = {**agent.start(load(a.files[0], None)), **agent.next()}
    elif a.command == "submit":
        out = agent.submit(load(a.files[0], None), a.by)
    elif a.command == "exam":
        out = agent.exam(load(a.files[0], None), load(a.files[1], None), a.by)
    elif a.command == "check":
        out = agent.check(load(a.files[0], None), load(a.files[1], None), a.by)
    elif a.command == "note":
        print(agent.note(a.files[0]))
        return
    else:
        out = getattr(agent, a.command)()
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
