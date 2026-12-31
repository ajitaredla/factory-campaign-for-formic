"""The first filter. Plain rules, no AI and no cost."""
import re


def _words(name):
    return re.findall(r"[a-z0-9]+", name.lower().replace("’", "'").replace("'", ""))


def site(url):
    """The same website always gives the same text."""
    return re.split(r"[/?#:]", re.sub(r"^(https?://)?(www\.)?", "", (url or "").strip().lower()))[0].rstrip(".")


def clean(rows, seen, rules):
    """Split rows into kept and dropped. Each dropped row comes with the reason."""
    customers = [_words(c) for c in rules["customers"]]
    kept, dropped, sites = [], [], set()
    for row in rows:
        name, web = _words(row["name"]), site(row.get("domain"))
        if row["id"] in seen:
            why = "seen before"
        elif not web:
            why = "no website"
        elif web in sites:
            why = "repeat"
        elif any(name[: len(c)] == c for c in customers):
            why = "Formic customer"
        elif any(w in name for w in rules["skip_names"]):
            why = "not a fit by name"
        else:
            sites.add(web)
            kept.append(row)
            continue
        dropped.append((row, why))
    return kept, dropped
