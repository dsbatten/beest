"""The lines at the top of the KYC table and the methodology under it. Used by build_breaches.py.

Share of stolen records that lead to identity theft, from figures for 2021:
  23.9M identity theft victims among 263M people aged 16 or over; 24.0% of victims and 11.1% of everyone else had been
  told of a breach (Bureau of Justice Statistics); 351,833,545 breach notices (Identity Theft Resource Center).
"""
VICTIMS, PEOPLE, TOLD_V, TOLD_N, NOTICES = 23.9e6, 263e6, 0.240, 0.111, 351_833_545
told = TOLD_V * VICTIMS + TOLD_N * (PEOPLE - VICTIMS)
RATE_TOLD = TOLD_V * VICTIMS / told
RATE_REST = (1 - TOLD_V) * VICTIMS / (PEOPLE - told)
EXTRA = (RATE_TOLD - RATE_REST) * told
SHARE = EXTRA / NOTICES
# Attempts: 53.7% of people told of a breach saw more scam attempts. Breaches they had been told of that year, by share of
# people: 1, 2, 3 to 5 (4), 6 to 10 (8), more than 10 (12); people unsure of the figure are left out (Identity Theft Resource Center).
TOLD_OF = {1: 14.9, 2: 24.0, 4: 39.6, 8: 11.3, 12: 4.3}
BREACHES_EACH = sum(k * v for k, v in TOLD_OF.items()) / sum(TOLD_OF.values())
ATTEMPT_SHARE = 0.537 / BREACHES_EACH


# The same survey gives victims by type of identity theft (Victims of Identity Theft, 2021, table 1) and, for each type, the share
# who had been told of a breach (Data Breach Notifications and Identity Theft, 2021, appendix table 1). The extra victims of each
# type among people told of a breach are worked out exactly as EXTRA is above; TYPES holds each type's share of that extra.
_BY_TYPE = [("Existing credit card misused", 7_289_970, 0.254),
            ("More than one type", 3_354_470, 0.316),
            ("Existing email or social media account misused", 3_856_390, 0.231),
            ("Other misuse (tax returns, benefits, jobs, medical care, giving the victim’s name to police)", 1_639_600, 0.267),
            ("Existing bank account misused", 5_662_590, 0.164),
            ("Other existing account misused", 1_366_250, 0.270),
            ("New account opened in the victim’s name", 759_330, 0.276)]
_extra = [(n, (p * v / told - (1 - p) * v / (PEOPLE - told)) * told) for n, v, p in _BY_TYPE]
TYPES = sorted(((n, e / sum(x for _, x in _extra)) for n, e in _extra), key=lambda t: -t[1])
# New accounts of any kind: the "new account only" row, plus the people in "more than one type" who also had a new account
# opened. The survey counts 1,605,650 people with a new account opened, of whom 759,330 had nothing else done to them.
NEW_ANY, NEW_ONLY, MULTI = 1_605_650, 759_330, 3_354_470
_share = dict(TYPES)
NEW_ONLY_SHARE = _share["New account opened in the victim’s name"]
NEW_IN_MULTI = (NEW_ANY - NEW_ONLY) / MULTI
NEW_SHARE = NEW_ONLY_SHARE + NEW_IN_MULTI * _share["More than one type"]
# Bank accounts among new accounts, from reports to the US Federal Trade Commission in 2024 (Consumer Sentinel Network Data Book).
FTC_BANK, FTC_CARD, FTC_LOAN = 62_982, 406_110, 176_400
BANK_SHARE = FTC_BANK / (FTC_BANK + FTC_CARD + FTC_LOAN)


def by_type(crimes_n, days):
    """Rows of the table that splits the expected victims by type of identity theft."""
    num = 'style="text-align:right;white-space:nowrap"'
    crimes_n = round(crimes_n, -3)   # the same rounded figure the page shows, so the rows add up to it
    rows = "".join(f'<tr><th scope="row">{n}</th><td {num}>{s * 100:.1f}%</td><td {num}>{round(s * crimes_n, -2):,.0f}</td>'
                   f'<td {num}>{round(s * crimes_n / days, -1):,.0f}</td></tr>' for n, s in TYPES)
    return (f'<div class="eg"><table><thead><tr><th>Type of identity theft</th><th {num}>Share</th><th {num}>Per {days} days</th>'
            f'<th {num}>Per day</th></tr></thead><tbody>{rows}</tbody><tfoot><tr><th scope="row">Total</th><td {num}><b>100%</b></td>'
            f'<td {num}><b>{round(crimes_n, -2):,.0f}</b></td><td {num}><b>{round(crimes_n / days, -1):,.0f}</b></td></tr></tfoot></table></div>')


def laundering(crimes, crimes_n, days):
    """The last part of the methodology: new bank accounts opened in victims' names, which criminals can use to launder money."""
    base = round(crimes_n, -3)
    only, multi = round(NEW_ONLY_SHARE * base, -2), round(NEW_IN_MULTI * _share["More than one type"] * base, -2)
    new = only + multi
    bank = round(BANK_SHARE * new, -2)
    li = lambda items: "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
    return f"""<h3 id="laundering">New bank accounts opened in victims’ names: {round(bank / days, -1):,.0f} a day</h3>
<p>A bank account opened in a victim’s name gives criminals a place to receive stolen money and move it on. The US Treasury’s financial crimes unit reports that accounts opened with false identities are used to {a('https://www.fincen.gov/sites/default/files/shared/FinCEN-Alert-DeepFakes-Alert508FINAL.pdf', 'receive and launder')} the proceeds of fraud. We estimate how many such accounts the breaches of the last {days} days make possible:</p>
{li([f"<b>New accounts of any kind: {new:,.0f}.</b> The last row of the table counts {only:,.0f} people who had a new account opened and nothing else. A further {multi:,.0f} are in the “More than one type” row: in the survey, {NEW_IN_MULTI * 100:.0f}% of the people in that row had a new account opened ({NEW_ANY - NEW_ONLY:,} of {MULTI:,}).",
     f"<b>Bank accounts among them: {bank:,.0f}.</b> In {a('https://www.ftc.gov/system/files/ftc_gov/pdf/csn-annual-data-book-2024.pdf', 'reports to the US Federal Trade Commission')} in 2024, there were {FTC_BANK:,} new bank accounts, {FTC_CARD:,} new credit card accounts and {FTC_LOAN:,} loans or leases. Bank accounts were {BANK_SHARE * 100:.1f}% of those, and {BANK_SHARE * 100:.1f}% of {new:,.0f} is {bank:,.0f}.",
     f"<b>For each day: {round(bank / days, -1):,.0f}.</b> {bank:,.0f} divided by {days} days."])}
<p>The survey counts accounts that were opened, so attempts that a bank’s checks stopped aren’t included. No study counts how many of these accounts are used to launder money, so this is the number of accounts that could be. Existing bank accounts that criminals take over are left out. The Federal Trade Commission’s figures are reports from the public, and one report can name more than one type of identity theft.</p>"""


def a(url, text):
    return f'<a href="{url}" target="_blank" rel="noopener">{text}</a>'


ATTEMPTED = "Expected new victims of attempted scams using their stolen KYC data"
SUCCESSFUL = "Expected new victims of an identity theft crime using their stolen KYC data"


def top(attempts, crimes, new_attempts="", new_crimes=""):
    """new_attempts and new_crimes are the expected victims from the records added to the list today."""
    today = lambda n: f'<a href="#added-today" title="From the breaches we added to the table today. Some were disclosed on earlier days and found today.">+{n} today</a>' if n not in ("", "0") else ("+0 today" if n == "0" else "")
    row = lambda label, fig, new, odds, to: (f'<tr class="top"><th colspan="6"><div><span>{label}</span><b>{fig}</b><i>{today(new)}</i><em>{odds}</em>'
                                             f'<a href="#{to}">How we get this</a></div></th></tr>')
    return (row(ATTEMPTED, attempts, new_attempts, f"Your chance: 1 in {1 / ATTEMPT_SHARE:.0f}", "attempted-crime")
            + row(SUCCESSFUL, crimes, new_crimes, f"Your chance: 1 in {1 / SHARE:.0f}", "successful-crime")
            + row("Crimes shown to have been stopped by KYC in the last 60 days", "0", "", "", "crimes-stopped")
            + '<tr class="gap" aria-hidden="true"><td colspan="6"></td></tr>'
            + ('<tr class="key"><td colspan="6"><span class="sw"></span><b>New disclosures added today.</b> Some were disclosed earlier and found today.</td></tr>'
               if new_crimes not in ("", "0") else ""))


def method(records, attempts, crimes, blank, entries, evidence_checked, sources, crimes_n, days):
    li = lambda items: "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
    return f"""<section class="method" id="methodology">
<h2>Methodology</h2>
<p><b>Confirmed by:</b> the company, a regulator, a court or an exchange filing.</p>
<h3 id="id-data">What counts as ID data</h3>
<p>ID data is what customers hand over to prove who they are, under Know Your Customer (KYC) rules. We count a breach when customers’ names were exposed together with at least one of these:</p>
{li(["an ID number, such as a passport, driver’s license, national ID, tax or Social Security number", "a birth date", "a copy or photo of an ID document, such as a passport or driver’s license"])}
<p>We don’t count a breach that exposed only names with addresses, emails, phone numbers, account numbers or passwords.</p>
<h3>How the table is built</h3>
<p>Every day, we search news reports in several languages, notices from companies and regulators, stock exchange filings, and the breach lists that US states publish. We add a company when all three of these are true:</p>
{li(["It has to check its customers’ identity by law (Know Your Customer rules, or KYC), or it handles those checks or files for companies that do.",
     "The breach exposed its customers’ ID data, as described above.",
     "The company, a regulator or another official body has confirmed the breach. If only the hackers say it happened, it isn’t listed."])}
<p>We apply those tests to every breach, so most of them are left out, including much bigger ones. DoorDash is an example: hackers took a file with {a('https://www.theregister.com/security/2026/12/07/doordash-data-haul-tops-273m-email-addresses/5314992', '273.9 million email addresses')}. It isn’t in the table or in our crime estimates, because KYC rules don’t apply to customers ordering food, and DoorDash said that most of what was exposed was contact details. When a company on the list says that some of its customers only had their contact or account details exposed, we leave those customers out too. Two examples:</p>
<div class="eg"><table><thead><tr><th>Company</th><th>People in the breach</th><th>Counted here</th><th>Left out</th></tr></thead><tbody>
<tr><th scope="row">UOB Kay Hian</th><td>95,000</td><td><b>12,400</b></td><td>82,600 whose account details were exposed, not their ID</td></tr>
<tr><th scope="row">Lunar Bank</th><td>2,467</td><td><b>1,126</b></td><td>1,341 with only contact details exposed</td></tr></tbody></table></div>
<p>The records figure is the one given by the company, a regulator or a named investigator. “Not disclosed” means no figure has been given ({blank} of the {entries} entries), and we count those as zero. We may have missed some breaches, because some are reported only in local news or official filings that our daily searches don’t reach. So the real total is likely higher. General insurers and US insurers aren’t included. Each breach leaves the table after 60 days.</p>
{sources}
<h3 id="attempted-crime">{ATTEMPTED}: {attempts}</h3>
<p>We multiply the records exposed in the last 60 days by the share of people who are targeted after a breach: {records} × {ATTEMPT_SHARE * 100:.1f}% = {attempts}.</p>
<p>In a 2025 survey by the {a('https://www.idtheftcenter.org/post/2025-annual-data-breach-report-record-number-compromises/', 'Identity Theft Resource Center')}, 53.7% of people said they got more scam attempts after being told of a breach. On average, they had been told of {BREACHES_EACH:.1f} breaches that year. We assume that only one of those breaches led to the extra attempts, so we divide 53.7% by {BREACHES_EACH:.1f}, which gives {ATTEMPT_SHARE * 100:.1f}%. We count each person once, however many times criminals try. This survey was small, so treat the attempted figure as a rougher estimate than the identity theft one.</p>
<p>An attempt that fails can still be distressing for the person targeted.</p>
<p>The “today” figure is the same calculation for the records we added to the list today. Those breaches are shown in green in the table. Some of them were disclosed on earlier days and found today, so they appear further down.</p>
<h3 id="successful-crime">{SUCCESSFUL}: {crimes}</h3>
<p>We multiply the records exposed in the last 60 days by the share of stolen records that lead to identity theft: {records} × {SHARE * 100:.3f}% = {crimes}. We found no study that measures this share directly, so we estimated it from US figures for 2021:</p>
{li([f"Of the people who had been told their data was in a breach, {RATE_TOLD * 100:.1f}% were victims of identity theft that year. For everyone else, it was {RATE_REST * 100:.1f}%. We worked out both from a {a('https://bjs.ojp.gov/data-breach-notifications-and-identity-theft-2021', 'US government survey')}.",
     f"That difference comes to {EXTRA / 1e6:.1f} million extra victims.",
     f"US organizations sent {a('https://www.wspa.com/wp-content/uploads/sites/53/2026/09/2025-ITRC-Annual-Data-Breach-Report.pdf', '351.8 million breach notices')} that year. {EXTRA / 1e6:.1f} million divided by 351.8 million is {SHARE * 100:.3f}%."])}
<p>This figure counts identity theft only: a criminal using someone’s details to open an account, take out a loan or use their card. It leaves out people who are tricked into paying a scammer who has their details.</p>
<p>The same method with {a('https://www.aic.gov.au/sites/default/files/2022-11/sb40_data_breaches_and_cybercrime_victimisation.pdf', 'Australian government figures')} gives 1.7%. Crimes that police can trace to one breach are rarer: they linked {a('https://www.itnews.com.au/news/australian-police-link-over-11000-cybercrime-incidents-to-medibank-breach-606023', '11,000 cybercrimes')} to the 9.7 million customer records stolen from the Australian insurer Medibank, or 0.11%.</p>
<p>The estimate assumes that the breaches caused the extra identity theft. The surveys show that the two are linked, but not which came first. They cover all kinds of breaches, and companies would hold some of the stolen data even without KYC. The US survey covered 12 months, so this is an estimate for about a year, and not for the 60 days.</p>
<p>In both estimates, we count each stolen record as one person. Someone whose data was stolen in two of these breaches is counted twice, because each breach puts them at risk.</p>
<h3 id="crimes-stopped">Crimes shown to have been stopped by KYC: 0</h3>
<p>We looked for evidence that KYC prevents crime. Five independent reports found none:</p>
{li([f"<b>Netherlands Court of Audit, 2026.</b> Dutch banks spent €1.6B on KYC and other anti-money-laundering checks in a single year. The national auditors found the approach “inadequately effective”, and said {a('https://english.rekenkamer.nl/documents/2026/03/11/serious-consequences-unknown-benefits---an-audit-on-the-anti-money-laundering-approach-in-the-dutch-banking-sector', 'the results are unknown')}.",
     f"<b>Mirko Nazzari and Peter Reuter, 2025.</b> They reviewed the anti-money-laundering system worldwide and found {a('https://www.journals.uchicago.edu/doi/10.1086/735665', 'no evidence')} that laundering money is getting more difficult or expensive.",
     f"<b>Joras Ferwerda, 2008.</b> Do countries with stricter bank checks, including KYC, have less crime? His study of 17 countries found {a('https://www.uu.nl/sites/default/files/rebo_use_dp_2008_08-35.pdf', 'no clear link')}. What did go with less crime was countries working together.",
     f"<b>Michael Findley, Daniel Nielson and Jason Sharman, 2021.</b> KYC is supposed to help banks spot risky customers. The researchers tested this by asking 5,000 banks to open accounts for shell companies. They found that banks were {a('https://www.icij.org/inside-icij/2021/12/researchers-took-shell-companies-on-a-global-shopping-trip-with-financial-institutions-heres-what-they-found/', 'almost as willing')} to accept the risky ones as the safe ones.",
     f"<b>Senay Agca, Pablo Slutzky and Stefan Zeume, 2026.</b> From 2012, US authorities got tougher on banks that broke money laundering rules, which include identity checks. The researchers looked at FBI crime figures for 2010 to 2016 and found {a('https://jfqa.org/wp-content/uploads/2026/08/26751_Weight_of_Compliance.pdf', 'no noticeable change')} in crime rates."])}
<p>Every month, we search for new evidence linking KYC to crime prevention. To date, we’ve found none (last search: {evidence_checked}). The closest is a 2015 study of close to 100 countries, whose authors linked tougher money laundering rules to {a('https://onlinelibrary.wiley.com/doi/abs/10.1111/ecpo.12051', 'less money laundering')}. None of the authors of the five reports above found that checks by banks reduced money laundering or any other crime. The 2015 authors gave no separate result for identity checks either. They also compared estimates of hidden money and answers to opinion surveys, not crimes that anyone had counted.</p>
<p>Banks do report stopping identity fraud when accounts are opened. In the UK, members of the fraud-prevention body Cifas {a('https://www.cifas.org.uk/newsroom/fraudscape2026', 'recorded over 63,000 cases')} of identity fraud against bank accounts in 2025. Those are the banks’ own counts. No independent study has checked them, or measured how many were stopped by the ID check and how many by the banks’ other fraud tools.</p>
<p>The current count of 0 means that no independent study has shown that KYC prevented a crime. Police do use KYC records to investigate crimes that have already happened.</p>
<h3>What criminals can do with stolen KYC data</h3>
{li(["<b>Take money:</b> get into bank, card, pension or crypto accounts, buy things with stolen card details, or take over your phone number to receive the security codes.",
     "<b>Borrow or claim in your name:</b> take out loans, open credit cards and phone contracts, or claim tax refunds, benefits or insurance.",
     "<b>Pretend to be you:</b> open bank accounts using online services to launder money, set up companies, rent or sell property, get a job or medical care, or give that name to the police.",
     "<b>Scam people and their families:</b> call as the bank, the police or a relative, using real details to win your trust.",
     "<b>Threaten people:</b> demand money to keep their information private, stalk them, or rob them at home.",
     "<b>Pass it on:</b> sell the details to other criminals, or use them to make fake IDs."])}
<h3 id="by-type">The {crimes} expected victims, by type of identity theft</h3>
<p>The breaches of the last {days} days are expected to create {crimes} new victims of identity theft, or {round(round(crimes_n, -3) / days, -1):,.0f} for each day. The same US government survey records {a('https://bjs.ojp.gov/library/publications/victims-identity-theft-2021', 'the type of identity theft')} each victim suffered. For each type, we counted the extra victims among people who had been told of a breach, as we did for the total.</p>
{by_type(crimes_n, days)}
<p>The survey covers all kinds of breaches. We found no study that gives this split for KYC breaches alone.</p>
{laundering(crimes, crimes_n, days)}
</section>"""
