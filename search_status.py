"""Says whether the two overnight searches were complete. Run it at the end of each search: python3 search_status.py first|second

Each search writes its own section of search-status.json before running this:
  {"first": {"date": "YYYY-MM-DD", "used": 87,
             "parts": {"trackers": "done", "news": "done", "kyc": "done", "rest": "done", "offline": "done"},
             "trackers_opened": ["matt.security", "databreach.watch", "investin.news", "bankincidents.org"],
             "refused": [{"url": "...", "covered": true}]},
   "second": {"date": "...", "used": 60, "parts": {"leftovers": "done", "holding_bay": "done", "figures": "done", "leads": "done"}, "refused": []}}
A part is "done", or a few words saying what was left. covered: true when the same facts were read in another source.
This file decides whether there is a problem, so a search cannot pass its own work by leaving something out.
It prints "OK" or "PROBLEM", then one line for each problem. Dates are Costa Rica dates (UTC-6).
"""
import datetime as dt
import json
import sys

# True once the scheduled task "Breach follow-up and check" exists (it does not yet, January 1, 2027). While it is False, the first
# search also does the holding bay and the missing figures, and sends every alert itself: see the top of backfill-notes.md.
SECOND_SEARCH = False
PARTS = {"first": ["trackers", "news", "kyc", "rest", "offline"], "second": ["leftovers", "holding_bay", "figures", "leads"]}
if not SECOND_SEARCH:
    PARTS["first"] += ["holding_bay", "figures"]
TRACKERS = ["matt.security", "databreach.watch", "investin.news", "bankincidents.org"]


def section(status, run, want):
    """Problems with one search. want: the date it should carry."""
    s = status.get(run) or {}
    if s.get("date") != want:
        return [f"The {run} search did not finish on {want} (last finished: {s.get('date', 'never')})"]
    out = [f"{run} search, {p}: {s.get('parts', {}).get(p, 'nothing recorded')}" for p in PARTS[run] if s.get("parts", {}).get(p) != "done"]
    if run == "first":
        out += [f"Main tracker not opened: {t}" for t in TRACKERS if not any(t in o for o in s.get("trackers_opened", []))]
    out += [f"Page not opened, and its facts not found elsewhere: {r['url']}" for r in s.get("refused", []) if not r.get("covered")]
    return out


def problems(run, status, unsettled, checked, today):
    yesterday = (dt.date.fromisoformat(today) - dt.timedelta(days=1)).isoformat()
    out = section(status, "first", today)
    # The first search also reports a second search that never ran the night before. The second reports on both.
    if run == "second":
        out += section(status, "second", today)
    if run == "second" or not SECOND_SEARCH:
        late = [e["name"] for e in unsettled if (dt.date.fromisoformat(today) - dt.date.fromisoformat(e.get("last_checked", "2026-01-01"))).days > 2]
        if late:
            out.append("Holding bay banks not rechecked for more than 2 days: " + ", ".join(late))
    if run == "first" and SECOND_SEARCH and (status.get("second") or {}).get("date", "") not in (yesterday, today):
        out.append(f"The second search did not finish on {yesterday}")
    if checked != today:
        out.append(f'The "updated" date on the pages is still {checked}')
    return out


if __name__ == "__main__":
    run = sys.argv[1]
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date().isoformat()
    try:
        status = json.load(open("search-status.json"))
    except (OSError, ValueError):
        status = {}
    found = problems(run, status, json.load(open("breaches-unsettled.json")), open("breaches-checked.txt").read().strip(), today)
    print("PROBLEM" if found else "OK")
    print("\n".join(found))
