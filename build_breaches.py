"""Build the two rolling 60-day security tables, banks-hacked.html and kyc-breaches.html, from breaches.json.

Run by the daily GitHub job, so entries drop off after 60 days even when nothing new has been added. Every row is
written into the page as plain HTML so search engines can read it. New incidents are added to breaches.json only.

breaches.json, one entry per bank or company per incident:
  name, country, disclosed (YYYY-MM-DD, or YYYY-MM when the day is not known: it is then treated as the 1st), records (whole number, or null when no figure was given), what, source (link)
  bank: true  -> counts on the banks page     kyc: true -> counts on the KYC page (needs sector; kyc_what replaces what there)
  kyc_records: the figure for the KYC page when only some of the records held ID numbers, birth dates or ID documents
  no_data: true -> money or a service was hit and no records were involved
  via: supplier the breach came through       usd: money taken, US dollars       max: true -> figure is an upper limit
  usd_unknown: true -> money was taken from this bank, and no amount has been disclosed yet
  usd_checking: true -> the bank was attacked in an incident where money was taken from other banks, and it is not yet
                        confirmed whether this bank lost money. Shown as "Being verified"; not counted as a bank that had money taken
  The name links to the source. Rows run newest first; within a day, entries with a figure come first.
  group: entries sharing one records figure; it is counted once
  hack (every bank entry added from December 30, 2026): how the entry passes the banks-table test, written down BEFORE it is added:
      basis: "records exposed" | "money taken" | "access stated"     by: who says so (the bank, its supplier, a regulator, a court)
      words: what that source says, in its own terms, put into English
    The test: someone got into the bank's systems, or a supplier's, without permission. A source that only says "cyber incident",
    "security incident" or that data was "affected", without saying anyone got in or that data was taken, exposed or accessed,
    does NOT pass: the entry goes in breaches-unsettled.json. The build refuses a new bank entry without this field.
  kyc_test (every KYC entry added from December 30, 2026): how the entry passes the KYC-table test:
      covered: why the company counts (it must identify customers by law, or it runs those checks or holds those files for companies that do)
      ids: which identifier was exposed with the name (ID number, birth date or ID document)     by: who confirmed it
    The build refuses a new KYC entry without this field. Reports sent through the form, lists from search engines and trackers are leads only.
kyc-evidence-checked.txt holds the date of the last monthly search for evidence that KYC prevents crime (log: kyc-evidence-log.md).
breaches-checked.txt holds the date the news and the outside trackers were last searched.
"""
from urllib.parse import urlparse
import hashlib
import datetime as dt
import html
import json
import os
import re

import kyc_method
import datafiles

DAYS = 60
SINCE = "2026-10-28"  # the first day the lists cover
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
BASE = "https://batcoinz.com/beest/"
# The two tables are shown at the top level of batcoinz.com, under their names. These are the addresses to share.
TOP = {"banks-hacked.html": "https://batcoinz.com/banks-hacked", "kyc-breaches.html": "https://batcoinz.com/kyc-data-breaches"}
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


GATE_FROM = "2026-12-30"   # entries first seen from this day must say how they pass the test (see the notes at the top)
ACCESS_WORDS = ("access", "exposed", "stolen", "stole", "taken", "took", "leak", "download", "copied", "published", "exfiltrat", "extract",
                "intru", "broke in", "breach", "ransomware", "hack", "withdr", "transferred", "theft", "compromis", "obtained", "viewed")


def first_seen(path):
    try:
        return json.load(open(path, encoding="utf-8")).get("first_seen", {})
    except (OSError, ValueError):
        return {}


def gate(e, banks_seen, kyc_seen):
    """Refuses a new entry that does not say how it passes the definition. Older entries are not checked."""
    key = f'{e["name"]}|{e["disclosed"]}'
    if e.get("bank") and banks_seen.get(key, GATE_FROM) >= GATE_FROM:
        h = e.get("hack") or {}
        why = ("A new bank entry needs \"hack\": {\"basis\", \"by\", \"words\"}. Hacked means someone got in without permission. "
               "If the source only says cyber incident, or that data was affected, the entry belongs in breaches-unsettled.json.")
        assert h.get("basis") in ("records exposed", "money taken", "access stated") and h.get("by") and h.get("words"), f'{e["name"]}: {why}'
        assert any(w in h["words"].lower() for w in ACCESS_WORDS), f'{e["name"]}: the source words do not say anyone got in or took data. {why}'
        assert h["basis"] != "money taken" or e.get("usd") or e.get("usd_unknown"), f'{e["name"]}: basis is money taken, so usd or usd_unknown is needed'
        assert h["basis"] != "records exposed" or not e.get("no_data"), f'{e["name"]}: basis is records exposed, so no_data cannot be true'
    if e.get("kyc") and kyc_seen.get(key, GATE_FROM) >= GATE_FROM:
        k = e.get("kyc_test") or {}
        assert k.get("covered") and k.get("ids") and k.get("by"), (
            f'{e["name"]}: a new KYC entry needs "kyc_test": {{"covered", "ids", "by"}}: why the company must identify customers '
            "(or runs those checks), which identifier was exposed with the name, and who confirmed it.")


def check(entries):
    seen = set()
    banks_seen, kyc_seen = first_seen("banks-history.json"), first_seen("kyc-history.json")
    for e in entries:
        gate(e, banks_seen, kyc_seen)
        assert re.fullmatch(r"20\d\d-\d\d(-\d\d)?", e["disclosed"]), e
        assert e["source"].startswith("https://") or e["source"].startswith("http://"), e
        assert e["records"] is None or (isinstance(e["records"], int) and e["records"] > 0), e
        assert e["name"] and e["country"] and e["what"] and (e.get("bank") or e.get("kyc")), e
        assert not e.get("kyc") or e.get("sector"), e
        key = (e["name"], e["disclosed"])
        assert key not in seen, f"duplicate {key}"
        seen.add(key)


SHORT = 20  # rows shown before the "Show all" button


def medians(rows):
    """The middle disclosed figure for records and for money, used as a placeholder where a bank has not disclosed one."""
    import statistics
    rec = [e["records"] for e in rows if e["records"]]
    usd = [e["usd"] for e in rows if e.get("usd")]
    return (round(statistics.median(rec)) if rec else 0), (round(statistics.median(usd)) if usd else 0)


def missing(rows):
    """How many rows have records not disclosed, and how many have money not disclosed."""
    return (sum(1 for e in rows if e["records"] is None and not e.get("no_data")), sum(1 for e in rows if e.get("usd_unknown") and not e.get("usd")))


SORTS = {"Disclosed": ' data-num="d"', "Records": ' data-num="n"', "Money taken": ' data-num="n"'}   # columns that sort as dates or figures
PREVIEW_BG = {"banks": "#2A1E52", "kyc": "#0F3B2A"}   # preview-image backgrounds: violet for the banks table, green for the KYC table
NEW_TODAY = set()   # (name, disclosed) of the KYC entries first seen today; rows_html marks them
NEW_BANKS = set()   # the same for the banks table


def banks_first_seen(allrows, today, path="banks-history.json"):
    """Keeps the day each bank incident was first seen, so today's additions can be marked in the table."""
    hist = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    seen, day_ = hist.setdefault("first_seen", {}), today.isoformat()
    for e in allrows:
        seen.setdefault(f'{e["name"]}|{e["disclosed"]}', day_)
    json.dump(hist, open(path, "w", encoding="utf-8"), indent=1, sort_keys=True, ensure_ascii=False)
    NEW_BANKS.clear()
    NEW_BANKS.update(tuple(k.rsplit("|", 1)) for k, d in seen.items() if d == day_)


def added_today(allrows, today, path="kyc-history.json"):
    """Records added to the KYC list today: today's running total since SINCE, less the total on the last earlier day on file.
    The running total never drops a breach, so a breach leaving the 60-day table doesn't show as a fall. A figure revised down counts as 0.
    The file also keeps the day each entry was first seen, so today's additions can be marked in the table."""
    hist = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {}
    totals, seen, day_ = hist.setdefault("totals", {}), hist.setdefault("first_seen", {}), today.isoformat()
    totals[day_] = total = records(allrows)
    for e in allrows:
        seen.setdefault(f'{e["name"]}|{e["disclosed"]}', day_)
    json.dump(hist, open(path, "w", encoding="utf-8"), indent=1, sort_keys=True, ensure_ascii=False)
    NEW_TODAY.clear()
    NEW_TODAY.update(tuple(k.rsplit("|", 1)) for k, d in seen.items() if d == day_)
    earlier = [d for d in totals if d < day_]
    return max(0, total - totals[max(earlier)]) if earlier else 0


def rows_html(rows, kind):
    out = []
    none = '<span class="none">None reported</span>'
    for n, e in enumerate(rows):
        rec = "Not disclosed" if e["records"] is None else ("Up to " if e.get("max") else "") + f"<b>{short(e['records'])}</b>"
        if e.get("no_data"):
            rec = none if kind == "banks" else "–"
        via = f" <i>(via {esc(e['via'])})</i>" if e.get("via") else ""
        if kind == "kyc" and (e["name"], e["disclosed"]) in NEW_TODAY:
            if e is max((x for x in rows if (x["name"], x["disclosed"]) in NEW_TODAY), key=lambda x: x["records"] or 0):
                via += '<span id="added-today"></span>'   # the "today" figures link to the biggest of today's additions
        cells = [f'<th scope="row"><a href="{esc(e["source"])}" target="_blank" rel="noopener">{esc(e["name"])}</a>{via}</th>', f'<td>{esc(e["country"])}</td>']
        if kind == "kyc":
            cells.append(f'<td>{esc(e["sector"])}</td>')
        cells.append(f'<td class="d" data-s="{e["disclosed"]}"><time datetime="{e["disclosed"]}">{day(e["disclosed"])}</time></td>')
        cells.append(f'<td data-s="{-1 if e["records"] is None else e["records"]}">{rec}</td>')   # data-s is what the column sorts by
        if kind == "banks":
            cells.append(f'<td data-s="{e.get("usd") or (-1 if e.get("usd_unknown") else -2)}">{"<b>" + money(e["usd"]) + "</b>" if e.get("usd") else "Not disclosed" if e.get("usd_unknown") else "Being verified" if e.get("usd_checking") else none}</td>')
        cells.append(f'<td>{esc(e.get("kyc_what", e["what"]) if kind == "kyc" else e["what"])}</td>')
        cls = " ".join((["more"] if n >= SHORT else []) + (["new"] if (e["name"], e["disclosed"]) in (NEW_TODAY if kind == "kyc" else NEW_BANKS) else []))
        out.append((f'<tr class="{cls}">' if cls else "<tr>") + "".join(cells) + "</tr>")
    return "\n".join(out)


ARCHIVE_GAP = 10  # the "all incidents" page appears once it holds this many more rows than the 60-day table
ARTICLES = {  # the article offered under each table: (address, title, live from, in UTC)
    "cbdc": ("https://batcoinz.com/cbdc-digital-id-biometrics-risks/", "How CBDCs, Biometric Data and Digital IDs Together Expose You to Risk in the AI Age", "2026-12-26T14:00", ""),
    "bankhacks": ("https://batcoinz.com/bank-hacks-2026/", "After a Bank Hack, What Happens to Your Data?", "2026-12-28T14:00", "The scams that follow once customers’ details have leaked."),
}


def article(kind):
    """The article offered on a table page. The banks page switches to the bank hacks article once it is live."""
    utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M")
    return ARTICLES["bankhacks"] if kind in ("banks", "offline") and utc >= ARTICLES["bankhacks"][2] else ARTICLES["cbdc"]


def read_next(kind):
    """The other two tables, two more links and a newsletter button, shown straight after the table so a reader on a phone meets them before the methodology.
    Each link is a whole block, so it is easy to tap."""
    art = article(kind)
    tables = {"banks": (TOP["banks-hacked.html"], "Banks hacked in the last 60 days", "Every bank with a confirmed hack, updated daily."),
              "offline": ("https://batcoinz.com/banks-offline", "Banks offline in the last 60 days", "Banks that shut a service after a cyber attack or as a precaution."),
              "kyc": (TOP["kyc-breaches.html"], "KYC data breaches in the last 60 days", "Companies that check customers’ IDs and had those details exposed.")}
    cards = [v for k, v in tables.items() if k != kind] + [(art[0], art[1], art[3]), ("https://batcoinz.com/start-here/", "Start here", "Bitcoin and energy in five articles, for readers new to both.")]
    card = lambda u, t, d: f'<li><a href="{u}"><b>{t}</b>{"<span>" + d + "</span>" if d else ""}</a></li>'
    return f"""<section class="method next" id="read-next">
<h2>Read next</h2>
<ul>
{"".join(card(*c) for c in cards)}
</ul>
<p class="sub"><a class="btn" href="https://newsletter.batcoinz.com/">Subscribe to the newsletter</a> <span>New research by email, in The Bitcoin Adoption Letter.</span></p>
</section>"""


def page(kind, entries, today, checked, whole=False):
    flag = "bank" if kind == "banks" else "kyc"
    flagged = [e for e in entries if e.get(flag)]
    if kind == "kyc":
        flagged = [dict(e, records=e.get("kyc_records", e["records"])) for e in flagged]
    allrows = [e for e in flagged if start(e) >= SINCE]
    cutoff = (today - dt.timedelta(days=DAYS - 1)).isoformat()
    # Newest first; within a day, the largest first, and entries with no figure last.
    order = lambda r: sorted(sorted(r, key=lambda e: (not (e["records"] or e.get("usd")), -(e["records"] or 0), -e.get("usd", 0))), key=start, reverse=True)
    window = order([e for e in flagged if start(e) >= cutoff])
    archive = len(allrows) - len(window) >= ARCHIVE_GAP   # is there an "all incidents" page yet?
    if whole and not archive:
        return
    rows = order(allrows) if whole else window
    year = (today - dt.timedelta(days=DAYS // 2)).year   # the year most of the 60 days fall in
    names = lambda r: len({e["name"] for e in r})
    places = lambda r: len({e["country"] for e in r})
    blank = sum(1 for e in rows if e["records"] is None and not e.get("no_data"))
    if kind == "banks":
        file, h1 = "banks-hacked.html", f"Banks hacked in the last {DAYS} days"
        banks_first_seen(allrows, today)
        big, biglabel = names(rows), ""  # shown on a line of its own under the heading
        # The search titles use the words people type most (Google Trends, January 1, 2027). The heading on the page stays as it is.
        title = f"Bank cyber attacks: {names(rows)} banks hacked in the last {DAYS} days"
        taken = sum(e.get("usd", 0) for e in rows)
        told = len({e["name"] for e in rows if e.get("usd")})                           # banks that disclosed the amount taken
        stolen = len({e["name"] for e in rows if e.get("usd") or e.get("usd_unknown")})  # banks that had money taken
        # The count of banks is in the heading. The money figure covers only the banks that disclosed an amount, and says so.
        stats = [(places(rows), "countries"), (short(records(rows)), "records exposed"), (stolen, "banks had money taken"),
                 (money(taken), "money taken (disclosed)")]
        foot = (f'<tfoot><tr><th scope="row">Total disclosed</th><td></td><td></td><td><b>{short(records(rows))}</b></td><td><b>{money(taken)}</b></td>'
                f'<td>{told} of the {stolen} banks that had money taken have disclosed the amount</td></tr></tfoot>')
        longer = f"Since {day(SINCE, True)}: {names(allrows)} banks in {places(allrows)} countries, {short(records(allrows))} records exposed and ${sum(e.get('usd', 0) for e in allrows) / 1e6:.0f}M taken."
        head = ["Bank", "Country", "Disclosed", "Records", "Money taken", "What happened"]
        note = ("These are the incidents we’ve found, so the real totals are higher. A bank is counted when someone got into its systems, or a supplier’s, without permission. "
                "DDoS attacks and attacks that the bank stopped aren’t counted.")
        desc = f"Which banks have been hacked? {names(rows)} banks in {places(rows)} countries had a confirmed hack or data breach in the {DAYS} days to {day(today.isoformat(), True)}. Each one links to its source."
    else:
        foot = ""
        file, h1 = "kyc-breaches.html", f"KYC data breaches in the last {DAYS} days"
        big, biglabel = short(records(rows)), "records exposed"  # the total on a line of its own, its label straight after
        title = f"KYC data breaches: {short(records(rows))} customer records exposed in the last {DAYS} days"
        new = added_today(allrows, today)   # records added to the list today
        stats = [(names(rows), "companies"), (places(rows), "countries"), (short(new), "records added today")]
        longer = f"Since {day(SINCE, True)}: {names(allrows)} companies and {short(records(allrows))} records exposed."
        head = ["Company", "Country", "Sector", "Disclosed", "Records", "What was exposed"]
        note = ("These are the breaches we’ve found, so the real totals are higher. A company is listed when it has to check its customers’ identity by law (Know Your Customer rules, or KYC), "
                "or handles those checks for others, and customers’ identity details were exposed.")
        desc = f"Which companies had a data breach? {names(rows)} that check customers' IDs, in the {DAYS} days to {day(today.isoformat(), True)}. Includes the identity theft risk from KYC data, and a source for each breach."
    # The line under the figures is only a link to the all-incidents page, once that page exists.
    # (The totals since the first day repeat the figures above, so they are not shown.)
    longer = ""
    if archive and not whole:
        longer = f'<a href="{BASE}{file.replace(".html", "-all.html")}">All {len(allrows)} {"incidents" if kind == "banks" else "breaches"} since {day(SINCE, True)}</a>'
    if whole:
        what = "banks hacked" if kind == "banks" else "KYC data breaches"
        back = f'<a href="{file}">{h1}</a>'
        file, h1 = file.replace(".html", "-all.html"), f"All {what} since {day(SINCE, True)}"
        title = (f"All banks hacked since {day(SINCE, True)}: {names(rows)} banks in {places(rows)} countries" if kind == "banks"
                 else f"All KYC data breaches since {day(SINCE, True)}: {names(rows)} companies, {short(records(rows))} records exposed")
        desc = (f"Every bank that has disclosed a cyberattack or data breach since {day(SINCE, True)}: {names(rows)} banks in {places(rows)} countries, each with its date, scale and source." if kind == "banks"
                else f"Every company that checks customers' IDs and has disclosed a data breach since {day(SINCE, True)}: {names(rows)} companies and {short(records(rows))} records, each with its source.")
        longer = f"The last {DAYS} days, with the method: {back}."
    note += f" “Not disclosed” means no figure has been given ({blank} of the {len(rows)} entries). Amounts taken in other currencies are converted to US dollars." if kind == "banks" else f" “Not disclosed” means no figure has been given ({blank} of the {len(rows)} entries)."
    top = method = ""
    if kind == "banks" and any((e["name"], e["disclosed"]) in NEW_BANKS for e in rows):   # the same key as the KYC table
        top = '<tr class="key"><td colspan="6"><span class="sw"></span><b>New incidents added today.</b> Some were disclosed earlier and found today.</td></tr>'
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
        _, no_usd = missing(rows)
        told = len({e["name"] for e in rows if e.get("usd")})
        stolen = len({e["name"] for e in rows if e.get("usd") or e.get("usd_unknown")})
        suppliers = sum(1 for e in rows if e.get("via"))
        no_records = sum(1 for e in rows if e.get("no_data"))
        unsettled = len(json.load(open("breaches-unsettled.json", encoding="utf-8"))) if os.path.exists("breaches-unsettled.json") else 0
        method = f"""<section class="method" id="methodology">
<h2>Methodology</h2>
<p><b>Confirmed by:</b> the bank, a regulator, a court or an exchange filing.</p>
<h3>How the table is built</h3>
<p>Every day, we search news reports in several languages, notices from banks and regulators, stock exchange filings, and the breach lists that US states publish. We add a bank when both of these are true:</p>
{li(["It was hacked, as defined below. This includes a hack of a supplier that held the bank’s data or ran one of its services.",
     "The bank, a regulator, a court, a government body or a stock exchange filing has disclosed it. A claim made only by the hackers isn’t enough."])}
<h3 id="hacked">What “hacked” means</h3>
<p>A bank is hacked when someone gets into its systems, or into a supplier’s systems, without permission. We count it when one of three things is true: customers’ records were exposed, money was taken, or the bank, its supplier or a regulator has said that someone gained unauthorized access.</p>
<p>Four things aren’t counted:</p>
{li([f"<b>DDoS attacks</b> (floods of traffic that block a website or an app). Nobody gets into the bank’s systems in a DDoS attack. Two examples that we left out: National Australia Bank, which said its outage was <a href=\"https://www.indailysa.com.au/news/just-in/2026/12/10/cyberattack-nab\" target=\"_blank\" rel=\"noopener\">a DDoS attack</a>, and Indian Bank, which shut its internet banking after <a href=\"https://menafn.com/1112158047/Indian-Bank-Restores-Internet-Banking-Services-After-Bot-Based-Cyberattacks\" target=\"_blank\" rel=\"noopener\">a flood of bot traffic</a>.",
     "<b>Attacks that the bank stopped.</b> If the bank says it blocked the attempt before anyone got in, we don’t count it, even when the bank shut a service as a precaution.",
     "<b>Outages</b> whose cause hasn’t been disclosed.",
     "<b>Leaks by a bank’s own staff.</b>"])}
<h3 id="bitcoin">The Bitcoin network</h3>
<p>The Bitcoin network was last hacked on August 15, 2010, when someone used <a href="https://decrypt.co/39750/184-billion-bitcoin-anonymous-creator" target="_blank" rel="noopener">a flaw in the code</a> to create additional bitcoin. Developers released a fix within five hours, and the additional coins were erased. Thefts of bitcoin since then have come through hacks of wallets and exchanges. The Bitcoin network itself has not been hacked again. It is the same when a thief empties an ATM: the machine was broken into, and the dollar still works.</p>
<h3 id="unsettled">When a bank doesn’t say whether anyone got in</h3>
<p>Some banks confirm an attack and shut a service, and don’t say whether the attackers gained access. Those banks aren’t in the table. We add a bank only once a hack is confirmed. We take three steps with each unsettled case:</p>
<ol><li>We read the bank’s own statement, and any notice from its regulator, its supplier or a stock exchange.</li>
<li>If those say that someone gained access, we add the bank. If they say it was a DDoS attack, or that the bank blocked the attempt, we drop the case.</li>
<li>If they don’t say, we keep the bank off the table and check the case again at least every three days. We add the bank if the bank, a regulator or an investigator later reports that someone gained access.</li></ol>
<p>We are checking {unsettled} unsettled cases today.</p>
<p>We may have missed some incidents, because some are reported only in local news or official filings that our daily searches don’t reach. So the real totals are likely higher. Each incident leaves the table after {DAYS} days.</p>
{sources}
<h3>What the figures mean</h3>
{li([f"<b>Banks:</b> each bank is counted once, however many incidents it had in the {DAYS} days, so the {len(rows)} entries cover {names(rows)} banks. {suppliers} of the {len(rows)} entries came through a supplier, and those are marked “via”.",
     f"<b>Records:</b> the figure given by the bank, a regulator or a named investigator. “Up to” marks an upper limit. “Not disclosed” means customer records were exposed and no figure has been given ({blank} of the {len(rows)} entries). “None reported” means no exposed records were reported ({no_records} entries). When several banks share one figure from the same supplier breach, we count it once in the total.",
     f"<b>Money taken:</b> the latest amount given by the bank, a regulator, a court or a prosecutor for money stolen from the bank or its customers. Where the source calls the amount provisional, the entry says so. Amounts in other currencies are converted to US dollars at the exchange rate on that date. “Not disclosed” means money was taken, or losses are still being counted, and no amount has been given ({no_usd} entries). “Being verified” means the bank was attacked in an incident where money was taken from other banks, and it has not been confirmed whether this bank lost money ({sum(1 for e in rows if e.get("usd_checking"))} entries). “None reported” means no theft of money was reported. {stolen} banks had money taken, and {told} of them have disclosed the amount. The total covers those {told} only, so the real total is higher.",
     "<b>Follow-up:</b> we check every “Not disclosed” entry again at least every three days, and add the figure as soon as it is disclosed.",
     "<b>Disclosed:</b> the date the incident was made public. When only the month is known, we show the month and count it from the 1st."])}
</section>"""
        note = ""  # the methodology says it
    if kind == "kyc":
        crimes = short(round(records(rows) * kyc_method.SHARE))
        attempts = short(round(records(rows) * kyc_method.ATTEMPT_SHARE))
        top, method = kyc_method.top(attempts, crimes, short(round(new * kyc_method.ATTEMPT_SHARE)), short(round(new * kyc_method.SHARE))), kyc_method.method(short(records(rows)), attempts, crimes, blank, len(rows), day(open("kyc-evidence-checked.txt").read().strip(), True), sources, round(records(rows) * kyc_method.SHARE), DAYS)
        note = ""  # the methodology says it
    if whole:
        top = method = note = ""   # the estimates and the methodology live on the 60-day page
    nxt = read_next(kind)
    # The address to share and the one search engines are given: the table's name, without ".html".
    url = TOP.get(file, BASE + file)
    # The image shown when the page is shared. It is redrawn with today's figures, and its address carries the date,
    # because social sites keep a copy of an image for as long as its address stays the same.
    img = "og/" + file.replace(".html", ".jpg")
    extra = stats
    try:
        import preview
        if not whole:
            preview.draw(img, h1, big, biglabel, extra, bg=PREVIEW_BG[kind])
    except ImportError:
        pass
    image = f"https://beest.batcoinz.com/{img}?d={today.isoformat()}-c"   # "-c": the colours changed on Dec 27, 2026, so sites fetch the new image
    ld = {"@context": "https://schema.org", "@type": "Dataset", "name": h1, "description": desc, "url": url, "publisher": {"@type": "Organization", "name": "Batcoinz", "url": "https://batcoinz.com/"},
          "creator": {"@type": "Person", "name": "Daniel Batten", "url": "https://batcoinz.com/"},
          "measurementTechnique": ("A bank is listed only when the bank itself, a regulator, a court, a government body or a stock exchange filing has confirmed that someone got into its systems or a supplier's without permission. DDoS attacks, blocked attempts and unconfirmed cases are left out. Each entry links to its source."
                                   if kind == "banks" else
                                   "A company is listed only when the company itself, a regulator, a court, a government body or a stock exchange filing has disclosed a breach that exposed customers' identity records. Each entry links to its source."),
          "keywords": ["bank hacks", "bank cyberattacks", "bank data breaches", "banks hacked 2026", "banks hacked 2027"] if kind == "banks" else ["KYC data breaches", "customer data breaches", "identity data", "Know Your Customer"],
          "conditionsOfAccess": datafiles.TERMS, "creditText": datafiles.credit(h1, url),
          "isAccessibleForFree": True, "temporalCoverage": f"{cutoff}/{today.isoformat()}", "dateModified": today.isoformat()}
    csvname = "banks-hacked" if kind == "banks" else "kyc-data-breaches"
    if not whole:
        cols = {"bank" if kind == "banks" else "company": lambda e: e["name"], "country": lambda e: e["country"]}
        if kind != "banks":
            cols["sector"] = lambda e: e["sector"]
        cols.update({"disclosed": lambda e: e["disclosed"], "records_exposed": lambda e: e["records"],
                     "records_note": lambda e: "no exposed records reported" if e.get("no_data") else "not disclosed" if e["records"] is None else "; ".join((["upper limit"] if e.get("max") else []) + (["one figure shared by several entries, count once"] if e.get("group") else []))})
        if kind == "banks":
            cols.update({"money_taken_usd": lambda e: e.get("usd"), "money_note": lambda e: "taken, amount not disclosed" if e.get("usd_unknown") else "being verified" if e.get("usd_checking") else ""})
        cols.update({"supplier": lambda e: e.get("via"), "what_happened" if kind == "banks" else "what_was_exposed": lambda e: e.get("kyc_what", e["what"]) if kind != "banks" else e["what"], "source": lambda e: e["source"]})
        ld["distribution"] = [datafiles.write(csvname, rows, cols)]
    qa = faqld = ""
    if not whole:
        unit = "banks" if kind == "banks" else "companies"
        ask = "How many bank hacks were disclosed" if kind == "banks" else "How many KYC data breaches were disclosed"
        def within(n):
            # "today" counts what was ADDED today (Daniel, January 2, 2027): the search runs at 2:33 am, so almost nothing is ever disclosed on the same day.
            c = (today - dt.timedelta(days=n - 1)).isoformat()
            new = NEW_BANKS if kind == "banks" else NEW_TODAY
            r = [e for e in rows if (e["name"], e["disclosed"]) in new] if n == 1 else [e for e in flagged if start(e) >= c]
            if not r:
                return "None so far." if n == 1 else f"No {unit}."
            one = unit[:-1] if unit == "banks" else "company"
            return f"{names(r)} {one if names(r) == 1 else unit} in {places(r)} {'country' if places(r) == 1 else 'countries'}."
        pairs = [(ask.replace("disclosed", "added") + " today?", within(1))] + [(f"{ask} in the last {n} days?", within(n)) for n in (7, 30, DAYS)]   # today, 7 days, 30 days, in that order
        qa = "".join(f'  <p class="qa{" first" if i == 0 else ""}"><b>{q}</b> {a}</p>\n' for i, (q, a) in enumerate(pairs[:3]))
        faq = {"@context": "https://schema.org", "@type": "FAQPage",
               "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in pairs]}
        faqld = '<script type="application/ld+json">' + json.dumps(faq, ensure_ascii=False).replace("</", "<\\/") + '</script>\n'
    s = open("breaches-template.html", encoding="utf-8").read()
    source = ('  <div class="source"><a href="' + ("" if not whole else TOP[{"banks": "banks-hacked.html", "kyc": "kyc-breaches.html"}[kind]]) + '#methodology">Methodology</a> <span class="sep">|</span> <b>updated:</b> ' + day(checked, True)
              + ' <span class="sep">|</span> <a href="https://batcoinz.com/">batcoinz.com</a></div>\n')
    figures = '  <div class="stats">' + "".join(f"<div><b>{a}</b><span>{b}</span></div>" for a, b in stats) + '</div>\n'
    # The headline figure on its own line (the label, if any, hangs to its right so the figure stays centred), then the other figures, then the source line.
    label = f'<span class="biglabel">{biglabel}</span>' if biglabel else ""
    art = article(kind)
    related = f'  <p class="related">Related article: <a href="{art[0]}">{art[1]}</a></p>\n'
    # On wide windows the related article sits at the far right of the line just above the column headings, beside the "added today" key.
    # On narrower ones the table scrolls sideways, so the centered line under the figures is shown in its place.
    if not whole:
        far = f'<span class="far">Related article: <a href="{art[0]}">{art[1]}</a></span>'
        if 'class="key"' in top:
            i = top.index('class="key"')
            top = top[:i] + top[i:].replace('<td colspan="6">', '<td colspan="6"><div class="keyrow"><span>', 1).replace('</td>', f'</span>{far}</div></td>', 1)
        else:
            top += f'<tr class="key only"><td colspan="6"><div class="keyrow"><span></span>{far}</div></td></tr>'
    # The Bitcoin network was last hacked on August 15, 2010 (value overflow, block 74638).
    hacked = (2010, 8, 15)
    years = today.year - hacked[0] - ((today.month, today.day) < hacked[1:])
    btc = (f'  <p class="btcline">Bitcoin network: last hacked <a href="#bitcoin"><b>{years} years</b></a> ago</p>\n' if kind == "banks" and not whole else "")
    # Banks that shut a service over an attack or suspected attack while no one has confirmed a break-in (Daniel approved the line on January 1, 2027)
    notcounted = ""
    if kind == "banks" and not whole:
        first = (today - dt.timedelta(days=DAYS - 1)).isoformat()
        load = lambda f: json.load(open(f, encoding="utf-8"))
        waiting = {n for e in load("breaches-unsettled.json") for n in [e["name"], *e.get("covers", [])]} - {e["name"] for e in rows}
        n = len(waiting & {e["name"] for e in load("banks-offline.json") if e["cause"] == "attack" and e["since"] >= first})
        if n:
            notcounted = (f'  <p class="notcounted">Not counted: <a href="https://batcoinz.com/banks-offline">{n} more bank{"" if n == 1 else "s"}</a> that shut services over an attack or suspected attack, '
                          "where no one has confirmed a break-in.</p>\n")
    header = f'  <div class="big {kind}"><span class="bigwrap">{big}{label}</span></div>\n' + notcounted + figures + btc + source + related
    rep = {"TITLE": esc(title), "DESC": esc(desc), "URL": url, "H1": h1,
           # One line under the KYC heading, so a first-time visitor knows what is counted (Daniel, January 2, 2027).
           "SCOPE": "" if kind == "banks" else '<p class="scope">We only count leaks of <a href="#id-data">ID data</a> customers must hand over by law, not general name and address data.</p>',
           "LD": json.dumps(ld, ensure_ascii=False).replace("</", "<\\/"),
                      "HEADER": header, "LONGER": longer, "MISSED": "hack" if kind == "banks" else "breach", "QA": qa, "FAQLD": faqld, "CITEURL": url.replace("https://", ""), "CSV": datafiles.BASE + csvname + ".csv", "SHORT": SHORT, "IMAGE": image, "ALT": esc(title), "NEXT": nxt,
           "SHOWALL": (f'<p class="showall"><button type="button">Show all {"incidents" if kind == "banks" else "breaches"}</button></p>' if len(rows) > SHORT else ""),
           "HEAD": "".join(f'<th scope="col" class="sort" tabindex="0"{SORTS.get(h, "")}>{h}</th>' if n < len(head) - 1 else f'<th scope="col">{h}</th>' for n, h in enumerate(head)), "ROWS": rows_html(rows, kind), "FOOT": foot, "TOP": top, "METHOD": method, "NOTE": f'<p class="note">{note}</p>' if note else "", "KIND": kind}
    for k, v in rep.items():
        s = s.replace("{{" + k + "}}", str(v))
    assert "{{" not in s.replace("{{BUILD}}", "")
    # A short fingerprint of the finished page. nav.js compares it with builds.json, and if a visitor has been
    # given an out-of-date copy of the page (batcoinz.com/beest/ sits behind a cache), it loads the current one.
    # nav.js is requested with its own fingerprint, because batcoinz.com/beest/ keeps a plain nav.js for 7 days.
    navv = hashlib.sha1(open("nav.js", "rb").read()).hexdigest()[:10]
    # Given in full, because on batcoinz.com the tables sit at the top level and the script is in /beest/.
    s = s.replace('<script src="nav.js"></script>', f'<script src="{BASE}nav.js?v={navv}"></script>')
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
        page(k, data, now, last, whole=True)   # written only once it differs enough from the 60-day table
