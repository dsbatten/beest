"""Build the two rolling 60-day security tables, banks-hacked.html and kyc-breaches.html, from breaches.json.

Run by the daily GitHub job, so entries drop off after 60 days even when nothing new has been added. Every row is
written into the page as plain HTML so search engines can read it. New incidents are added to breaches.json only.

breaches.json, one entry per bank or company per incident:
  name, country, disclosed (YYYY-MM-DD, or YYYY-MM when the day is not known: it is then treated as the 1st), records (whole number, or null when no figure was given), what, source (link)
  bank: true  -> counts on the banks page     kyc: true -> counts on the KYC page (needs sector; kyc_what replaces what there)
  kyc_records: the figure for the KYC page when only some of the records held ID numbers, birth dates or ID documents
  no_data: true -> money or a service was hit and no records were involved
  via: supplier the breach came through       usd: money taken, US dollars       max: true -> figure is an upper limit
  The name links to the source. Rows run oldest first; within a day, entries with a figure come first.
  group: entries sharing one records figure; it is counted once
kyc-evidence-checked.txt holds the date of the last monthly search for evidence that KYC prevents crime (log: kyc-evidence-log.md).
breaches-checked.txt holds the date the news and the outside trackers were last searched.
"""
from urllib.parse import urlparse
import hashlib
import datetime as dt
import html
import json
import re

import kyc_method

DAYS = 60
SINCE = "2026-10-28"  # the first day the lists cover
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
BASE = "https://batcoinz.com/beest/"
esc = lambda s: html.escape(str(s), quote=True)


def day(iso, year=False):
    if len(iso) == 7:
        return MONTHS[int(iso[5:]) - 1]
    y, m, d = map(int, iso.split("-"))
    return f"{MONTHS[m - 1]} {d}" + (f", {y}" if year else "")


def start(e):
    """The date used for the window. A month with no day counts from the 1st, so the entry never stays too long."""
    return e["disclosed"] if len(e["disclosed"]) == 10 else e["disclosed"] + "-01"


def short(n):
    if n >= 1e6:
        return f"{n / 1e6:.1f}M"
    if n >= 1e4:
        return f"{n / 1e3:.0f}K"
    return f"{n:,}"


def money(n):
    return f"${n / 1e6:.1f}M" if n >= 1e6 else f"${n / 1e3:.0f}K"


def records(rows):
    groups, total = {}, 0
    for e in rows:
        if e.get("group"):
            groups[e["group"]] = e["records"] or 0
        else:
            total += e["records"] or 0
    return total + sum(groups.values())


def check(entries):
    seen = set()
    for e in entries:
        assert re.fullmatch(r"20\d\d-\d\d(-\d\d)?", e["disclosed"]), e
        assert e["source"].startswith("https://") or e["source"].startswith("http://"), e
        assert e["records"] is None or (isinstance(e["records"], int) and e["records"] > 0), e
        assert e["name"] and e["country"] and e["what"] and (e.get("bank") or e.get("kyc")), e
        assert not e.get("kyc") or e.get("sector"), e
        key = (e["name"], e["disclosed"])
        assert key not in seen, f"duplicate {key}"
        seen.add(key)


def rows_html(rows, kind):
    out = []
    for e in rows:
        rec = "Not disclosed" if e["records"] is None else ("Up to " if e.get("max") else "") + f"<b>{short(e['records'])}</b>"
        if e.get("no_data"):
            rec = "–"
        via = f" <i>(via {esc(e['via'])})</i>" if e.get("via") else ""
        cells = [f'<th scope="row"><a href="{esc(e["source"])}" target="_blank" rel="noopener">{esc(e["name"])}</a>{via}</th>', f'<td>{esc(e["country"])}</td>']
        if kind == "kyc":
            cells.append(f'<td>{esc(e["sector"])}</td>')
        cells.append(f'<td class="d"><time datetime="{e["disclosed"]}">{day(e["disclosed"])}</time></td>')
        cells.append(f"<td>{rec}</td>")
        if kind == "banks":
            cells.append(f'<td>{"<b>" + money(e["usd"]) + "</b>" if e.get("usd") else "–"}</td>')
        cells.append(f'<td>{esc(e.get("kyc_what", e["what"]) if kind == "kyc" else e["what"])}</td>')
        out.append("<tr>" + "".join(cells) + "</tr>")
    return "\n".join(out)


def page(kind, entries, today, checked):
    flag = "bank" if kind == "banks" else "kyc"
    flagged = [e for e in entries if e.get(flag)]
    if kind == "kyc":
        flagged = [dict(e, records=e.get("kyc_records", e["records"])) for e in flagged]
    allrows = [e for e in flagged if start(e) >= SINCE]
    cutoff = (today - dt.timedelta(days=DAYS - 1)).isoformat()
    rows = sorted((e for e in flagged if start(e) >= cutoff), key=lambda e: (start(e), not (e["records"] or e.get("usd")), -(e["records"] or 0), -e.get("usd", 0)))
    names = lambda r: len({e["name"] for e in r})
    places = lambda r: len({e["country"] for e in r})
    blank = sum(1 for e in rows if e["records"] is None and not e.get("no_data"))
    if kind == "banks":
        file, h1 = "banks-hacked.html", f"Banks hacked in the last {DAYS} days"
        big, biglabel = names(rows), ""  # shown on a line of its own under the heading
        title = f"Banks hacked in the last {DAYS} days: {names(rows)} banks in {places(rows)} countries"
        stats = [(places(rows), "countries"), (short(records(rows)), "records exposed")]  # the count of banks is in the heading
        foot = f'<tfoot><tr><th scope="row">Total</th><td></td><td></td><td><b>{short(records(rows))}</b></td><td><b>{money(sum(e.get("usd", 0) for e in rows))}</b></td><td></td></tr></tfoot>'
        longer = f"Since {day(SINCE, True)}: {names(allrows)} banks in {places(allrows)} countries, {short(records(allrows))} records exposed and ${sum(e.get('usd', 0) for e in allrows) / 1e6:.0f}M taken."
        head = ["Bank", "Country", "Disclosed", "Records", "Money taken", "What happened"]
        note = ("These are the incidents we’ve found, so the real totals are higher. A bank is listed when an attack exposed its customers’ records, took money or shut a service, "
                "including through a supplier. Leaks by a bank’s own staff aren’t listed here.")
        desc = f"{names(rows)} banks in {places(rows)} countries disclosed a cyberattack or data breach in the {DAYS} days to {day(today.isoformat(), True)}. Each one with its date, scale and source."
    else:
        foot = ""
        file, h1 = "kyc-breaches.html", f"KYC breaches: last {DAYS} days"
        big, biglabel = short(records(rows)), "records exposed"  # the total on a line of its own, its label straight after
        title = f"KYC data breaches in the last {DAYS} days: {short(records(rows))} records exposed"
        stats = [(names(rows), "companies"), (places(rows), "countries")]
        longer = f"Since {day(SINCE, True)}: {names(allrows)} companies and {short(records(allrows))} records exposed."
        head = ["Company", "Country", "Sector", "Disclosed", "Records", "What was exposed"]
        note = ("These are the breaches we’ve found, so the real totals are higher. A company is listed when it has to check its customers’ identity by law (Know Your Customer rules, or KYC), "
                "or handles those checks for others, and customers’ identity details were exposed.")
        desc = f"{names(rows)} companies that check customers' IDs disclosed a data breach in the {DAYS} days to {day(today.isoformat(), True)}, exposing {short(records(rows))} records. Each one with its source."
    if cutoff <= SINCE:
        longer = ""  # the window already reaches back to the first day covered
    note += f" “Not disclosed” means no figure has been given ({blank} of the {len(rows)} entries). Amounts taken in other currencies are converted to US dollars." if kind == "banks" else f" “Not disclosed” means no figure has been given ({blank} of the {len(rows)} entries)."
    top = method = ""
    # Where the data comes from: the same block on both pages, with the count of sites worked out from the rows shown.
    sites = len({urlparse(e["source"]).netloc.replace("www.", "") for e in rows})
    lists = [("matt.security", "https://matt.security/bank-hacks"), ("nigelwalsh.com", "https://nigelwalsh.com/cyber"), ("hacked.com", "https://hacked.com/"),
             ("cyberbreaches.org", "https://cyberbreaches.org/en/sector/finance"), ("cyberoutages.com", "https://cyberoutages.com/"), ("frenchbreaches.com", "https://frenchbreaches.com/"),
             ("databreach.watch", "https://databreach.watch/breaches/banking"), ("hellobanker.in", "https://hellobanker.in/")]
    who, body = ("bank", "bank") if kind == "banks" else ("company", "company")
    outlets = ("Rocket Boys in Japan, The Daily Star in Bangladesh and the Central News Agency in Taiwan" if kind == "banks"
               else "The Register, BleepingComputer and The Record")
    sources = f"""<h3 id="sources">Where the data comes from</h3>
<p>Each {who}’s name in the table links to the page its entry came from. The {len(rows)} entries link to {sites} different sites, of three kinds:</p>
<ul><li><b>First-hand notices:</b> statements from the {"banks" if kind == "banks" else "companies"} themselves, regulators, courts, government bodies and stock exchange filings.</li>
<li><b>News outlets:</b> searched by region and in local languages. Examples are {outlets}.</li>
<li><b>Outside lists:</b> we check our table against {", ".join(f'<a href="{u}" rel="noopener" target="_blank">{n}</a>' for n, u in lists)}, and the breach lists published by the attorneys general of Massachusetts, Texas and California. A listing there isn’t enough. We add an incident only after opening a page that shows the {body} or an official body disclosed it.</li></ul>"""
    if kind == "banks":
        li = lambda items: "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
        suppliers = sum(1 for e in rows if e.get("via"))
        no_records = sum(1 for e in rows if e.get("no_data"))
        method = f"""<section class="method" id="methodology">
<h2>Methodology</h2>
<h3>How the table is built</h3>
<p>Every day, we search news reports in several languages, notices from banks and regulators, stock exchange filings, and the breach lists that US states publish. We add a bank when both of these are true:</p>
{li(["A cyberattack or data leak exposed its customers’ records, took money, or took one of its services offline, such as online banking or cash machines. This includes an attack on a supplier that held the bank’s data.",
     "The bank, a regulator, a court, a government body or a stock exchange filing has disclosed it. A claim made only by the hackers isn’t enough."])}
<p>Three things aren’t listed: leaks by a bank’s own staff, outages whose cause hasn’t been disclosed, and attacks that failed, where no records were exposed, no money was taken and no service went offline.</p>
<p>We may have missed some incidents, because some are reported only in local news or official filings that our daily searches don’t reach. So the real totals are likely higher. Each incident leaves the table after {DAYS} days.</p>
{sources}
<h3>What the figures mean</h3>
{li([f"<b>Banks:</b> each bank is counted once, however many incidents it had in the {DAYS} days. {suppliers} of the {len(rows)} entries came through a supplier, and those are marked “via”.",
     f"<b>Records:</b> the figure given by the bank, a regulator or a named investigator. “Up to” marks an upper limit. “Not disclosed” means no figure has been given ({blank} of the {len(rows)} entries), and we count those as zero. A dash means no records were involved, because money was taken or a service was taken offline ({no_records} entries). When several banks share one figure from the same supplier breach, we count it once in the total.",
     "<b>Money taken:</b> the amount confirmed stolen from the bank or its customers. Amounts in other currencies are converted to US dollars at the exchange rate on that date. Preliminary or disputed totals aren’t used.",
     "<b>Disclosed:</b> the date the incident was made public. When only the month is known, we show the month and count it from the 1st."])}
</section>"""
        note = ""  # the methodology says it
    if kind == "kyc":
        crimes = short(round(records(rows) * kyc_method.SHARE))
        attempts = short(round(records(rows) * kyc_method.ATTEMPT_SHARE))
        top, method = kyc_method.top(attempts, crimes), kyc_method.method(short(records(rows)), attempts, crimes, blank, len(rows), day(open("kyc-evidence-checked.txt").read().strip(), True), sources, round(records(rows) * kyc_method.SHARE), DAYS)
        note = ""  # the methodology says it
    url = BASE + file
    # The image shown when the page is shared. It is redrawn with today's figures, and its address carries the date,
    # because social sites keep a copy of an image for as long as its address stays the same.
    img = "og/" + file.replace(".html", ".jpg")
    extra = stats + ([(money(sum(e.get("usd", 0) for e in rows)), "taken")] if kind == "banks" else [])
    try:
        import preview
        preview.draw(img, h1 if kind == "banks" else f"KYC breaches in the last {DAYS} days", big, biglabel, extra)
    except ImportError:
        pass
    image = f"https://beest.batcoinz.com/{img}?d={today.isoformat()}"
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": h1, "description": desc, "url": url, "publisher": {"@type": "Organization", "name": "Batcoinz", "url": "https://batcoinz.com/"},
          "isAccessibleForFree": True, "temporalCoverage": f"{cutoff}/{today.isoformat()}", "dateModified": today.isoformat()}
    s = open("breaches-template.html", encoding="utf-8").read()
    source = ('  <div class="source"><b>source:</b> bank, regulator and news reports <span class="sep">|</span> <b>updated:</b> ' + day(checked, True)
              + ' <span class="sep">|</span> <a href="https://batcoinz.com/">batcoinz.com</a></div>\n')
    figures = '  <div class="stats">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in stats) + '</div>\n'
    # The headline figure on its own line (the label, if any, hangs to its right so the figure stays centred), then the other figures, then the source line.
    label = f'<span class="biglabel">{biglabel}</span>' if biglabel else ""
    header = f'  <div class="big {kind}"><span class="bigwrap">{big}{label}</span></div>\n' + figures + source
    rep = {"TITLE": esc(title), "DESC": esc(desc), "URL": url, "H1": h1, "LD": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
                      "HEADER": header, "LONGER": longer, "IMAGE": image, "ALT": esc(title),
           "HEAD": "".join(f'<th scope="col">{h}</th>' for h in head), "ROWS": rows_html(rows, kind), "FOOT": foot, "TOP": top, "METHOD": method, "NOTE": f'<p class="note">{note}</p>' if note else "", "KIND": kind}
    for k, v in rep.items():
        s = s.replace("{{" + k + "}}", str(v))
    assert "{{" not in s.replace("{{BUILD}}", "")
    # A short fingerprint of the finished page. nav.js compares it with builds.json, and if a visitor has been
    # given an out-of-date copy of the page (batcoinz.com/beest/ sits behind a cache), it loads the current one.
    # nav.js is requested with its own fingerprint, because batcoinz.com/beest/ keeps a plain nav.js for 7 days.
    navv = hashlib.sha1(open("nav.js", "rb").read()).hexdigest()[:10]
    s = s.replace('<script src="nav.js"></script>', f'<script src="nav.js?v={navv}"></script>')
    build = hashlib.sha1(s.encode("utf-8")).hexdigest()[:10]
    s = s.replace("{{BUILD}}", build)
    open(file, "w", encoding="utf-8").write(s)
    try:
        builds = json.load(open("builds.json", encoding="utf-8"))
    except (OSError, ValueError):
        builds = {}
    builds[file] = build
    json.dump(builds, open("builds.json", "w", encoding="utf-8"), indent=1, sort_keys=True)
    print(file, title, "|", longer)


if __name__ == "__main__":
    data = json.load(open("breaches.json", encoding="utf-8"))
    check(data)
    # The site's day is Costa Rica's (UTC-6), where the refresh is read.
    now = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=6)).date()
    last = open("breaches-checked.txt").read().strip()
    for k in ("banks", "kyc"):
        page(k, data, now, last)
