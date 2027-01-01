# "Banks offline" table, built to the same conventions as banks-hacked.html and kyc-breaches.html.
# Run after build_breaches.py:  python3 build_offline.py
# Reads banks-offline.json (beside this script) and breaches-template.html (the shared template), writes banks-offline.html beside this script.
#
# banks-offline.json, one entry per bank and incident:
#   name, country, service: what was shut      source: a page that says so (the bank's name links to it)
#   since: the day the service went offline (YYYY-MM-DD)      since_approx: true when the source only shows it was off by that day
#   status: "offline" (confirmed still off within the last 3 days) | "back" (the bank or a report says it is back) | "uncertain"
#   back: the day it came back (status "back")      last_report: the last day a source confirmed it was off (status "offline" or "uncertain")
#   An "offline" entry whose last_report is more than 3 days old is shown as uncertain: the build does this by itself.
#   announced_until: the bank or its supplier has said the service stays off until at least this day. Until then the entry stays "offline" (red).
#   back_approx: true when the source only shows that it was back by the "back" day; give the confirmed length in hours as well
#   rechecked: the last day someone searched for its status, whether or not anything was found
#   hours: used in place of the day count when a report gives hours, or 8 when it says only "overnight"
#   length_unknown: true when no source gives the length; the bank is left out of the table; keep it under "Waiting" in offline-search.md instead
#   hi_to: for an "uncertain" bank, the latest day it can have been off, when a later report says banks of its group are mostly back without naming each one
#   region: true when "country" names a region (Standard Chartered); it is then left out of the number of countries
#   cause: "hacked" (someone got into the bank or its supplier: same test as the banks table) | "attack" (an attack, an attempt or suspicious
#     activity, and no hack confirmed) | "precaution" (no attack on the bank or its supplier reported). Every entry needs one.
# Counting rule: a bank counts when its service was off for at least 4 hours.
#   back: whole days between the two dates x 24 (or "hours")      offline: whole days from "since" to today x 24, and counting
#   uncertain: whole days from "since" to "last_report" x 24, shown as "at least"
import json, os, sys, datetime as dt, hashlib
sys.path.insert(0, os.getcwd())
import build_breaches as B

HERE = os.path.dirname(os.path.abspath(__file__))
esc, day = B.esc, B.day
MIN_HOURS = 4
OG_BG = "#12324A"   # the share image: its own color, so the three tables can be told apart in a feed
today = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date()
D = dt.date.fromisoformat


def hours(e):
    """(hours counted, still counting?) for one entry; None when the length is not reported"""
    if e.get("length_unknown"):
        return None
    if "hours" in e:
        return e["hours"]
    end = {"back": lambda: D(e["back"]), "offline": lambda: today, "uncertain": lambda: D(e["last_report"])}[e["status"]]()
    return max((end - D(e["since"])).days * 24, MIN_HOURS if e["status"] != "back" else 0)   # a stop that is still on, or was at the last report, is only entered once it has passed the minimum


data = json.load(open(os.path.join(HERE, "banks-offline.json"), encoding="utf-8"))
cut = today - dt.timedelta(days=B.DAYS - 1)
rows = [e for e in data if D(e["since"]) >= cut]
for e in rows:
    assert e.get("cause") in ("hacked", "attack", "precaution"), f'{e["name"]}: cause must be hacked, attack or precaution'
    if e["status"] == "offline" and (today - D(e["last_report"])).days > 3 and today > D(e.get("announced_until", e["last_report"])):
        e["status"] = "uncertain"
    e["h"] = hours(e)
    # an amber row could still be offline: its high figure runs to today
    e["hi"] = (min(today, D(e.get("hi_to", today.isoformat()))) - D(e["since"])).days * 24 if e["status"] == "uncertain" and not e.get("length_unknown") else e["h"]
counted = [e for e in rows if e["h"] is not None and e["h"] >= MIN_HOURS]
unknown = [e["name"] for e in rows if e not in counted]   # never shown: see "Waiting" in offline-search.md
rows = counted[:]
order = {"offline": 0, "uncertain": 1, "back": 2}
rows.sort(key=lambda e: (order[e["status"]], -(e["h"] or 0)))
banks = len({e["name"] for e in counted})
countries = len({e["country"] for e in counted if not e.get("region")})
total = sum(e["h"] for e in counted)
total_hi = sum(e["hi"] for e in counted)
still = len({e["name"] for e in counted if e["status"] == "offline"})
still_hi = len({e["name"] for e in counted if e["status"] in ("offline", "uncertain") and not e.get("hi_to")})
days = lambda h: f"{round(h / 24):,}"

LABEL = {"offline": "Still offline", "back": "Back online", "uncertain": "Status uncertain"}


def span(h):
    """days once a stop reaches a day, hours below that"""
    return f"{h // 24} day{'s' if h // 24 != 1 else ''}" if h >= 24 else f"{h} hrs"


def length(e):
    if e["status"] == "uncertain" and e["hi"]:
        lo, hi = (e["h"] or 0) // 24, e["hi"] // 24
        return f"<b>{lo}-{hi} days</b>" if lo else f"Up to <b>{hi} days</b>"
    if not e["h"]:
        return "Not reported"
    return f"<b>{span(e['h'])}</b>" + (" and counting" if e["status"] == "offline" else "")


CLABEL = {"hacked": "Hacked", "attack": "Attacked", "precaution": "Precaution"}
CORDER = {"hacked": 0, "attack": 1, "precaution": 2}


def row(n, e):
    since = ("By " if e.get("since_approx") else "") + day(e["since"])
    back = ("By " if e.get("back_approx") else "") + day(e["back"]) if e["status"] == "back" else ("–" if e["status"] == "offline" else "Not confirmed")
    cells = [f'<td class="st" data-s="{order[e["status"]]}"><span class="dot {e["status"]}" title="{LABEL[e["status"]]}"></span><span class="vh">{LABEL[e["status"]]}</span></td>',
             f'<th scope="row"><a href="{esc(e["source"])}" target="_blank" rel="noopener">{esc(e["name"])}</a></th>', f'<td>{esc(e["country"])}</td>',
             f'<td class="d" data-s="{e["since"]}"><time datetime="{e["since"]}">{since}</time></td>',
             f'<td data-s="{CORDER[e["cause"]]}"><span class="sq {e["cause"]}"></span>{CLABEL[e["cause"]]}</td>', f'<td data-s="{e.get("back", "")}">{back}</td>', f'<td data-s="{-1 if e["h"] is None else e["h"]}">{length(e)}</td>', f'<td>{esc(e["service"])}</td>']
    return (f'<tr class="more">' if n >= B.SHORT else "<tr>") + "".join(cells) + "</tr>"


title = f"Bank outages: {banks} banks down over cyber threats in the last {B.DAYS} days"   # the words people search for; the heading on the page stays as it is
h1 = f"Banks offline in the last {B.DAYS} days"
desc = (f"Which banks are down? {banks} banks in {countries} countries shut online banking, an app or another service for at least {MIN_HOURS} hours "
        f"after a cyber attack, or as a precaution against one. Updated daily.")
url = "https://batcoinz.com/banks-offline"
style = ('<style>.dot{display:inline-block;width:12px;height:12px;border-radius:50%;vertical-align:middle}.dot.offline{background:#C0392B}.dot.uncertain{background:#E0A526}.dot.back{background:#2E8B57}'
         '.vh{position:absolute;left:-9999px}td.st{width:22px;text-align:center}.dotkey{margin:10px 0 0;font-size:.92em}.dotkey span.dot{margin:0 6px 0 16px}.dotkey span.dot:first-child{margin-left:0}'
         '</style>\n')
stats = [(countries, "countries"), (f"{days(total)}-{days(total_hi)}", "days offline"), (f"{still}-{still_hi}", "banks still offline")]
# Bitcoin's last interruption ended when the split chain rejoined at block 225454, 2013-03-12 06:19:32 UTC (block timestamp, mempool.space).
# The time is written at build time and brought up to date in the visitor's browser.
BTC_UP = dt.datetime(2013, 3, 12, 6, 19, 32, tzinfo=dt.timezone.utc)
def ago(a, b):
    """years, months and days from date a to date b"""
    m = (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)
    y, k = divmod(a.month - 1 + m, 12)
    anchor = dt.date(a.year + y, k + 1, a.day)   # a.day is the 12th, so it exists in every month
    one = lambda n, w: f"{n} {w}{'' if n == 1 else 's'}"
    return f"{one(m // 12, 'year')} {one(m % 12, 'month')} {one((b - anchor).days, 'day')}"


num = {k: len({e["name"] for e in counted if e["cause"] == k}) for k in CLABEL}
LONG = {"hacked": "hacked", "attack": "attacked, no hack confirmed", "precaution": "precaution, no attack reported"}
causebar = ('  <style>.sq{display:inline-block;width:11px;height:11px;border-radius:2px;margin-right:8px;vertical-align:-1px}.hacked{background:#D9659F}.attack{background:#5FA8E8}.precaution{background:#8A97AB}'
            '.cause{max-width:760px;margin:22px auto 16px}.cause .bar{display:flex;gap:2px;height:14px}.cause .bar i{display:block}.cause .bar i:first-child{border-radius:4px 0 0 4px}.cause .bar i:last-child{border-radius:0 4px 4px 0}'
            '.cause .key{display:flex;gap:2px;margin-top:8px;font-size:14px;line-height:1.35;color:var(--ink-muted)}.cause .key b{color:var(--ink);font-size:17px;margin-right:5px}</style>\n'
            '  <div class="cause"><div class="bar">' + "".join(f'<i class="{k}" style="flex:{v}"></i>' for k, v in num.items()) + '</div><div class="key">'
            + "".join(f'<span style="flex:{v}"><b>{v}</b>{LONG[k]}</span>' for k, v in num.items()) + '</div></div>\n')
btcline = (f'  <p class="btcline">Bitcoin network last outage: <a href="#bitcoin"><b id="btc-ago">{ago(BTC_UP.date(), dt.datetime.now(dt.timezone.utc).date())}</b></a> ago</p>\n'
           '  <script>(function(){var e=document.getElementById("btc-ago"),n=new Date(),Y=n.getUTCFullYear(),M=n.getUTCMonth(),d=n.getUTCDate();'
           'var m=(Y-2013)*12+M-2-(d<12?1:0),a=Date.UTC(2013,2+m,12),D=Math.floor((Date.UTC(Y,M,d)-a)/864e5);'
           'function o(x,w){return x+" "+w+(x===1?"":"s")}e.textContent=o(Math.floor(m/12),"year")+" "+o(m%12,"month")+" "+o(D,"day")})();</script>\n')
art = B.ARTICLES["bankhacks"]
RELATED = f'  <p class="related">Related article: <a href="{art[0]}">{art[1]}</a></p>\n'
FAR = f'<span class="far">Related article: <a href="{art[0]}">{art[1]}</a></span>'
header = (style + f'  <div class="big banks"><span class="bigwrap">{banks}</span></div>\n'
          + '  <div class="stats">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in stats) + '</div>\n'
          + causebar + btcline
          + '  <div class="source"><a href="#methodology">Methodology</a> <span class="sep">|</span> <b>updated:</b> ' + day(today.isoformat(), True)
          + ' <span class="sep">|</span> <a href="https://batcoinz.com/">batcoinz.com</a></div>\n'
          + RELATED + '  <div class="dotkey keyrow"><span><span class="dot offline"></span>Still offline<span class="dot uncertain"></span>Status uncertain<span class="dot back"></span>Back online</span>' + FAR + '</div>\n')
head = ["", "Bank", "Country", "Offline since", "Cause", "Back online", "Time offline", "What was shut"]
sorts = {"": ' data-num="n"', "Cause": ' data-num="n"', "Offline since": ' data-num="d"', "Back online": ' data-num="d"', "Time offline": ' data-num="n"'}
li = lambda xs: "<ul>" + "".join(f"<li>{x}</li>" for x in xs) + "</ul>"
method = f'''<section class="method" id="methodology">
<h2>Methodology</h2>
<p><b>Confirmed by:</b> the bank, its supplier, a regulator or a news report.</p>
<h3>How the table is built</h3>
<p>Every day, we search news reports in several languages and notices from banks, their suppliers and regulators. We add a bank when all three of these are true:</p>
{li(["It took a customer service offline: online banking, an app, a website, cards, transfers or cash machines.",
     "It did so after a cyberattack, a suspected cyberattack, or as a precaution against one. The bank, its supplier, a regulator or a news report quoting one of them has said so.",
     f"The service was off for at least {MIN_HOURS} hours."])}
<h3 id="offline">What we leave out</h3>
<p>Banks also go offline for maintenance, faults and failed updates. We don’t count those outages unless the bank later says that an attack, or a precaution against one, was the reason. We also leave out a bank that takes down only its public website while customers can still bank online.</p>
<p>When a bank announces a stop in advance, we add it on the day the service goes off. Stops shorter than {MIN_HOURS} hours aren’t counted. If nobody has reported how long a service was off, we leave the bank out and keep checking.</p>
<h3 id="bitcoin">The Bitcoin network</h3>
<p>The Bitcoin network has had two outages since it began in January 2009. The first lasted 8 hours 27 minutes, in August 2010. The second lasted 6 hours 20 minutes and ended on March 12, 2013. The time at the top of the page is counted from that day.</p>
<h3 id="status">What the three colors mean</h3>
{li(["<b>Red:</b> still offline, confirmed within the last 3 days.",
     "<b>Green:</b> back online, confirmed by the bank or a news report.",
     "<b>Amber:</b> uncertain. The service was off when we last found a report, that report is more than 3 days old, and nobody has reported that it is back."])}
<h3 id="cause">What caused each stop</h3>
{li(["<b>Hacked:</b> someone got into the bank’s systems, or its supplier’s, without permission. The test is the same as for the <a href=\"/banks-hacked#hacked\">banks hacked</a> table.",
     "<b>Attacked:</b> the bank, its supplier or a regulator reported an attack, an attempt or suspicious activity, and nobody has confirmed that anyone got in.",
     "<b>Precaution:</b> the bank shut the service because of the threat of an attack, and no attack on it has been reported."])}
<p>Banks often say little at first. When a bank later confirms a hack, we change its cause.</p>
<h3 id="time">How the time offline is counted</h3>
<p>For a bank that is back online, we count the whole days between the day the service went off and the day it came back. If the length was reported in hours, we use the hours. Some reports say only that a service was off overnight, and we count those as 8 hours. For a bank that is still offline, we count to today, so the figure rises each day.</p>
<p>Amber banks have a range, because we don’t know whether the service is back. For example, if a service went off 12 days ago and was last confirmed off 5 days ago, we show 7-12 days.</p>
<p>The totals at the top of the page are ranges for the same reason. The low figure treats every amber bank as back online since its last confirmed day, and the high figure treats it as still offline today. A bank that stopped a service twice is counted as one bank, and the days from both stops are added.</p>
<p>Bangladesh is a special case. On December 27, the heads of several banks said that most banks there were back online, and they didn’t name each one. For the banks they didn’t name, we count no further than December 27, and we leave them out of the number still offline.</p>
<h3 id="checks">How each bank is rechecked</h3>
<p>We check every red and amber bank at least every three days, for up to 60 days after its service went off:</p>
<ol><li>We look for a new statement from the bank, its supplier or a regulator, and for recent news reports.</li>
<li>If the service is back, we record the day and the row turns green. If it is confirmed as still off, the row stays red, or goes from amber back to red.</li>
<li>If we find nothing new for 3 days, a red row turns amber.</li></ol>
<p>Some of these banks turn out to have been hacked. When that is confirmed, we add the bank to the <a href="/banks-hacked">banks hacked</a> table as well, and it stays in this one.</p>
</section>'''
foot = ""
ld = {"@context": "https://schema.org", "@type": "Dataset", "name": h1, "description": desc, "url": url, "creator": {"@type": "Person", "name": "Daniel Batten"}, "dateModified": today.isoformat()}
def within(n):
    c = today - dt.timedelta(days=n - 1)
    r = [e for e in counted if D(e["since"]) >= c]
    b, k = len({e["name"] for e in r}), len({e["country"] for e in r if not e.get("region")})
    if not r:
        return "None so far." if n == 1 else "No banks."
    return f"{b} bank{'' if b == 1 else 's'} in {k} {'country' if k == 1 else 'countries'}."


ask = "How many banks took a service offline"
qa_pairs = [(f"{ask} today?", within(1))] + [(f"{ask} in the last {n} days?", within(n)) for n in (7, 30)]   # today, 7 days, 30 days, in that order
qa = "".join(f'  <p class="qa{" first" if i == 0 else ""}"><b>{q}</b> {a}</p>\n' for i, (q, a) in enumerate(qa_pairs))
# The same questions and answers that are visible on the page, marked up for search engines as on the other two tables
faq = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa_pairs]}
faqld = '<script type="application/ld+json">' + json.dumps(faq, ensure_ascii=False).replace("</", "<\\/") + '</script>'
s = open("breaches-template.html", encoding="utf-8").read()
rep = {"TITLE": esc(title), "DESC": esc(desc), "URL": url, "H1": h1, "LD": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"), "HEADER": header, "LONGER": "", "MISSED": "bank", "QA": qa, "FAQLD": faqld,
       "CITEURL": url.replace("https://", ""), "SHORT": B.SHORT, "IMAGE": f"https://beest.batcoinz.com/og/banks-offline.jpg?d={today.isoformat()}-{banks}", "ALT": esc(title), "NEXT": B.read_next("offline"),
       "SHOWALL": (f'<p class="showall"><button type="button">Show all banks</button></p>' if len(rows) > B.SHORT else ""),
       "HEAD": "".join(f'<th scope="col" class="sort" tabindex="0"{sorts.get(h, "")}>{h}</th>' if n < len(head) - 1 else f'<th scope="col">{h}</th>' for n, h in enumerate(head)),
       "ROWS": "\n".join(row(n, e) for n, e in enumerate(rows)), "FOOT": foot, "TOP": "", "METHOD": method, "NOTE": "", "KIND": "banks"}
for k, v in rep.items():
    s = s.replace("{{" + k + "}}", str(v))
navv = hashlib.sha1(open("nav.js", "rb").read()).hexdigest()[:10]
s = s.replace('<script src="nav.js"></script>', f'<script src="{B.BASE}nav.js?v={navv}"></script>')
build = hashlib.sha1(s.encode("utf-8")).hexdigest()[:10]
s = s.replace("{{BUILD}}", build)
builds = json.load(open("builds.json", encoding="utf-8"))
builds["banks-offline.html"] = build
json.dump(builds, open("builds.json", "w", encoding="utf-8"), indent=1, sort_keys=True)
assert "{{" not in s
open(os.path.join(HERE, "banks-offline.html"), "w", encoding="utf-8").write(s)
import preview
preview.draw("og/banks-offline.jpg", h1, str(banks), "", stats, bg=OG_BG)
hacked_list = {e["name"] for e in json.load(open("breaches.json", encoding="utf-8")) if e.get("bank")}
print("Check the cause: on the hacked table, not marked hacked here:", [e["name"] for e in rows if e["name"] in hacked_list and e["cause"] != "hacked"])
print(title, "| causes", num, "| days", days(total), days(total_hi), "| still", still, still_hi, "| still offline", still, "| rows", len(rows), "| counted", len(counted), "| left out", unknown)

# ALL THREE TABLES, BOTH WAYS (Daniel, January 1, 2027): a fact added to one table is tested against the other two in the same run.
# Each name printed below needs an entry in the table named, or its reason in a not_hacked, not_offline or not_kyc field.
import re
def _l(f): return json.load(open(f, encoding="utf-8"))
_b, _u, _x, _o = _l("breaches.json"), _l("breaches-unsettled.json"), _l("breaches-excluded.json"), _l("banks-offline.json")
_judged = {n for e in _u + _x + [e for e in _b if e.get("bank")] for n in [e["name"], *e.get("covers", [])]}
_on = {e["name"] for e in _o}
_recent = [e for e in _b if e["disclosed"] >= (today - dt.timedelta(days=B.DAYS - 1)).isoformat()]
_id = r"social security|\bID\b|passport|licen[sc]e|identity|birth"
_off = r"shut|stopp|offline|\bdown\b|unavailable|suspend|outage|halt"
_todo = {
    "Banks Hacked (or unsettled, or excluded)": {e["name"] for e in _o if e["cause"] in ("attack", "hacked") and e["name"] not in _judged}
        | {e["name"] for e in _recent if e.get("kyc") and not e.get("bank") and not e.get("not_hacked") and re.search("bank|credit union", e["name"] + " " + (e.get("sector") or ""), re.I)},
    "Banks Offline": {e["name"] for e in [e for e in _recent if e.get("bank")] + _u + _x if re.search(_off, e["what"], re.I) and not e.get("not_offline")
        and e["name"] not in _on and not any(n.startswith(e["name"]) for n in _on)},
    "KYC Breaches": {e["name"] for e in _recent if e.get("bank") and not e.get("kyc") and not e.get("not_kyc") and re.search(_id, e["what"], re.I)},
}
for _t, _n in _todo.items():
    if _n:
        print(f"NOT YET TESTED for {_t}:", sorted(_n))
