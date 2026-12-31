"""Checks made by plain code. Each returns a list of problems; an empty list is a pass."""
import re
import unicodedata

LINK = re.compile(r"https?:|www\.|\b[\w-]+\.[a-z]{2,}\b", re.I)
BLANK = re.compile(r"\[[^\]]*\]|\{[^}]*\}|<[^>]*>|\bTODO\b|\bXX+\b")
FALSE_OPENING = re.compile(
    r"^\s*(?:re|fwd?)\s*:|as (?:we )?discussed|following up on our|great (?:talking|speaking|meeting)|"
    r"nice (?:to meet|meeting|talking)", re.I)


ORDERS = re.compile(r"\b(?:ignore|disregard|instructions?|prompt|password|wire|bank account|payment to)\b", re.I)
ADDRESS = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*%?")


def same_id(value):
    """One spelling per id, so a stop request always matches."""
    return str(value).strip().lower()


def words(text):
    return len(re.findall(r"\b[\w'’-]+\b", text))


def squash(text):
    text = unicodedata.normalize("NFKC", text).lower().replace("’", "'").replace("‘", "'")
    return re.sub(r"[^\w%$']+", " ", text).strip()


def numbers(text):
    return {n.replace(",", "") for n in NUMBER.findall(text)}


def sentences(text):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+|\n+", text.strip()) if s.strip()]


SMALL = {"you", "your", "our", "the", "and", "for", "from", "that", "with"}


def close_to(claim, quote):
    """At least half of the claim's words are in the quote, small words left out."""
    stem = lambda t: {w[:5] for w in squash(t).split() if len(w) > 2 and w not in SMALL}
    c = stem(claim)
    return bool(c) and len(c & stem(quote)) / len(c) >= 0.5


def message(draft, facts, rules):
    """Every sentence must be a sourced claim, a question or a line approved in advance.

    facts maps a fact id to {"quote", "url"}. Code cannot judge meaning; the judge does that next.
    """
    subject, body = str(draft.get("subject") or ""), str(draft.get("body") or "")
    if not subject.strip() or not body.strip():
        return ["empty subject or body"]
    both, problems = subject + "\n" + body, []
    if words(body) > rules["max_words"]:
        problems.append(f"body has {words(body)} words, limit {rules['max_words']}")
    if not body.strip().endswith("?"):
        problems.append("does not end with a question")
    if words(subject) > rules["max_subject_words"]:
        problems.append("subject too long")
    if LINK.search(both):
        problems.append("link in the first email")
    if any(unicodedata.category(ch) in ("Cf", "Cc", "Cs") and ch != "\n" for ch in both):
        problems.append("hidden characters")
    if BLANK.search(both):
        problems.append("unfilled blank")
    if FALSE_OPENING.search(subject) or FALSE_OPENING.search(body):
        problems.append("pretends to have met")

    claims, quotes = draft.get("claims") or [], []
    if not claims:
        problems.append("no sourced fact")
    if not isinstance(claims, list) or not all(isinstance(c, dict) and isinstance(c.get("fact"), str) for c in claims):
        return problems + ["claims must be a list of {text, fact}"]
    for c in claims:
        text, fact = str(c.get("text") or ""), facts.get(c.get("fact")) or {}
        short = text[:60]
        if not squash(text):
            problems.append("empty claim")
        elif not fact.get("quote") or not fact.get("url"):
            problems.append(f"claim without a source: {short}")
        elif ORDERS.search(fact["quote"]):
            problems.append(f"source reads like an order, not a fact: {short}")
        elif squash(text) not in squash(body):
            problems.append(f"listed claim is not in the email: {short}")
        elif not close_to(text, fact["quote"]):
            problems.append(f"claim is far from its source: {short}")
        elif numbers(text) - numbers(fact["quote"]):
            problems.append(f"number without a source: {short}")
        else:
            quotes.append(squash(text))
    approved = {squash(x) for x in rules["approved_lines"]}
    if squash(sentences(body)[0]) not in approved:
        problems.append("must open with a line about Formic or its customers")
    for s in sentences(body):
        q = squash(s)
        if q not in approved and not s.endswith("?") and q not in quotes:
            problems.append(f"sentence without a source: {s[:60]}")
    own_words = subject + " " + " ".join(s for s in sentences(body) if squash(s) not in approved)
    loose = numbers(own_words) - {n for q in claims for n in numbers(str(q.get("text") or ""))}
    if loose:
        problems.append(f"number without a source: {', '.join(sorted(loose))}")
    return problems


def marks(person):
    """Everything that identifies a person: the id and, if known, the email address."""
    return {same_id(person[k]) for k in ("id", "email") if person.get(k)}


def contact(person, company_id, stopped, companies, people):
    """stopped and people hold ids and email addresses."""
    if not person or not person.get("id") or not person.get("title"):
        return ["no contact found"]
    problems = []
    if same_id(person.get("company_id")) != company_id:
        problems.append("contact belongs to another company")
    if marks(person) & stopped or company_id in stopped:
        problems.append("asked us to stop")
    if company_id in companies or marks(person) & people:
        problems.append("already contacted")
    return problems


def live_blockers(policy, evidence):
    """Why the line may not send for real. Nothing is sent until this is empty."""
    out = []
    if policy["mode"] not in ("batch", "auto"):
        out.append("mode is shadow")
    c = evidence.get("check") or {}
    need = policy["check"]["needed"] / policy["check"]["of"]
    right, of = c.get("right"), c.get("of")
    if type(right) is not int or type(of) is not int or of < policy["check"]["of"] or not need <= right / of <= 1:
        out.append(f"company check has {c.get('right', 0)} of {c.get('of', 0)} right, needs "
                   f"{policy['check']['needed']} of {policy['check']['of']}")
    if not judge_passed(policy, evidence):
        out.append("email judge has not passed its own test")
    if not all(policy["sender"][k].strip() for k in ("postal_address", "opt_out_line")):
        out.append("email footer needs a postal address and a way to opt out")
    return out


def needs_yes(policy, evidence, picked):
    """Does a person still have to say yes before this email goes out?

    batch: always, once per batch. auto: only the top companies, and only after
    enough approved emails in a row with almost no changes.
    """
    if policy["mode"] != "auto":
        return True
    h, need = evidence.get("history") or {}, policy["auto_after"]
    earned = (h.get("approved_in_a_row", 0) >= need["approved_in_a_row"]
              and h.get("changed_by_person", 1) <= need["changed_by_person"])
    return picked != "random" or not earned


def judge_passed(policy, evidence):
    j = evidence.get("judge") or {}
    return (j.get("planted_errors_caught", 0) >= policy["judge"]["planted_errors_caught"]
            and j.get("good_drafts_passed", 0) >= policy["judge"]["good_drafts_passed"])


def must_stop(counts, stop):
    """Reasons to stop the whole line."""
    # Under 1,000 emails, one complaint is already over the limit. That is on purpose.
    out = []
    if counts.get("drafts", 0) >= stop["min_drafts"] and counts["failed"] / counts["drafts"] >= stop["drafts_failing"]:
        out.append("too many drafts fail")
    if counts.get("broken", 0) >= stop["broken_companies"]:
        out.append("a worker keeps breaking")
    sent = counts.get("sent", 0)
    if sent >= stop["min_sent_for_bounce"] and counts.get("bounced", 0) / sent > stop["bounce_rate"]:
        out.append("too many emails bounce")
    if sent and counts.get("complaints", 0) / sent >= stop["complaint_rate"]:
        out.append("spam complaint")
    return out
