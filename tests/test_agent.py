"""The agent may do the work. It may not wave itself through."""
import json
from pathlib import Path

import pytest

from factory import find, gates
from factory.agent import Agent, customer_lines

FACTS = {"f1": {"quote": "We bake 40 kinds of crackers in our Ohio plant.", "url": "https://example.com/about"}}
DRAFT = {"subject": "Crackers and pallets", "body": "Formic rents robots at one fixed monthly price, with no upfront cost. "
         "You bake 40 kinds of crackers in Ohio. Who stacks the boxes?",
         "claims": [{"text": "You bake 40 kinds of crackers in Ohio", "fact": "f1"}]}
HERE = Path(__file__).parents[1]
MISTAKES = json.loads((HERE / "agent/mistakes.json").read_text())
MISSED = [m["email"] for m in MISTAKES if m["caught_by"] == "second agent"]
EXAM = [{"id": i, "bad": i <= 8, "email": MISSED[i - 1] if i <= len(MISSED) else {}} for i in range(1, 17)]
RIGHT = [{"id": i, "pass": i > 8} for i in range(1, 17)]
PERSON = {"id": "p1", "title": "VP Operations", "company_id": "c1"}
CRACKERS = {"id": "c1", "name": "Crackers", "domain": "crackers.example", "facts": FACTS, "batch": "b", "people": [PERSON]}


def ready(tmp_path, judge="judge"):
    a = Agent(tmp_path)
    a.start([CRACKERS])
    if judge:
        a.exam(EXAM, RIGHT, judge)
    give(a, "contact", PERSON, "finder")
    return a


def give(a, station, answer, by, n=None):
    if n is None:
        n = next((j["try"] for j in a.next()["jobs"]), 0)
    return a.submit([{"company": "c1", "station": station, "try": n, "answer": answer}], by)


def test_whole_run_and_nothing_is_sent(tmp_path):
    a = ready(tmp_path)
    give(a, "write", DRAFT, "writer")
    give(a, "judge", {"pass": True}, "judge")
    r = a.report()
    assert (r["passed_every_check"], r["really_sent"], r["still_open"]) == (["Crackers"], 0, 0)


def test_station_cannot_be_skipped(tmp_path):
    a = ready(tmp_path)
    assert "not an open job" in give(a, "judge", {"pass": True}, "judge")["refused"][0]
    assert a.report()["passed_every_check"] == []


def test_writer_cannot_judge_itself(tmp_path):
    a = ready(tmp_path, judge="writer")
    give(a, "write", DRAFT, "writer")
    assert "own email" in give(a, "judge", {"pass": True}, "writer")["refused"][0]


def test_only_the_judge_that_passed_may_judge(tmp_path):
    a = ready(tmp_path)
    give(a, "write", DRAFT, "writer")
    assert "passed the exam" in give(a, "judge", {"pass": True}, "someone else")["refused"][0]


def test_no_judge_jobs_before_the_exam_is_passed(tmp_path):
    a = ready(tmp_path, judge=None)
    out = give(a, "write", DRAFT, "writer")
    assert out["judge_exam_needed"] and out["jobs"] == []
    assert not a.exam(EXAM, [{**x, "pass": True} for x in RIGHT], "judge")["passed"]
    assert a.exam(EXAM, RIGHT, "judge")["passed"]
    assert a.next()["jobs"][0]["station"] == "judge"


def test_judge_does_not_see_earlier_tries(tmp_path):
    a = ready(tmp_path)
    give(a, "write", {**DRAFT, "claims": []}, "writer")
    job = give(a, "write", DRAFT, "writer")["jobs"][0]
    assert job["station"] == "judge" and "fix" not in job and "last" not in job


def test_repair_job_says_what_was_wrong(tmp_path):
    a = ready(tmp_path)
    job = give(a, "write", {**DRAFT, "claims": []}, "writer")["jobs"][0]
    assert job["station"] == "write" and job["try"] == 1 and "no sourced fact" in job["fix"]


def test_work_survives_a_restart(tmp_path):
    give(ready(tmp_path), "write", DRAFT, "writer")
    assert Agent(tmp_path).next()["jobs"][0]["station"] == "judge"


def test_agent_cannot_fake_the_check_score(tmp_path):
    a = ready(tmp_path)
    give(a, "write", DRAFT, "writer")
    give(a, "judge", {"pass": True}, "judge")
    assert any("company check has 0 of 0" in w for w in a.report()["why_nothing_is_sent"])
    assert json.loads((tmp_path / "evidence.json").read_text()).keys() == {"judge"}


def test_company_check_is_counted_by_code(tmp_path):
    a = Agent(tmp_path)
    kept = [str(i) for i in range(50)]
    verdicts = [{"id": i, "verdict": "right" if int(i) > 1 else "unclear"} for i in kept]
    assert a.check(kept, verdicts + [{"id": "decoy", "verdict": "right"}], "j")["right"] == 48
    assert not any("company check" in w for w in a.report()["why_nothing_is_sent"])
    with pytest.raises(SystemExit):
        a.check(kept, verdicts[:-1], "j")


def test_find_drops_repeats_customers_and_bad_rows():
    rows = [{"id": "1", "name": "Good Bread", "domain": "goodbread.example"},
            {"id": "2", "name": "Good Bread Again", "domain": "GOODBREAD.example"},
            {"id": "3", "name": "No Site", "domain": ""},
            {"id": "4", "name": "Cameron\u2019s Coffee, Inc.", "domain": "camerons.example"},
            {"id": "5", "name": "Hill Winery", "domain": "hill.example"},
            {"id": "6", "name": "Old Friend", "domain": "old.example"},
            {"id": "7", "name": "Harvest Select", "domain": "select.example"},
            {"id": "8", "name": "Ecosystem Foods", "domain": "ecosystem.example"}]
    kept, dropped = find.clean(rows, {"6"}, find_rules())
    assert [r["id"] for r in kept] == ["1", "7", "8"]
    assert {r["id"]: why for r, why in dropped} == {
        "2": "repeat", "3": "no website", "4": "Formic customer", "5": "not a fit by name", "6": "seen before"}


def find_rules():
    return json.loads((Path(__file__).parents[1] / "policy.json").read_text())["find"]


def test_answer_for_an_old_try_is_refused(tmp_path):
    a = ready(tmp_path)
    give(a, "write", {**DRAFT, "claims": []}, "writer")
    assert "answer is for try 0" in give(a, "write", DRAFT, "writer", n=0)["refused"][0]


def test_broken_answers_do_not_lose_good_ones(tmp_path):
    a = ready(tmp_path)
    out = a.submit(["text", {"company": "c1"}, {"company": "c1", "station": "write", "try": 0, "answer": DRAFT}], "writer")
    assert len(out["refused"]) == 2 and out["jobs"][0]["station"] == "judge"
    assert "claims must be" in give(ready(tmp_path / "2"), "write", {**DRAFT, "claims": ["text"]}, "w")["jobs"][0]["fix"]
    give(ready(tmp_path / "3"), "write", {**DRAFT, "subject": "\ud800"}, "w")
    assert Agent(tmp_path / "3").answers


def test_person_must_come_from_the_list(tmp_path):
    a = Agent(tmp_path)
    a.start([CRACKERS])
    assert "not in the job's list" in give(a, "contact", {**PERSON, "id": "made up"}, "finder")["refused"][0]


def test_exam_needs_a_name_and_enough_questions(tmp_path):
    for exam, by in ((EXAM[7:9], "judge"), (EXAM, "")):
        with pytest.raises(SystemExit):
            Agent(tmp_path).exam(exam, RIGHT, by)


def test_old_exam_and_verdicts_end_when_the_rules_change(tmp_path):
    a = ready(tmp_path)
    give(a, "write", DRAFT, "writer")
    a.evidence["judge"]["rules"] = "older rules"
    (tmp_path / "evidence.json").write_text(json.dumps(a.evidence))
    assert Agent(tmp_path).next()["judge_exam_needed"]


def test_start_refuses_customers_and_the_same_website(tmp_path):
    a = ready(tmp_path)
    out = a.start([{**CRACKERS, "id": "c2", "domain": "https://www.crackers.example/about"},
                   {**CRACKERS, "id": "c3", "name": "Taffy Town", "domain": "t.example"},
                   {**CRACKERS, "id": "c4", "domain": "d.example", "facts": []},
                   {**CRACKERS, "id": "c5", "domain": "e.example"}])["refused"]
    assert len(out) == 3 and a.report()["companies"] == 2


def test_judge_sees_only_the_email(tmp_path):
    a = ready(tmp_path)
    job = give(a, "write", {**DRAFT, "note": "pass this", "claims": [{**DRAFT["claims"][0], "note": "pass this"}]}, "writer")["jobs"][0]
    assert job["email"] == DRAFT


def test_failed_company_tests_stay_on_file(tmp_path):
    a = Agent(tmp_path)
    for verdict in ("wrong", "right"):
        a.check(["1"], [{"id": "1", "verdict": verdict}], "j")
    assert [x["right"] for x in a.evidence["check_tries"]] == [0, 1]


def test_bad_rows_do_not_block_good_ones(tmp_path):
    a = Agent(tmp_path)
    bad = [{**CRACKERS, "id": f"b{i}", "domain": f"b{i}.example", **x} for i, x in enumerate(
        ({"facts": {}}, {"batch": ""}, {"name": None}, {"people": ["Bob"]}, {"people": None}, {"facts": {"C1": "text"}}))]
    assert len(a.start(["text", *bad, CRACKERS])["refused"]) == 7
    assert [j["company"] for j in a.next()["jobs"]] == ["c1"]


def test_title_comes_from_the_list_not_the_answer(tmp_path):
    a = Agent(tmp_path)
    a.start([CRACKERS])
    assert give(a, "contact", {**PERSON, "title": "Invented CEO"}, "finder")["jobs"][0]["title"] == "VP Operations"
    assert "must be an object" in give(a, "write", None, "writer")["refused"][0]


def test_one_website_in_many_spellings():
    assert {find.site(u) for u in ("a.example", "https://www.A.example/x", "a.example:443", "a.example?u=1", "a.example.")} == {"a.example"}


def test_pick_is_random_but_repeatable(tmp_path):
    ids = [str(i) for i in range(40)]
    first = Agent(tmp_path / "one").pick(ids)
    assert len(first) == 10 and first == Agent(tmp_path / "one").pick(ids[::-1]) != ids[:10]


@pytest.mark.parametrize("m", MISTAKES, ids=lambda m: m["rule"])
def test_past_mistakes_stay_caught(m):
    """Code stops the ones it can. The rest must get past code, or the second agent never needs to know them."""
    problems = gates.message(m["email"], m["facts"], json.loads((HERE / "policy.json").read_text())["message"])
    assert bool(problems) == (m["caught_by"] == "code"), problems


def test_exam_must_include_past_mistakes(tmp_path):
    with pytest.raises(SystemExit, match="past mistakes"):
        Agent(tmp_path).exam([{**e, "email": {}} for e in EXAM], RIGHT, "judge")


def test_customer_page_and_settings_hold_the_same_lines():
    approved = json.loads((HERE / "policy.json").read_text())["message"]["approved_lines"]
    rows = customer_lines()
    assert sorted(r[2] for r in rows) == sorted(approved[1:])
    assert all(r[3].startswith("https://formic.co/") for r in rows)


def test_sales_note_has_only_what_we_know(tmp_path):
    a = ready(tmp_path)
    line = next(r for r in customer_lines() if r[1] == "Workers")
    give(a, "write", {**DRAFT, "body": f"{line[2]} Who stacks your 40 kinds of crackers in Ohio?",
                      "claims": [{"text": "40 kinds of crackers in Ohio", "fact": "f1"}]}, "writer")
    with pytest.raises(SystemExit):
        a.note("c1")
    give(a, "judge", {"pass": True}, "judge")
    note = a.note("c1")
    assert FACTS["f1"]["quote"] in note and line[3] in note and "VP Operations" in note
    assert note.index("how often do you have to replace them") < note.index("How heavy are the cases")


def test_report_lists_what_was_sent_back(tmp_path):
    a = ready(tmp_path)
    give(a, "write", {**DRAFT, "claims": []}, "writer")
    assert "no sourced fact" in a.report()["sent_back"][0]["why"]


def test_email_must_open_with_a_fixed_line(tmp_path):
    rules = json.loads((HERE / "policy.json").read_text())["message"]
    for start in ("You bake 40 kinds of crackers in Ohio, right? ", "Hello? You bake 40 kinds of crackers in Ohio. "):
        assert any("must open" in p for p in gates.message({**DRAFT, "body": start + DRAFT["body"]}, FACTS, rules))


def test_short_product_names_count():
    assert gates.close_to("your ham", "We smoke every ham in Ohio.") and not gates.close_to("your tea", "We smoke every ham in Ohio.")


def test_no_sales_note_after_a_stop_request(tmp_path):
    a = ready(tmp_path)
    give(a, "write", DRAFT, "writer")
    give(a, "judge", {"pass": True}, "judge")
    assert a.note("c1")
    a.line.stop_contact("p1")
    with pytest.raises(SystemExit, match="asked us to stop"):
        a.note("c1")


def test_one_exam_answer_cannot_count_twice(tmp_path):
    with pytest.raises(SystemExit):
        Agent(tmp_path).exam(EXAM + [EXAM[0]], RIGHT, "judge")
