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
6b. https://banksdown.com - read it only on the nights when the "offline" group is due (`search_status.py tonight`), never nightly. Look only at incidents whose own text gives a cyberattack, a suspected attack or a precaution as the reason; ignore every other incident and do not save it as a lead. On January 1, 2027, 6 of its 34 unmatched names passed that filter.
7. News searches, newest results: "bank suspends online banking precaution", "bank app unavailable cyber", "banks limit services cyber threats", and the same idea in Spanish, Portuguese, French, German, Dutch, Italian, Japanese, Korean, Chinese, Czech and Slovak, Slovenian and Croatian, Russian, Vietnamese, Malay and Indonesian. Split them over two days if needed.
8. SUPPLIERS AND GROUPS. When one supplier or one country shuts services for many banks, find the bank-by-bank list. One such report brought 13 banks in Japan and more than 25 in Bangladesh.

## Recheck, every day
Every "offline" and "uncertain" entry, newest first, for 60 days. One search can cover several banks in a country. Back: status "back" with the day. Still off: set last_report to the report's date. Nothing new: leave last_report alone; the build turns the row amber after 3 days. If someone is confirmed to have got in, the hacked table's own rule applies as well.

## Waiting: the length is not confirmed (Daniel, December 30, 2026: never on the table, only here)
Every bank on the table must be counted. A bank whose stop has no reported length, or is reported as under 4 hours, goes here and is rechecked daily. Move it to banks-offline.json once a report confirms at least 4 hours; delete it after 60 days.
- Karur Vysya Bank (India), app, Dec 26, back the same day. One outlet says ~3 hours (wellstrack.com), which would rule it out.
- Bank Van Breda (Belgium), parts of website and app, nights up to Dec 25-26. The bank has not said which services or for how long (brusselstimes.com/2464271).

## Leads from January 2, 2027 (start here)
- Hamkorbank (Uzbekistan): app off on December 29 and 30 for work "to improve the security and stability" of its systems (uzdaily.uz); no cyber reason given. Tenge Bank was added the same night: find whether its app is back.
- TJSB Sahakari Bank (India): added; off until a security review ends. Look for the day it comes back.
- Smriti Nagrik Sahakari Bank (India, hacked table): shut its server after an alert; which services and for how long is not reported.
- Mediobanca Premier (Italy): instant transfers stopped until January 4, 8 am (it.euronews.com, January 1); start day and its own reason not seen.
- Agrigento and other Italian customers were told by their banks that a hacker took personal data (agrigentonotizie.it/cronaca/dati-personali-hacker-avviso-banche-via-mail-correntisti.html): not opened. Which banks? For all three tables.
- Alliance Bank (Malaysia): app not fully back on December 26; no reason given. AmBank: overnight closures only, so out.
- January 4, 7 am: the Italian CSE banks are due back. BNG Bank's next update is due January 4, noon.
- J&T Banka: internet and mobile banking due back in the week of January 4. Penta Bank: app back January 1, internet banking still off.
- Not rechecked on January 2 (take first on the next offline night): VYBE, Mafra, Japan Post Bank, Maybank Singapore, Maybank Indonesia, Himachal Pradesh and Rajasthan co-operative banks, Cathay United Bank, Banca Ifis, Mizuho, Taiko, Docomo SMTB, SBJ and the nine labour banks. Searched, nothing newer found: Bangladesh (16 banks), Hanseatic, Holm Bank, Thémis, Nagelmackers, Degroof Petercam.
- Done from the January 1 leads: Tenge Bank (added), the recheck of BNG, NIBC, Ayvens and the SBI Neo Banking banks.

## Leads from the January 1, 2027 daytime search (start here)
- Ends announced: Taiko Bank January 4, 6 am; Docomo SMTB January 4, midnight; SBJ Bank January 4, 8:30 am (ithome.com.tw/news/181853). Kirayaka and Sendai: online banking off over New Year, end not stated.
- BNU Timor (Timor-Leste): online banking and app off after a cybersecurity alert, December 28 (cyberoutages.com); no notice opened.
- Caixa Agrícola de Bombarral (Portugal, back by January 1) and Jodhpur Central Co-operative Bank (India, December 28), per investin.news; no notice opened.
- CRDB Bank (Tanzania), Frost Bank (US), TSB (UK) and Raiffeisen Bank (Russia): outages on cyberoutages.com, no cyber reason seen.
- BNG Bank: off until at least January 4 and reported to police, per investin.news; find the bank's notice.
- Bank of Cyprus hacked-table case still unsettled; the central bank of Cyprus named no banks on January 1.
- Rabobank (Netherlands) and ASN Bank: new accounts only, so out.
- Not rechecked on January 1: Bank of India, Himachal Pradesh and Rajasthan co-operative banks, Japan Post Bank, Penta Bank, BAI Europa, Mafra, Holm Bank, Bank of India in Kenya and Uganda, Cathay United Bank, BPI VYBE, Degroof Petercam, and the 14 Bangladeshi banks. Saraswat, Bank of India and Tamil Nadu Grama Bank: one search, nothing newer found.

## Leads not added yet, January 1, 2027
- InsingerGilissen (Netherlands): online payments suspended Dec 29 after "an irregularity" at its outside payment provider (rd.nl/a/insinger-gilissen-schort-onlinebetalingsverkeer-op-uit-voorzorg). No cyber reason given, so test (2) fails for now. Recheck daily.
- NWB Bank (Netherlands): payment services on working days only since Dec 29, no incident of its own. Shorter hours alone, so out.
- CSE second stop (Italy), added January 1 for thirteen banks, plus Banca Ifis (its own stop): planned to end January 4, 7 am. Recheck each that morning. Banca Agricola Popolare di Sicilia and Blu Banca: not confirmed for the second stop.
- Ends announced: Mizuho Bank January 3, 8 am; Beobank January 4, 9 am; Affin Bank January 4, 6 am (yappatyih.com); J&T Banka early in the week of January 4; Deželna banka Slovenije after New Year, no date.
- Helios (France, payment app of Younited, no bank licence seen): app and web access cut December 21 after unusual login attempts, as a precaution (dpo-partage.fr); length not known.
- CU*Answers credit unions (US, December 18 to 23): Quest, Notre Dame and MEMBERS1st named on bankincidents.org/united-states, each with its own page; open a notice before adding.
- Atlantic Bank (Belize): personal logins paused December 23 (antigua.news, breakingbelizenews.com); not opened.
- Alliance Bank (Malaysia): apps not fully back on December 26, no reason given. ASN Bank (Netherlands): new accounts only, so out.
- MoraBanc (Andorra): limited access to its app and online banking because of the wave of attacks, per a headline (altaveu.com/actualitat/empreses/onada-ciberatacs-porta-morabanc-limitar-acces-app-banca-en-linia_82657_102.html); not opened.
- Soneri Bank (Pakistan): app and internet banking off on Dec 28 "after a security upgrade" (pakera.pk/bank-apps-down-pakistan-status/); cyber reason not confirmed.
- BPI Direct BanKo (Philippines): app, online banking and cash machines off Dec 10 to 14 after unauthorized transfers; cause not disclosed.
- BNG Bank, NIBC, Ayvens, Nagelmackers, Degroof Petercam: rechecked December 31, but rd.nl, vrt.be and ictmagazine.nl cannot be opened from here. Use other sources.
- 13 Japanese banks on the SBI Neo Banking app: search results on December 31 say not before late January 2027; no page opened, so last_report was left alone.
- Pakistan, Dec 28-30: Bank Alfalah, Habib Metro, Easypaisa, JazzCash, UPaisa, Allied Bank: disruptions reported, cyber reason or length not confirmed per bank (pakobserver.net, profit.pakistantoday.com.pk).
- Mediobanca Premier (Italy): instant transfers stopped until January 4, 8 am; reason not checked.
- CSE (Italy) serves 223 banks (its whole network; nobody has published how many lost service): look for more names, for both stops.
- Xchanging Italy break-in (Reuters, Dec 30): about 30 financial firms, most unnamed. Eurizon says fund-holding data was taken. For the hacked and KYC tables.
- HPB and Erste (Croatia): off around Dec 25-28, "technical difficulties"; no cyber cause confirmed. Also OTP, Agram, Podravska and Addiko.
- Principal Bank (US): group systems off from Dec 3, back Dec 14-15; not confirmed for the bank itself.
- Banco do Nordeste (Brazil), Nov 23-24; CSB Bank (India), Dec 24; Shinhan Bank Vietnam's second stop on Dec 23: lengths not reported.
- SBI Shinsei Bank (Japan): app off since Dec 18; the bank has not confirmed the link to SBI Neo Banking.
- Bank Kalsel (Indonesia), Himalayan Bank (Nepal), City Union Bank (India), Caixa Económica da Misericórdia de Angra and Banco BAI Europa (Portugal), Sumeria and BNP Paribas Factor (France), Spot Money (South Africa), Timo (Vietnam), CU*Answers credit unions (US), Janata, Mercantile and NCC banks (Bangladesh): not checked.
- Kyrgyzstan (Dec 14), Cambodia (Dec 24) and Ghana (late November): the central banks named no banks.
- November 2026 is only partly searched.

## banksdown.com, all 34 unmatched names checked (January 1, 2027)
Added: Maybank Indonesia, Public Service Credit Union, TruNorth (found on the way). Unsettled: Bison Bank. Excluded: Banco BPI (found on the way).
Open leads:
- UnionDigital Bank (Philippines): app off since December 22 or 23 "for maintenance"; on December 21 the central bank said some of the country's disruptions came from cybersecurity issues and named no bank. Add if the bank or the central bank gives a cyber reason.
- Mooney (Italy, payments; KYC lead): confirmed on December 5 that data was stolen. Only the hackers' samples show IBANs and ID documents. Add to the KYC table if Mooney says names were taken with ID numbers, birth dates or ID documents.
- African Bank (South Africa): instant payments off from December 27 because of a spike in attempted fraudulent payments. Fraud, no cyber reason given.
- Amonatbonk (Tajikistan): app disrupted December 28, no reason given. MEMBERS1st, Notre Dame and Quest credit unions (US): also hit through CU*Answers; the day each one came back is not confirmed.
Out: ordinary faults or maintenance with no cyber reason (NMB, Globus, Polaris, FirstBank, IDBI, India Post Payments, Bank of Baroda, HDFC, Regions, Ceska sporitelna, RHB, GTBank Ghana, Absa Uganda, Westpac NZ, Amar Bank, Bank Saqu, HPB, and BDO, Security Bank, Chinabank, PNB, UnionBank and GCash on December 15); share trading only (Absa South Africa); a website only (Reserve Bank of New Zealand); cash shortage (Desjardins); not a bank (PayCenter, GCash). Maybank Malaysia was already listed as "Maybank (Malaysia)".
