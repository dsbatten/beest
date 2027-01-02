"""Says whether last night's search ran and was complete. Two users: the nightly Claude search runs it at its end, and GitHub runs it
every morning at 5:07 (.github/workflows/search-check.yml). GitHub uses no Claude tokens and does not depend on the search, so Daniel
is emailed even when the search never started. Usage: python3 search_status.py     (python3 search_status.py tonight prints which group of open cases is due)

There is ONE search a night (Daniel, January 1, 2027: a second one would use too many tokens). It writes search-status.json:
  {"first": {"date": "YYYY-MM-DD", "used": 87,
             "parts": {"trackers": "done", "news": "done", "kyc": "done", "holding_bay": "done", "figures": "done", "offline": "done", "rest": "done"},
             "trackers_opened": ["matt.security", "databreach.watch", "investin.news", "bankincidents.org"],
             "refused": [{"url": "...", "covered": true}]}}
A part is "done", or a few words saying what was left. covered: true when the same facts were read in another source.

It prints OK or PROBLEM, then the problems, then what is carried over to the next night.
PROBLEM: the search did not finish; a main tracker did not open; the news, KYC or holding bay searches were not done; a page could not be
  read and its facts were not found elsewhere; the "updated" date is not today; or an open case has waited too long (LATE, below).
NEW banks and KYC breaches are searched for every night. OPEN CASES are rechecked every third night, one group a night (Daniel, January 1, 2027):
offline banks, then the holding bay, then missing figures. A group that is not due is not searched, and its part is written as "not due".
Carried over, no alert: other leftovers. Each night starts with the cases that have waited longest, so all are reached within days.
"""
import datetime as dt
import json
import sys

GROUPS = ["offline", "holding_bay", "figures"]  # January 2, 2027 is an "offline" night, January 3 "holding_bay", January 4 "figures"
TRACKERS = ["matt.security", "databreach.watch", "investin.news", "bankincidents.org"]
MUST = ["news", "kyc"]
LATE = {"holding bay": 4, "missing figures": 7, "offline banks": 7}  # days without a recheck before Daniel is told
START = "2027-01-01"  # entries with no recheck date count from here


def due(today):
    return GROUPS[dt.date.fromisoformat(today).toordinal() % 3]


NIGHTLY = {"kyc": 10, "banks": 5}  # leads to settle each night, or all of them when fewer are open
RULES_FROM = "2027-01-03"          # first night with leads.json and a fixed share of searches for KYC


def leads_left(leads, today):
    """Which leads must still be settled tonight before any open case is rechecked. Without this lock the KYC leads waited from December 28 to January 2."""
    out = []
    for table, quota in NIGHTLY.items():
        mine = sorted((l for l in leads if l["table"] == table and not l.get("settled")), key=lambda l: l["seen"])
        left = quota - sum(l["table"] == table and l.get("settled") == today for l in leads)
        out += [f"{table}: {l['name']}" for l in mine[:max(left, 0)]]
    return out


def lead_problems(leads, s, today):
    now, bad = dt.date.fromisoformat(today), []
    if today >= RULES_FROM and s.get("date") == today:
        if (s.get("calls") or {}).get("kyc", 0) < 20:
            bad.append(f"KYC got {(s.get('calls') or {}).get('kyc', 0)} searches. It should get about 35, and never under 20")
        short = leads_left(leads, today)
        if short:
            bad.append("Leads that should have been settled: " + "; ".join(short))
    late = [l["name"] for l in leads if not l.get("settled") and (now - dt.date.fromisoformat(max(l["seen"], "2027-01-02"))).days > 3]
    if late:
        bad.append("Leads waiting more than 3 days: " + "; ".join(late))
    return bad


def check(status, unsettled, breaches, offline, checked, today):
    """Returns (problems, carried over)."""
    now = dt.date.fromisoformat(today)
    s = status.get("first") or {}
    bad, carry = [], []
    if s.get("date") != today:
        bad.append(f"Last night's search did not run, or stopped before it finished. Last finished: {s.get('date', 'never')}")
    else:
        done = s.get("parts", {})
        bad += [f"Main tracker did not open: {t}" for t in TRACKERS if not any(t in o for o in s.get("trackers_opened", []))]
        bad += [f"Not completed, {p.replace('_', ' ')}: {done.get(p, 'nothing recorded')}" for p in MUST if done.get(p) != "done"]
        if not done.get(due(today)):
            bad.append(f"Tonight's group of open cases was not rechecked: {due(today).replace('_', ' ')}")
        bad += [f"Page could not be read, and its facts were not found elsewhere: {r['url']}" for r in s.get("refused", []) if not r.get("covered")]
        carry += [f"{p}: {done.get(p, 'nothing recorded')}" for p in ["trackers", due(today), "rest"] if done.get(p) != "done"]
    if checked != today:
        bad.append(f'The "updated" date on the pages is still {checked}')
    first = (now - dt.timedelta(days=59)).isoformat()
    groups = {
        "holding bay": [(e["name"], e.get("last_checked", START)) for e in unsettled],
        "missing figures": [(e["name"], e.get("rechecked", max(START, e["disclosed"][:10] if len(e["disclosed"]) == 10 else START))) for e in breaches
                            if e["disclosed"] >= first and ((e.get("records") is None and not e.get("no_data")) or e.get("usd_unknown") or e.get("usd_checking"))],
        "offline banks": [(e["name"], e.get("rechecked", max(START, e["since"]))) for e in offline if e["status"] in ("offline", "uncertain") and e["since"] >= first],
    }
    for g, rows in groups.items():
        late = [n for n, d in rows if (now - dt.date.fromisoformat(d)).days > LATE[g]]
        if late:
            bad.append(f"Not rechecked for more than {LATE[g]} days, {g}: {', '.join(late[:12])}" + (f" and {len(late) - 12} more" if len(late) > 12 else ""))
    return bad, carry


if __name__ == "__main__":
    now = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date().isoformat()
    if sys.argv[1:] == ["tonight"]:
        short = leads_left(json.load(open("leads.json")), now)
        print("NOT YET. Settle these leads first, then run this again:\n- " + "\n- ".join(short) if short else due(now))
        sys.exit(1 if short else 0)
    load = lambda f: json.load(open(f))
    try:
        status = load("search-status.json")
    except (OSError, ValueError):
        status = {}
    bad, carry = check(status, load("breaches-unsettled.json"), load("breaches.json"), load("banks-offline.json"),
                       open("breaches-checked.txt").read().strip(), now)
    import cross_check as x
    lists = {k: x.load(k) for k in x.FILES}
    bad += x.problems(lists, now)
    waiting = x.due(lists, now)
    bad += lead_problems(load("leads.json"), status.get("first") or {}, now)
    old = [s["name"] for s in lists["suppliers"] if s["name"] in waiting and (dt.date.fromisoformat(now) - dt.date.fromisoformat(s.get("last_expanded", START))).days > 10]
    if old:
        bad.append("Supplier bank lists not searched for more than 10 days: " + ", ".join(old))
    if waiting:
        carry.append("supplier bank lists to search: " + ", ".join(waiting))
    print("PROBLEM" if bad else "OK")
    for b in bad:
        print("- " + b)
    if carry:
        print("\nCarried over to the next night (no action needed):")
        for c in carry:
            print("- " + c)
