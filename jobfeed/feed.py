"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import difflib, json, re

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}
SENIOR_TITLE_RE = re.compile(r"\b(senior|sr|lead|principal|staff|director|architect|vp)\b", re.IGNORECASE)

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = city.strip()
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(map(int, nums)) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice (same company + title + city)."""
    seen, out = set(), []
    for j in jobs:
        k = (
            j["company"].strip().lower(),
            j["title"].strip().lower(),
            normalize_city(j["city"]).lower(),
        )
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def _match_city(results, city):
    """Filter jobs by normalized city, falling back to fuzzy matching if empty."""
    target = normalize_city(city)
    exact = [j for j in results if j["city"] == target]
    if exact:
        return exact
    candidates = {k: v for k, v in CITY_ALIASES.items()}
    candidates.update({j["city"].lower(): j["city"] for j in results})
    matches = difflib.get_close_matches(city.strip().lower(), candidates.keys(), n=1, cutoff=0.75)
    if not matches:
        return []
    resolved = candidates[matches[0]]
    return [j for j in results if j["city"] == resolved]

def _match_role(results, role_contains):
    """Filter jobs by role substring, falling back to word-level fuzzy matching if empty."""
    q = role_contains.strip().lower()
    exact = [j for j in results if q in j["title"].lower()]
    if exact:
        return exact
    q_words = re.findall(r"\w+", q)
    if not q_words:
        return []
    fuzzy = []
    for j in results:
        title_lower = j["title"].lower()
        title_words = re.findall(r"\w+", title_lower)
        if all(w in title_lower or difflib.get_close_matches(w, title_words, n=1, cutoff=0.75) for w in q_words):
            fuzzy.append(j)
    return fuzzy

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Filter, normalize, and sort jobs newest first, with fuzzy fallback on empty matches."""
    results = fresher_feed(jobs) if fresher_only else [
        dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)
    ]
    if fresher_only:
        results = [j for j in results if not SENIOR_TITLE_RE.search(j.get("title", ""))]
    if city and city.strip() and city.strip().lower() not in {"all", "any"}:
        results = _match_city(results, city)
    if role_contains and role_contains.strip() and results:
        results = _match_role(results, role_contains)
    results.sort(key=lambda j: j.get("posted_on", ""), reverse=True)
    return results
