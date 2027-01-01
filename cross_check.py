"""Finds what one new fact should have changed elsewhere, so nobody has to ask (Daniel, January 1, 2027). No Claude tokens.

  python3 cross_check.py              prints everything still to do
  python3 cross_check.py suppliers    prints the three suppliers whose bank lists should be searched tonight
  python3 cross_check.py confirm "CSE" --by "the Bank of Italy" --words "attackers gained access to ..." --source URL --date 2027-01-05
                                      a break-in is now confirmed: moves every listed bank of that supplier to the hacked table at once

1. THREE TABLES: every bank is tested against Banks Hacked, Banks Offline and KYC Breaches. It is listed, or it carries its reason
   (not_hacked, not_offline, not_kyc, or an entry in the unsettled or excluded file, by name or under "covers").
2. SUPPLIERS (suppliers.json): one supplier can take down many banks. Every supplier named on a bank entry must be in the register, with
   break_in "confirmed" or "unconfirmed". All listed banks of a confirmed supplier belong on Banks Hacked. Its full bank list is searched
   for again every 3 days until "complete" is true, or 21 days after "since".
build_offline.py prints the result; search_status.py turns anything left over into the morning email.
"""
import argparse, datetime as dt, json, os, re, sys

FILES = {"hacked": "breaches.json", "unsettled": "breaches-unsettled.json", "excluded": "breaches-excluded.json", "offline": "banks-offline.json", "suppliers": "suppliers.json"}
GENERIC = re.compile(r"^(a|an|the)\b|^(suppliers?|vendors?|contractors?)$", re.I)   # "a supplier", "a contractor": the source did not name it
ID = r"social security|\bID\b|passport|licen[sc]e|identity|birth"
OFF = r"shut|stopp|offline|\bdown\b|unavailable|suspend|outage|halt"


def load(k):
    return json.load(open(FILES[k], encoding="utf-8"))


def save(k, data):
    """Writes the new file beside the old one and swaps them, and refuses to lose entries: an interrupted write emptied a list on January 1, 2027."""
    old = open(FILES[k], encoding="utf-8").read() if os.path.exists(FILES[k]) else "[]"
    assert len(data) >= len(json.loads(old)) * 0.8, f"{FILES[k]}: {len(json.loads(old))} entries would become {len(data)}. Nothing saved."
    m = re.search(r"\n( +)\{", old)
    text = json.dumps(data, ensure_ascii=False, indent=len(m.group(1)) if m else 1)
    with open(FILES[k] + ".new", "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(FILES[k] + ".new", FILES[k])


def names(e):
    return [e["name"], *e.get("covers", [])]


def linked(s, d):
    """Every bank on any list that is tied to this supplier."""
    pat = re.compile("|".join(re.escape(x) for x in [s["name"], *s.get("also", [])]), re.I)
    return {n for k in ("hacked", "unsettled", "offline") for e in d[k] if pat.search(f'{e.get("via") or ""} {e.get("note") or ""}') and e["name"] != s["name"]
            and (k != "hacked" or e.get("bank")) for n in names(e)}


def untested(d, today, days=60):
    first = (dt.date.fromisoformat(today) - dt.timedelta(days=days - 1)).isoformat()
    recent = [e for e in d["hacked"] if e["disclosed"] >= first]
    judged = {n for e in d["unsettled"] + d["excluded"] + [e for e in d["hacked"] if e.get("bank")] for n in names(e)}
    on = {e["name"] for e in d["offline"]}
    return {
        "Banks Hacked": sorted({e["name"] for e in d["offline"] if e["cause"] in ("attack", "hacked") and e["name"] not in judged}
            | {e["name"] for e in recent if e.get("kyc") and not e.get("bank") and not e.get("not_hacked") and re.search("bank|credit union", e["name"] + " " + (e.get("sector") or ""), re.I)}),
        "Banks Offline": sorted({e["name"] for e in [e for e in recent if e.get("bank")] + d["unsettled"] + d["excluded"] if re.search(OFF, e["what"], re.I)
            and not e.get("not_offline") and e["name"] not in on and not any(n.startswith(e["name"]) for n in on)}),
        "KYC Breaches": sorted({e["name"] for e in recent if e.get("bank") and not e.get("kyc") and not e.get("not_kyc") and re.search(ID, e["what"], re.I)}),
    }


def problems(d, today):
    out = [f"Not tested for {t}: {', '.join(n)}" for t, n in untested(d, today).items() if n]
    first = (dt.date.fromisoformat(today) - dt.timedelta(days=59)).isoformat()
    known = [x.lower() for s in d["suppliers"] for x in [s["name"], *s.get("also", [])]]
    new = sorted({e["via"] for e in d["hacked"] + d["unsettled"] if e.get("via") and e["disclosed"] >= first and not GENERIC.search(e["via"]) and not any(k in e["via"].lower() for k in known)})
    if new:
        out.append(f"Supplier not in suppliers.json: {', '.join(new)}")
    on = {e["name"] for e in d["hacked"] if e.get("bank")}
    for s in d["suppliers"]:
        if s["break_in"] == "confirmed":
            waiting = {n for e in d["unsettled"] if e.get("bank_unconfirmed") for n in names(e)}   # the supplier is confirmed, this bank's part in it is not
            miss = sorted(linked(s, d) - on - waiting - set(s.get("not_affected", [])))
            if miss:
                out.append(f"{s['name']} break-in is confirmed, but not on Banks Hacked: {', '.join(miss)}")
    return out


def due(d, today):
    """Suppliers whose bank list should be searched again, longest wait first."""
    t = dt.date.fromisoformat(today)
    rows = [(s.get("last_expanded") or "", s["name"]) for s in d["suppliers"] if not s.get("complete") and (t - dt.date.fromisoformat(s["since"])).days <= 21 + 40 * (not s.get("last_expanded"))
            and (not s.get("last_expanded") or (t - dt.date.fromisoformat(s["last_expanded"])).days >= 3)]
    return [n for _, n in sorted(rows)]


def confirm(a):
    d = {k: load(k) for k in FILES}
    s = next(s for s in d["suppliers"] if s["name"].lower() == a.name.lower())
    banks, have = linked(s, d), {e["name"] for e in d["hacked"] if e.get("bank")}
    info = {e["name"]: e for e in d["offline"]}
    moved = []
    for n in sorted(banks - have - set(s.get("not_affected", []))):
        e = next((u for u in d["unsettled"] if u["name"] == n), None) or info[n]
        d["hacked"].append({"name": n, "country": e["country"], "disclosed": a.date, "records": None, "what": "Services shut after a break-in at its supplier", "source": a.source,
                            "bank": True, "no_data": True, "via": s["name"], "hack": {"basis": "access stated", "by": a.by, "words": a.words}})
        moved.append(n)
    d["unsettled"] = [u for u in d["unsettled"] if u["name"] not in moved]
    for e in d["offline"]:
        if e["name"] in moved and e["cause"] == "attack":
            e["cause"] = "hacked"
    s["break_in"] = "confirmed"
    if not a.dry:
        for k in ("hacked", "unsettled", "offline", "suppliers"):
            save(k, d[k])
    print(f"{'Would move' if a.dry else 'Moved'} {len(moved)} to Banks Hacked:", ", ".join(moved))


if __name__ == "__main__":
    today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date().isoformat()
    if sys.argv[1:2] == ["confirm"]:
        p = argparse.ArgumentParser(); p.add_argument("cmd"); p.add_argument("name")
        for o in ("by", "words", "source", "date"):
            p.add_argument("--" + o, required=True)
        p.add_argument("--dry", action="store_true"); confirm(p.parse_args())
    else:
        d = {k: load(k) for k in FILES}
        if sys.argv[1:] == ["suppliers"]:
            print("\n".join(due(d, today)[:3]) or "none due")
        else:
            print("\n".join(problems(d, today)) or "All three tables and the suppliers agree.")
            print("Supplier bank lists to search:", ", ".join(due(d, today)) or "none")
