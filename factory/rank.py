"""Order companies by public signs, and test the order on known customers."""
import hashlib
import re


def score(signs, points):
    """Add the points for each sign that is a yes and has a quote and a link."""
    return sum(
        p for name, p in points.items()
        if (s := signs.get(name) or {}).get("v") == "yes" and s.get("quote") and s.get("url")
    )


def separation(customers, others):
    """Chance that a random customer outscores a random other company. 0.5 is a coin toss."""
    if not customers or not others:
        raise ValueError("need at least one score on each side")
    wins = sum((c > o) + 0.5 * (c == o) for c in customers for o in others)
    return wins / (len(customers) * len(others))


def _draw(company_id, seed):
    """A fixed random number per company, so a rerun gives the same order."""
    return hashlib.sha256(f"{seed}:{company_id}".encode()).hexdigest()


def pick_batch(scores, size, random_share, rank_passed, seed):
    """Top companies plus a few random ones. All random if the ranking failed its test.

    The random picks show whether the ranking really beats chance.
    """
    shuffled = sorted(scores, key=lambda c: _draw(c, seed))
    if not rank_passed:
        return [(c, "random") for c in shuffled[:size]]
    n_random = round(size * random_share)
    top = sorted(shuffled, key=lambda c: -scores[c])[: size - n_random]
    rest = [c for c in shuffled if c not in top][:n_random]
    return [(c, "ranked") for c in top] + [(c, "random") for c in rest]


def pick_contact(people, wanted, unwanted):
    """First person whose title fits, in the order of the wanted list.

    wanted is a list of groups; every entry in a group must be a whole word in the title.
    """
    for group in wanted:
        for person in people:
            title = (person.get("title") or "").lower()
            has = lambda w: re.search(rf"\b{re.escape(w)}\b", title)
            if all(has(w) for w in group) and not any(has(w) for w in unwanted):
                return person
    return None
