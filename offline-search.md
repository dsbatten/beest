# Daily search for the Banks Offline table (batcoinz.com/banks-offline)
Rule of December 30, 2026. Written after the first list held 27 banks and a wider search found 87: the first list came only from banks already known to be attacked. Data file: banks-offline.json (fields explained at the top of build_offline.py). Build: python3 build_breaches.py, then python3 build_offline.py.

## What goes in
All three: (1) a customer service was shut: online banking, app, website with banking, cards, transfers or cash machines; (2) the bank, its supplier, a regulator or a news report quoting one of them says the reason was a cyberattack, a suspected one, suspicious activity, or a precaution against one; (3) it was off for at least 4 hours.
Out: maintenance, faults and "technical difficulties" with no cyber reason given; a public website alone; lower limits or shorter hours alone; loan-application, booking and enquiry systems; log-in by one method when another still works; banks a report does not name.
Trackers are leads only. Open or find a news report or notice from the bank before adding, and link that. Never estimate a date: use since_approx true ("By Dec 25") when the source only shows it was off by then. "overnight" with no hours = hours 8.

## The cause (added December 30, 2026)
Every entry needs "cause". "hacked": someone got into the bank or its supplier, by the same test as the banks table. "attack": an attack, an attempt, a DDoS attack or suspicious activity at the bank or its supplier, and no hack confirmed. "precaution": no attack on the bank or its supplier reported, only a general threat. When unsure between two, use the milder one. Whenever a bank is added or moved to breaches.json because of the incident that shut the service, set its cause to "hacked" here in the same run: the build prints any it finds that do not match.

## The inputs, every day
1. CROSS-CHECK OUR OWN LISTS. For every bank added since the last run to breaches.json (bank true), breaches-unsettled.json or breaches-excluded.json: was a service shut? A blocked attack, a DDoS attack or a precaution is not a hack, and it can still belong here.
2. investin.news/bank-cyber-attacks: the table "Banks with online services off or limited" and the "Online services" line of each entry. The page is long: read on with offset 100000 and 200000 when new entries are there.
3. bankincidents.org: rows tagged "Services down".
4. hellobanker.in/list-of-cyber-attacks-on-banks-in-26-27/ (India).
5. secondtalent.com/tools/bank-cyber-attack-tracker/, crowswatch.io/breach-watch and cyberoutages.com (the last often shows no list to a page fetch; skip it if so).
6. matt.security/bank-hacks: the "Services affected" line.
7. News searches, newest results: "bank suspends online banking precaution", "bank app unavailable cyber", "banks limit services cyber threats", and the same idea in Spanish, Portuguese, French, German, Dutch, Italian, Japanese, Korean, Chinese, Czech and Slovak, Slovenian and Croatian, Russian, Vietnamese, Malay and Indonesian. Split them over two days if needed.
8. SUPPLIERS AND GROUPS. When one supplier or one country shuts services for many banks, find the bank-by-bank list. One such report brought 13 banks in Japan and more than 25 in Bangladesh.

## Recheck, every day
Every "offline" and "uncertain" entry, newest first, for 60 days. One search can cover several banks in a country. Back: status "back" with the day. Still off: set last_report to the report's date. Nothing new: leave last_report alone; the build turns the row amber after 3 days. If someone is confirmed to have got in, the hacked table's own rule applies as well.

## Waiting: the length is not confirmed (Daniel, December 30, 2026: never on the table, only here)
Every bank on the table must be counted. A bank whose stop has no reported length, or is reported as under 4 hours, goes here and is rechecked daily. Move it to banks-offline.json once a report confirms at least 4 hours; delete it after 60 days.
- Karur Vysya Bank (India), app, Dec 26, back the same day. One outlet says ~3 hours (wellstrack.com), which would rule it out.
- Bank Van Breda (Belgium), parts of website and app, nights up to Dec 25-26. The bank has not said which services or for how long (brusselstimes.com/2464271).

## Leads not added yet, December 31, 2026
- InsingerGilissen (Netherlands): online payments suspended Dec 29 after "an irregularity" at its outside payment provider (rd.nl/a/insinger-gilissen-schort-onlinebetalingsverkeer-op-uit-voorzorg). No cyber reason given, so test (2) fails for now. Recheck daily.
- NWB Bank (Netherlands): payment services on working days only since Dec 29, no incident of its own. Shorter hours alone, so out.
- STOPS THAT START AFTER THE DECEMBER 31 RUN (add them on the next run, once a report shows they started):
  - Cassa di Ravenna (Italy): app and online banking, second stop, Dec 31, 6 pm to Jan 4, 7 am; the bank published a notice (businessonline.it/news/home-banking-bloccati-da-oggi-31-dicembre-al-4-gennaio-2027-le-banche-coinvolte-perche-e-cosa-fare-entro-le-18_n90160.html). Supplier CSE, preventive.
  - Banca Generali (Italy): named for the same stop, no notice by the bank seen. Banca Popolare Pugliese, Banca Agricola Popolare di Sicilia, Banca Popolare del Lazio, Blu Banca and Banca Popolare di Puglia e Basilicata: not confirmed for the second stop.
  - Beobank (Belgium): instant payments, Dec 31, 6 pm to Jan 4, 9 am.
  - Mizuho Bank (Japan): online banking, app and phone banking, Jan 1, 2 am to Jan 3, 8 am. Corrects the note of December 30: the bank says it is a precaution against cyberattacks (finance.yahoo.com/technology/articles/japans-mizuho-bank-halt-online-013619877.html).
- MoraBanc (Andorra): limited access to its app and online banking because of the wave of attacks, per a headline (altaveu.com/actualitat/empreses/onada-ciberatacs-porta-morabanc-limitar-acces-app-banca-en-linia_82657_102.html); not opened.
- Soneri Bank (Pakistan): app and internet banking off on Dec 28 "after a security upgrade" (pakera.pk/bank-apps-down-pakistan-status/); cyber reason not confirmed.
- BPI Direct BanKo (Philippines): app, online banking and cash machines off Dec 10 to 14 after unauthorized transfers; cause not disclosed.
- BNG Bank, NIBC, Ayvens, Nagelmackers, Degroof Petercam: rechecked December 31, but rd.nl, vrt.be and ictmagazine.nl cannot be opened from here. Use other sources.
- 13 Japanese banks on the SBI Neo Banking app: search results on December 31 say not before late January 2027; no page opened, so last_report was left alone.
- Pakistan, Dec 28-30: Bank Alfalah, Habib Metro, Easypaisa, JazzCash, UPaisa, Allied Bank: disruptions reported, cyber reason or length not confirmed per bank (pakobserver.net, profit.pakistantoday.com.pk).
- Banca di Piacenza (Italy): named only as a CSE member. CSE serves 223 banks, so look for more names, and for a second stop from Dec 31.
- Xchanging Italy break-in (Reuters, Dec 30): about 30 financial firms, most unnamed. Eurizon says fund-holding data was taken. For the hacked and KYC tables.
- HPB and Erste (Croatia): off around Dec 25-28, "technical difficulties"; no cyber cause confirmed. Also OTP, Agram, Podravska and Addiko.
- Principal Bank (US): group systems off from Dec 3, back Dec 14-15; not confirmed for the bank itself.
- Banco do Nordeste (Brazil), Nov 23-24; CSB Bank (India), Dec 24; livi bank (Hong Kong), Dec 26; Shinhan Bank Vietnam's second stop on Dec 23: lengths not reported.
- SBI Shinsei Bank (Japan): app off since Dec 18; the bank has not confirmed the link to SBI Neo Banking.
- Bank Kalsel (Indonesia), Himalayan Bank (Nepal), City Union Bank (India), Caixa Económica da Misericórdia de Angra and Banco BAI Europa (Portugal), Sumeria and BNP Paribas Factor (France), Spot Money (South Africa), Timo (Vietnam), CU*Answers credit unions (US), Janata, Mercantile and NCC banks (Bangladesh): not checked.
- Kyrgyzstan (Dec 14), Cambodia (Dec 24) and Ghana (late November): the central banks named no banks.
- ICICI Bank (India): app and online banking down on Dec 31; customers saw a "DDoS attack detected" message; the bank has not given a cause. Found through instatus.com/now/categories/banking, an outage list that gives no causes. Sources: openthemagazine.com, dnaindia.com.
- November 2026 is only partly searched.
