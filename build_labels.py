"""Write each chart page's latest figure into its HTML as plain text.

The charts are drawn in the browser, so search engines cannot read the figures inside them.
This script, run by the weekly refresh after the data files are rebuilt, writes the update date and
the day's headline figure into the line under each chart's title, so the text a search engine reads
changes every week along with the data. The same figures are drawn on the charts by label.js.
"""
import json
import re

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def same_day_years_ago(rows, years):
    last = rows[-1]["date"]
    target = f"{int(last[:4]) - years}{last[4:]}"
    best = None
    for r in rows:
        if r["date"] <= target:
            best = r
        else:
            break
    return best


def net_intensity(r):
    return r["net_mt"] * 1000 / r["electricity_twh_yr"]


def latest_texts(data):
    rows = data["rows"]
    now = rows[-1]
    then = same_day_years_ago(rows, 7)
    texts = {"emissions.html": f"net emissions {now['net_mt']:.1f} MtCO2e a year"}
    if then:
        pct = (now["net_mt"] / then["net_mt"] - 1) * 100
        texts["emissions.html"] += f", {'up' if pct >= 0 else 'down'} {abs(pct):.1f}% vs {fmt_date(then['date'])}"
    if then:
        pct = round((1 - net_intensity(now) / net_intensity(then)) * 100)
        word = "down" if pct >= 0 else "up"
        texts["intensity.html"] = (f"net carbon intensity {net_intensity(now):.0f} gCO2e/kWh, "
                                   f"{word} {abs(pct)}% vs {fmt_date(then['date'])}")
    first = rows[0]  # the growth chart indexes everything to its first day, 1 Sep 2019

    def ch(a, b):
        r = a / b
        return f"up {r:.1f}x" if r >= 1 else f"down {round((1 - r) * 100)}%"

    if now.get("price_usd") and first.get("price_usd"):
        texts["since-2019.html"] = (f"since {fmt_date(first['date'])}, hashrate {ch(now['hashrate_ehs_7d'], first['hashrate_ehs_7d'])}, "
                                    f"BTC price {ch(now['price_usd'], first['price_usd'])}, net emissions {ch(now['net_mt'], first['net_mt'])}")
    texts["index.html"] = f"sustainable energy share {100 * now['clean_share']:.1f}%"
    share = 100 * now["mitigation_gas_mt_30d"] / now["gross_mt_30d"]
    texts["mitigated.html"] = (f"{share:.1f}% of total emissions mitigated "
                               f"({now['mitigation_gas_mt_30d']:.2f} MtCO2e a year)")
    return texts


def descriptions(data):
    """The search description for each page, carrying the day's figure.

    Search results and AI tools quote the description, so it states today's figure with its date,
    and names BEEST 2 and its author, rather than describing the chart in general terms.
    """
    rows = data["rows"]
    now, first = rows[-1], rows[0]
    day = fmt_date(data["generated"])
    then = same_day_years_ago(rows, 7)
    d = {"emissions.html": f"Bitcoin's net emissions on {day}: {now['net_mt']:.1f} MtCO2e a year. "
                       "Tracker of Bitcoin network emissions and energy consumption (BEEST 2), updated weekly, by Daniel Batten."}
    share = 100 * now["mitigation_gas_mt_30d"] / now["gross_mt_30d"]
    d["mitigated.html"] = (f"On {day}, Bitcoin mining on flare gas canceled out {share:.1f}% of the network's emissions "
                           f"({now['mitigation_gas_mt_30d']:.2f} MtCO2e a year). Chart from BEEST 2, updated weekly, by Daniel Batten.")
    if then:
        pct = round((1 - net_intensity(now) / net_intensity(then)) * 100)
        d["intensity.html"] = (f"Bitcoin's net carbon intensity on {day}: {net_intensity(now):.0f} gCO2e/kWh, "
                               f"{'down' if pct >= 0 else 'up'} {abs(pct)}% in seven years. Chart from BEEST 2, updated weekly, by Daniel Batten.")
    d["index.html"] = (f"On {day}, {100 * now['clean_share']:.1f}% of Bitcoin mining power came from sustainable sources "
                       f"(renewables plus nuclear), against {100 * now['grid_clean_share']:.1f}% for the banking sector. "
                       "Updated weekly in BEEST 2, by Daniel Batten.")
    if now.get("price_usd") and first.get("price_usd"):
        d["since-2019.html"] = (f"Since 1 Sep 2019, Bitcoin's hashrate has grown {now['hashrate_ehs_7d'] / first['hashrate_ehs_7d']:.1f}x "
                                f"and its price {now['price_usd'] / first['price_usd']:.1f}x, while net emissions have stayed "
                                "statistically static. Chart from BEEST 2, updated weekly.")
    return d


def titles(data):
    """The search title for pages whose title carries the day's figure.

    People search for the share by year ("bitcoin mining renewable energy share 2025") and for
    Bitcoin against banking, so the sustainable-energy page's title states the year, Bitcoin's figure
    and the banking sector's. The description says what the figure counts (renewables plus nuclear).
    """
    now = data["rows"][-1]
    year = data["generated"][:4]
    return {"index.html": (f"Bitcoin mining sustainable energy share {year}: "
                           f"{100 * now['clean_share']:.1f}% vs {100 * now['grid_clean_share']:.1f}% for banking")}


def main():
    data = json.load(open("history.json"))
    updated = fmt_date(data["generated"])
    texts = latest_texts(data)
    descs = descriptions(data)
    heads = titles(data)
    for page in ["index.html", "emissions.html", "intensity.html", "mitigated.html", "since-2019.html"]:
        html = open(page).read()
        # The update date, so the static page no longer shows a dash before the chart's code runs.
        html = re.sub(r'<span id="updated">[^<]*</span>', f'<span id="updated">{updated}</span>', html, count=1)
        if page in texts:
            latest = f'<span id="latest">{texts[page]}</span>'
            # The latest figure gets a line of its own under the source line.
            html = re.sub(r'(?: <span class="sep">\|</span> |<br>)<b>latest:</b> <span id="latest">[^<]*</span>', '', html, count=1)
            html = html.replace(f'<span id="updated">{updated}</span>',
                                f'<span id="updated">{updated}</span><br><b>latest:</b> {latest}', 1)
        if page in descs:
            desc = descs[page].replace('"', "&quot;")
            for attr in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
                html = re.sub(r'<meta ' + attr + r' content="[^"]*">', f'<meta {attr} content="{desc}">', html, count=1)
        if page in heads:
            head = heads[page].replace('"', "&quot;")
            html = re.sub(r'<title>[^<]*</title>', f'<title>{head}</title>', html, count=1)
            for attr in ('property="og:title"', 'name="twitter:title"'):
                html = re.sub(r'<meta ' + attr + r' content="[^"]*">', f'<meta {attr} content="{head}">', html, count=1)
        # The dataset label's last-modified date follows the data.
        html = re.sub(r'"dateModified": "[^"]*"', f'"dateModified": "{data["generated"]}"', html, count=1)
        open(page, "w").write(html)
        print(page, "->", texts.get(page, "(date only)"))


if __name__ == "__main__":
    main()
