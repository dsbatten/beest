"""One-off test: which sources allow automated reading, and what do they return? A source is read only when its robots.txt allows it."""
import json, time, urllib.parse as up, urllib.request as ur, urllib.robotparser as rp
UA = "batcoinz-breach-tables/1.0 (+https://batcoinz.com/banks-hacked)"
AGENTS = [UA, "ClaudeBot", "Claude-User", "*"]
g = lambda q: "https://api.gdeltproject.org/api/v2/doc/doc?" + up.urlencode({"query": q, "mode": "artlist", "format": "json", "timespan": "3d", "maxrecords": 75, "sort": "datedesc"})
U = {
 "wa": "https://data.wa.gov/resource/sb4j-ca4h.json?$limit=3",
 "wa-page": "https://www.atg.wa.gov/data-breach-notifications",
 "ca": "https://oag.ca.gov/privacy/databreach/list",
 "ca-csv": "https://oag.ca.gov/privacy/databreach/list-export",
 "tx": "https://oag.my.site.com/datasecuritybreachreport/apex/DataSecurityReportsPage",
 "ma": "https://www.mass.gov/lists/data-breach-notification-reports",
 "ma2": "https://www.mass.gov/info-details/data-breach-notification-reports",
 "me": "https://www.maine.gov/agviewer/content/ag/985235c7-cb95-4be2-8792-a1252b4f8318/list.html",
 "vt": "https://ago.vermont.gov/categories/security-breach-notices",
 "nh": "https://www.doj.nh.gov/citizens/consumer-protection-antitrust-bureau/security-breach-notifications",
 "or": "https://justice.oregon.gov/consumer/DataBreach/",
 "sec": "https://efts.sec.gov/LATEST/search-index?q=%22material%20cybersecurity%20incident%22&forms=8-K&dateRange=custom&startdt=2026-12-20&enddt=2027-01-02",
 "sec-atom": "https://www.sec.gov/cgi-bin/browse-edgar?action=getcurrent&type=8-K&count=100&output=atom",
 "gdelt-en": g('("data breach" OR cyberattack OR hacked) (bank OR lender OR insurer OR broker) sourcelang:english'),
 "gdelt-multi": g('"data breach" bank'),
 "matt": "https://matt.security/bank-hacks", "matt-www": "https://www.matt.security/bank-hacks",
 "dbw": "https://databreach.watch/breaches/banking", "investin": "https://investin.news/bank-cyber-attacks",
 "bankinc": "https://bankincidents.org/", "brechas": "https://brechas.es/brechas/sector-banca/",
}
def get(u, n=None):
    with ur.urlopen(ur.Request(u, headers={"User-Agent": UA}), timeout=40) as r: return r.status, r.headers.get("content-type", ""), r.read(n)
for k, u in U.items():
    p = up.urlsplit(u); robots = "none"
    try:
        r = rp.RobotFileParser(); r.parse(get(f"{p.scheme}://{p.netloc}/robots.txt")[2].decode("utf-8", "ignore").splitlines())
        no = [a[:12] for a in AGENTS if not r.can_fetch(a, u)]
        robots = "REFUSES " + ",".join(no) if no else "allows"
    except Exception as e: robots = f"no robots ({e})"
    if robots.startswith("REFUSES"): print(f"## {k}: {robots}", flush=True); continue
    try:
        s, t, b = get(u); x = b.decode("utf-8", "ignore")
        print(f"## {k}: {robots} | {s} {t} {len(b)} bytes\n   {' '.join(x[:300].split())}", flush=True)
        if k in ("ca", "tx", "me", "or", "bankinc", "dbw", "brechas", "matt", "matt-www", "investin"):
            i = x.find("<tbody"); i = i if i > 0 else x.find("<article"); print("   ROWS:", " ".join(x[i:i + 900].split()) if i > 0 else "no table", flush=True)
        if k.startswith("gdelt") and t.startswith("application/json"):
            a = json.loads(x).get("articles", []); print("   ", len(a), [(z["title"][:70], z["language"]) for z in a[:6]], flush=True)
    except Exception as e: print(f"## {k}: {robots} | FAILED {e}", flush=True)
    time.sleep(6 if "gdelt" in u else 1)
