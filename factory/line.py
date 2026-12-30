"""The line: moves each company one station at a time and records every step.

Agents do the reading and writing. This code decides what may move on.
Use one folder for the whole campaign: stop requests and past emails live in it.
"""
import copy
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

from . import gates
from .gates import same_id

NEXT = {"contact": "write", "write": "code_check", "code_check": "judge", "judge": "send"}


class Wait(Exception):
    """The work is not ready. The company stays where it is and shows up as waiting."""


class Refuse(Exception):
    """A gate said no."""


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class Line:
    def __init__(self, folder, policy, evidence):
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.policy, self.evidence = policy, evidence
        self.db = sqlite3.connect(self.folder / "line.db")
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS item(company TEXT PRIMARY KEY, station TEXT, repairs INT, data TEXT);
            CREATE TABLE IF NOT EXISTS log(at TEXT, company TEXT, station TEXT, result TEXT, why TEXT);
            CREATE TABLE IF NOT EXISTS outbox(
                company TEXT PRIMARY KEY, contact TEXT UNIQUE, address TEXT UNIQUE, mode TEXT, status TEXT, at TEXT, email TEXT);
            CREATE TABLE IF NOT EXISTS stopped(id TEXT PRIMARY KEY);
            CREATE TABLE IF NOT EXISTS approved(digest TEXT PRIMARY KEY, at TEXT);
        """)

    # ---- records
    def add(self, company, data):
        """Adding the same company twice changes nothing."""
        if not data.get("facts") or not data.get("batch"):
            raise ValueError("a company needs facts and a batch")
        self.db.execute("INSERT OR IGNORE INTO item VALUES(?,'contact',0,?)", (same_id(company), json.dumps(data)))
        self.db.commit()

    def stop_contact(self, contact_or_company):
        """Takes a contact id, an email address or a company id."""
        self.db.execute("INSERT OR IGNORE INTO stopped VALUES(?)", (same_id(contact_or_company),))
        self.db.commit()

    def end_practice(self):
        """Clear practice emails and start those companies again. Stop requests stay."""
        self.db.execute("UPDATE item SET station='contact', repairs=0 WHERE company IN "
                        "(SELECT company FROM outbox WHERE mode='shadow')")
        self.db.execute("DELETE FROM outbox WHERE mode='shadow'")
        self.db.commit()

    def report(self, company, event):
        """Record what happened after sending: bounced or complaint."""
        if event not in ("bounced", "complaint"):
            raise ValueError(event)
        self._log(same_id(company), "after", event)
        self.db.commit()

    def to_approve(self, batch):
        """The emails waiting for a yes, exactly as they would go out."""
        out = []
        for company, raw in self.db.execute("SELECT company, data FROM item WHERE station='send'").fetchall():
            data = json.loads(raw)
            if data["batch"] == batch:
                email = self._email(data)
                out.append({"digest": self._digest(company, data, email), "company": company, "email": email})
        return out

    def approve(self, seen):
        """One yes covers the emails a person was shown. A changed or later email needs a new yes."""
        for e in seen:
            self.db.execute("INSERT OR IGNORE INTO approved VALUES(?,?)", (e["digest"], now()))
        self.db.commit()

    def _email(self, data):
        """Only the checked subject and body, plus the footer. Nothing else a writer adds gets out."""
        sender = self.policy["sender"]
        footer = "\n".join(x for x in (sender["opt_out_line"], sender["postal_address"]) if x.strip())
        return {"subject": data["draft"]["subject"], "body": f"{data['draft']['body']}\n\n{footer}".strip()}

    @staticmethod
    def _digest(company, data, email):
        exact = json.dumps([company, data["contact"], email], sort_keys=True)
        return hashlib.sha256(exact.encode()).hexdigest()

    def _log(self, company, station, result, why=""):
        self.db.execute("INSERT INTO log VALUES(?,?,?,?,?)", (now(), company, station, result, why))

    def _move(self, company, station, repairs, data, came_from, result, why=""):
        self.db.execute("UPDATE item SET station=?, repairs=?, data=? WHERE company=?",
                        (station, repairs, json.dumps(data), company))
        self._log(company, came_from, result, why)
        self.db.commit()

    def counts(self):
        def one(q, *a):
            return self.db.execute(q, a).fetchone()[0]
        recent = "SELECT result FROM log WHERE (station='judge' AND result='pass') OR " \
                 "(station IN ('code_check','judge') AND result='exception') ORDER BY rowid DESC LIMIT ?"
        n = self.policy["stop"]["last_drafts"]
        return {
            "drafts": one(f"SELECT COUNT(*) FROM ({recent})", n),
            "failed": one(f"SELECT COUNT(*) FROM ({recent}) WHERE result='exception'", n),
            "broken": one("SELECT COUNT(DISTINCT company) FROM log WHERE why LIKE 'broke:%'"),
            "sent": one("SELECT COUNT(*) FROM outbox WHERE mode='live'"),
            "bounced": one("SELECT COUNT(DISTINCT company) FROM log WHERE result='bounced'"),
            "complaints": one("SELECT COUNT(DISTINCT company) FROM log WHERE result='complaint'"),
        }

    def exceptions(self):
        return self.db.execute(
            "SELECT i.company, l.station, l.why FROM item i JOIN log l ON l.company=i.company "
            "AND l.result='exception' WHERE i.station='exception' ORDER BY i.company").fetchall()

    # ---- running
    def why_stopped(self):
        reasons = gates.must_stop(self.counts(), self.policy["stop"])
        if self.policy["mode"] != "shadow" and self.db.execute(
                "SELECT 1 FROM outbox WHERE mode='shadow'").fetchone():
            reasons.append("the practice run has not been ended")
        if (self.folder / "STOP").exists():
            reasons.append("STOP file is present")
        return reasons

    def run(self, workers):
        """Move every company as far as it can go. Safe to run again."""
        waiting = {}
        for (company,) in self.db.execute("SELECT company FROM item ORDER BY rowid").fetchall():
            while True:
                if reasons := self.why_stopped():
                    return {"stopped": reasons, "waiting": waiting}
                station, repairs, raw = self.db.execute(
                    "SELECT station, repairs, data FROM item WHERE company=?", (company,)).fetchone()
                if station in ("done", "exception"):
                    break
                data = json.loads(raw)
                try:
                    if station == "send":
                        self._send(company, repairs, data, workers)
                    else:
                        self._work(company, station, repairs, data, workers)
                        self._move(company, NEXT[station], repairs, data, station, "pass")
                except Wait as w:
                    waiting[company] = f"{station}: {w}"
                    break
                except Refuse as r:
                    self._refuse(company, station, repairs, data, str(r))
                except Exception as e:  # one broken company must not block the others
                    self._move(company, "exception", repairs, data, station, "exception", f"broke: {e!r}"[:200])
        return {"stopped": [], "waiting": waiting}

    def _refuse(self, company, station, repairs, data, why):
        """Send back for repair, or to the exception list when repairs run out."""
        if station in ("code_check", "judge") and repairs < self.policy["max_repairs"]:
            data["fix"] = why
            self._move(company, "write", repairs + 1, data, station, "repair", why)
        else:
            self._move(company, "exception", repairs, data, station, "exception", why)

    def _ask(self, workers, name, company, data, repairs):
        """Workers get a copy. Only what they return is kept."""
        answer = workers[name](company, copy.deepcopy(data), repairs)
        if answer is None:
            raise Wait(f"no {name} result yet")
        if not isinstance(answer, dict):
            raise Refuse(f"{name} gave no usable answer")
        try:
            return json.loads(json.dumps(answer, ensure_ascii=False).encode())
        except (TypeError, ValueError):
            raise Refuse(f"{name} gave an answer that cannot be saved") from None

    def _check_contact(self, company, person):
        stopped = {r[0] for r in self.db.execute("SELECT id FROM stopped")}
        rows = self.db.execute("SELECT company, contact, address FROM outbox").fetchall()
        people = {x for r in rows for x in r[1:] if x}
        if p := gates.contact(person, company, stopped, {r[0] for r in rows}, people):
            raise Refuse("; ".join(p))

    def _work(self, company, station, repairs, data, workers):
        if station == "contact":
            person = self._ask(workers, "contact", company, data, repairs)
            self._check_contact(company, person)
            data["contact"] = person
        elif station == "write":
            draft = self._ask(workers, "write", company, data, repairs)
            if draft.get("skip"):
                raise Refuse(f"writer would not write: {draft['skip']}")
            data["draft"] = draft
        elif station == "code_check":
            if p := gates.message(data["draft"], data["facts"], self.policy["message"]):
                raise Refuse("; ".join(p))
        elif station == "judge":
            if not gates.judge_passed(self.policy, self.evidence):
                raise Wait("judge has not passed its own test")
            verdict = self._ask(workers, "judge", company, data, repairs)
            if verdict.get("pass") is not True:
                raise Refuse(str(verdict.get("why") or "judge gave no clear pass"))

    def _send(self, company, repairs, data, workers):
        row = self.db.execute("SELECT status FROM outbox WHERE company=?", (company,)).fetchone()
        if row:
            raise Refuse(f"a send was started before and its status is {row[0]}: check by hand")
        self._check_contact(company, data["contact"])
        blockers, email = gates.live_blockers(self.policy, self.evidence), self._email(data)
        live = self.policy["mode"] != "shadow"
        if live and blockers:
            raise Wait("; ".join(blockers))
        if live and not gates.ADDRESS.fullmatch(str(data["contact"].get("email") or "")):
            raise Refuse("no plain email address")
        if live and gates.needs_yes(self.policy, self.evidence, data.get("picked")) and not self.db.execute(
                "SELECT 1 FROM approved WHERE digest=?", (self._digest(company, data, email),)).fetchone():
            raise Wait("needs a yes for its batch")
        # Record first, then send. A crash is checked by hand; it never sends twice.
        who = data["contact"]
        self.db.execute("INSERT INTO outbox VALUES(?,?,?,?,?,?,?)", (
            company, same_id(who["id"]), same_id(who["email"]) if who.get("email") else None,
            "live" if live else "shadow", "started" if live else "not sent", now(), json.dumps(email)))
        self.db.commit()
        if live:
            if workers["send"](company, copy.deepcopy(who), dict(email)) is not True:
                raise Refuse("the sender did not confirm: check by hand")
            self.db.execute("UPDATE outbox SET status='sent' WHERE company=?", (company,))
        self._move(company, "done", repairs, data, "send", "live" if live else "shadow", "; ".join(blockers))
