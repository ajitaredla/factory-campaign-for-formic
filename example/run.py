"""Watch the line work on five made-up companies. Run: python -m example.run"""
import json
import tempfile
from pathlib import Path

from factory.line import Line

POLICY = json.loads(Path("policy.json").read_text())
EVIDENCE = {"check": {"right": 48, "of": 50}, "judge": {"planted_errors_caught": 1.0, "good_drafts_passed": 1.0}}


def facts(product):
    return {"f1": {"quote": f"We make {product} in our own plant in Ohio.", "url": "https://example.com/about"}}


def email(product):
    claim = f"You make {product} in your own plant in Ohio"
    return {"subject": "Stacking boxes in Ohio",
            "body": "Formic rents robots at one fixed monthly price, with no upfront cost. " f"{claim}. "
                    "Are the finished boxes stacked by hand?",
            "claims": [{"text": claim, "fact": "f1"}]}


def contact(company, data, repairs):
    return {} if company == "no-contact" else {"id": f"p-{company}", "title": "VP Operations", "company_id": company}


def write(company, data, repairs):
    draft = email(data["product"])
    if company == "made-up-number" and repairs == 0:
        draft["body"] = "You ship 900 pallets a day. " + draft["body"]
    if company == "keeps-failing":
        draft["body"] = "You won an award. " + draft["body"]
    return draft


def judge(company, data, repairs):
    return {"pass": True}


if __name__ == "__main__":
    line = Line(tempfile.mkdtemp(), POLICY, EVIDENCE)
    for name, product in [("crackers", "crackers"), ("made-up-number", "salsa"), ("no-contact", "tea"),
                          ("keeps-failing", "granola"), ("asked-to-stop", "cheese")]:
        line.add(name, {"facts": facts(product), "product": product, "batch": "demo"})
    line.stop_contact("asked-to-stop")
    line.run({"contact": contact, "write": write, "judge": judge, "send": None})
    for company, station, result, why in line.db.execute("SELECT company, station, result, why FROM log"):
        print(f"{company:15} {station:11} {result:10} {why}")
    print("\nFor a person to look at:")
    for row in line.exceptions():
        print("  " + " | ".join(row))
    print("Emails really sent:", line.counts()["sent"])
