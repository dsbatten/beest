"""The two lines at the top of the KYC table and the methodology under it. Used by build_breaches.py.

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


def a(url, text):
    return f'<a href="{url}" target="_blank" rel="noopener">{text}</a>'


ATTEMPTED = "Estimated people who will be victims of an attempted crime because their KYC data was stolen"
SUCCESSFUL = "Estimated people who will be victims of a successful crime because their KYC data was stolen"


def top(attempts, crimes):
    row = lambda label, fig, odds: (f'<tr class="top"><th colspan="6"><div><span>{label}</span><b>{fig}</b><em>{odds}</em>'
                                    '<a href="#methodology">How we get this</a></div></th></tr>')
    return (row("Crimes shown to have been stopped by KYC in the last 60 days", "0", "")
            + row(ATTEMPTED, attempts, f"Your chance: 1 in {1 / ATTEMPT_SHARE:.0f}")
            + row(SUCCESSFUL, crimes, f"Your chance: 1 in {1 / SHARE:.0f}")
            + '<tr class="top say"><th colspan="6"><div>If your KYC data was stolen in one of these breaches, we estimate '
              f'a {ATTEMPT_SHARE * 100:.0f}% chance that you’ll be the victim of an attempted crime within a year, and a {SHARE * 100:.1f}% chance that you’ll be the victim of a successful one.</div></th></tr>')


def method(records, attempts, crimes, blank, entries, evidence_checked):
    li = lambda items: "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"
    return f"""<section class="method" id="methodology">
<h2>Methodology</h2>
<h3>How the table is built</h3>
<p>Every day, we search news reports in several languages, notices from companies and regulators, stock exchange filings, and the breach lists that US states publish. We add a company when all three of these are true:</p>
{li(["It has to check its customers’ identity by law (Know Your Customer rules, or KYC), or it handles those checks or files for companies that do.",
     "The breach exposed customers’ names together with an ID number, a birth date or an ID document.",
     "The company, a regulator or another official body has confirmed the breach. If only the hackers say it happened, it isn’t listed."])}
<p>We apply those tests to every breach, so most of them are left out, including much bigger ones. DoorDash is an example: hackers took a file with {a('https://www.theregister.com/security/2026/12/07/doordash-data-haul-tops-273m-email-addresses/5314992', '273.9 million email addresses')}. It isn’t in the table or in our crime estimates, because KYC rules don’t apply to customers ordering food, and DoorDash said that most of what was exposed was contact details. When a company on the list says that some of its customers only had their contact or account details exposed, we leave those customers out too. Two examples:</p>
<div class="eg"><table><thead><tr><th>Company</th><th>People in the breach</th><th>Counted here</th><th>Left out</th></tr></thead><tbody>
<tr><th scope="row">UOB Kay Hian</th><td>95,000</td><td><b>12,400</b></td><td>82,600 whose account details were exposed, not their ID</td></tr>
<tr><th scope="row">Lunar Bank</th><td>2,467</td><td><b>1,126</b></td><td>1,341 with only contact details exposed</td></tr></tbody></table></div>
<p>The records figure is the one given by the company, a regulator or a named investigator. “Not disclosed” means no figure has been given ({blank} of the {entries} entries), and we count those as zero. We’ll also have missed some breaches, so the real total is higher. General insurers and US insurers aren’t included. Each breach leaves the table after 60 days.</p>
<h3>Crimes shown to have been stopped by KYC: 0</h3>
<p>We looked for evidence that KYC prevents crime. Five independent reports found none:</p>
{li([f"<b>Netherlands Court of Audit, 2026.</b> Dutch banks spent €1.6B on KYC and other anti-money-laundering checks in a single year. The national auditors found the approach “inadequately effective”, and said {a('https://english.rekenkamer.nl/documents/2026/03/11/serious-consequences-unknown-benefits---an-audit-on-the-anti-money-laundering-approach-in-the-dutch-banking-sector', 'the results are unknown')}.",
     f"<b>Mirko Nazzari and Peter Reuter, 2025.</b> They reviewed the anti-money-laundering system worldwide and found {a('https://www.journals.uchicago.edu/doi/10.1086/735665', 'no evidence')} that laundering money is getting more difficult or expensive.",
     f"<b>Joras Ferwerda, 2008.</b> Do countries with stricter bank checks, including KYC, have less crime? His study of 17 countries found {a('https://www.uu.nl/sites/default/files/rebo_use_dp_2008_08-35.pdf', 'no clear link')}. What did go with less crime was countries working together.",
     f"<b>Michael Findley, Daniel Nielson and Jason Sharman, 2021.</b> KYC is supposed to help banks spot risky customers. The researchers tested this by asking 5,000 banks to open accounts for shell companies. They found that banks were {a('https://www.icij.org/inside-icij/2021/12/researchers-took-shell-companies-on-a-global-shopping-trip-with-financial-institutions-heres-what-they-found/', 'almost as willing')} to accept the risky ones as the safe ones.",
     f"<b>Senay Agca, Pablo Slutzky and Stefan Zeume, 2026.</b> From 2012, US authorities got tougher on banks that broke money laundering rules, which include identity checks. The researchers looked at FBI crime figures for 2010 to 2016 and found {a('https://jfqa.org/wp-content/uploads/2026/08/26751_Weight_of_Compliance.pdf', 'no noticeable change')} in crime rates."])}
<p>Every month, we search for new evidence linking KYC to crime prevention. To date, we’ve found none (last search: {evidence_checked}). The closest is a 2015 study of close to 100 countries, whose authors linked tougher money laundering rules to {a('https://onlinelibrary.wiley.com/doi/abs/10.1111/ecpo.12051', 'less money laundering')}. None of the authors of the five reports above found that checks by banks reduced money laundering or any other crime. The 2015 authors gave no separate result for identity checks either. They also compared estimates of hidden money and answers to opinion surveys, not crimes that anyone had counted.</p>
<p>The 0 means that nobody has shown that KYC prevented a crime. Police do use KYC records to investigate crimes that have already happened.</p>
<h3>{ATTEMPTED}: {attempts}</h3>
<p>We multiply the records exposed in the last 60 days by the share of people who are targeted after a breach: {records} × {ATTEMPT_SHARE * 100:.1f}% = {attempts}.</p>
<p>In a 2025 survey by the {a('https://www.idtheftcenter.org/post/2025-annual-data-breach-report-record-number-compromises/', 'Identity Theft Resource Center')}, 53.7% of people said they got more scam attempts after being told of a breach. On average, they had been told of {BREACHES_EACH:.1f} breaches that year. We assume that only one of those breaches led to the extra attempts, so we divide 53.7% by {BREACHES_EACH:.1f}, which gives {ATTEMPT_SHARE * 100:.1f}%. We count each person once, however many times criminals try. This survey was small, so treat the attempted figure as a rougher estimate than the successful one.</p>
<p>An attempt that fails can still be distressing for the person targeted.</p>
<h3>{SUCCESSFUL}: {crimes}</h3>
<p>We multiply the records exposed in the last 60 days by the share of stolen records that lead to identity theft: {records} × {SHARE * 100:.3f}% = {crimes}. We found no study that measures this share directly, so we estimated it from US figures for 2021:</p>
{li([f"Of the people who had been told their data was in a breach, {RATE_TOLD * 100:.1f}% were victims of identity theft that year. For everyone else, it was {RATE_REST * 100:.1f}%. We worked out both from a {a('https://bjs.ojp.gov/data-breach-notifications-and-identity-theft-2021', 'US government survey')}.",
     f"That difference comes to {EXTRA / 1e6:.1f} million extra victims.",
     f"US organizations sent {a('https://www.wspa.com/wp-content/uploads/sites/53/2026/09/2025-ITRC-Annual-Data-Breach-Report.pdf', '351.8 million breach notices')} that year. {EXTRA / 1e6:.1f} million divided by 351.8 million is {SHARE * 100:.3f}%."])}
<p>The same method with {a('https://www.aic.gov.au/sites/default/files/2022-11/sb40_data_breaches_and_cybercrime_victimisation.pdf', 'Australian government figures')} gives 1.7%. Crimes that police can trace to one breach are rarer: they linked {a('https://www.itnews.com.au/news/australian-police-link-over-11000-cybercrime-incidents-to-medibank-breach-606023', '11,000 cybercrimes')} to the 9.7 million customer records stolen from the Australian insurer Medibank, or 0.11%.</p>
<p>The estimate assumes that the breaches caused the extra identity theft. The surveys show that the two are linked, but not which came first. They cover all kinds of breaches, and companies would hold some of this information even without KYC. The US survey covered 12 months, so this is an estimate for about a year, and not for the 60 days.</p>
<p>In both estimates, we count each stolen record as one person. Someone whose data was stolen in two of these breaches is counted twice, because each breach puts them at risk.</p>
<h3>What criminals can do with this information</h3>
{li(["<b>Take your money:</b> get into your bank, card, pension or crypto accounts, buy things with your card details, or take over your phone number to receive your security codes.",
     "<b>Borrow or claim in your name:</b> take out loans, open credit cards and phone contracts, or claim your tax refund, benefits or insurance.",
     "<b>Pretend to be you:</b> open bank accounts to launder money, set up companies, rent or sell property, get a job or medical care, or give your name to the police.",
     "<b>Scam you or people you know:</b> call as your bank, the police or a relative, using your real details to win your trust.",
     "<b>Threaten you:</b> demand money to keep your information private, stalk you, or come to your home to rob you.",
     "<b>Pass it on:</b> sell your details to other criminals, or use them to make fake IDs."])}
</section>"""
