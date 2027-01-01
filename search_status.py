"""Says whether last night's search ran and was complete. Two users: the nightly Claude search runs it at its end, and GitHub runs it
every morning at 5:07 (.github/workflows/search-check.yml). GitHub uses no Claude tokens and does not depend on the search, so Daniel
is emailed even when the search never started. Usage: python3 search_status.py

There is ONE search a night (Daniel, January 1, 2027: a second one would use too many tokens). It writes search-status.json:
  {"first": {"date": "YYYY-MM-DD", "used": 87,
             "parts": {"trackers": "done", "news": "done", "kyc": "done", "holding_bay": "done", "figures": "done", "offline": "done", "rest": "done"},
             "trackers_opened": ["matt.security", "databreach.watch", "investin.news", "bankincidents.org"],
             "refused": [{"url": "...", "covered": true}]}}
A part is "done", or a few words saying what was left. covered: true when the same facts were read in another source.

It prints OK or PROBLEM, then the problems, then what is carried over to the next night.
PROBLEM: the search did not finish; a main tracker did not open; the news, KYC or holding bay searches were not done; a page could not be
  read and its facts were not found elsewhere; the "updated" date is not today; or an open case has waited too long (LATE, below).
Carried over, no alert: other leftovers. Each night starts with the cases that have waited longest, so all are reached within days.
"""
import datetime as dt
import json

TRACKERS = ["matt.security", "databreach.watch", "investin.news", "bankincidents.org"]
MUST = ["news", "kyc", "holding_bay"]
OTHER = ["trackers", "figures", "offline", "rest"]
LATE = {"holding bay": 4, "missing figures": 8, "offline banks": 8}  # days without a recheck before Daniel is told
START = "2027-01-01"  # entries with no recheck date count from here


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
        bad += [f"Page could not be read, and its facts were not found elsewhere: {r['url']}" for r in s.get("refused", []) if not r.get("covered")]
        carry += [f"{p}: {done.get(p, 'nothing recorded')}" for p in OTHER if done.get(p) != "done"]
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
    load = lambda f: json.load(open(f))
    try:
        status = load("search-status.json")
    except (OSError, ValueError):
        status = {}
    bad, carry = check(status, load("breaches-unsettled.json"), load("breaches.json"), load("banks-offline.json"),
                       open("breaches-checked.txt").read().strip(), (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date().isoformat())
    print("PROBLEM" if bad else "OK")
    for b in bad:
        print("- " + b)
    if carry:
        print("\nCarried over to the next night (no action needed):")
        for c in carry:
            print("- " + c)
