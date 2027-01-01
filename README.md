# BEEST 2

Bitcoin network emissions tracker by Daniel Batten: gross and net emissions, flare-gas mitigation, hashrate and price, refreshed every Saturday from public sources.

- `index.html`: the live chart, from 1 December 2025
- `history.html`: the same chain back to September 2019
- `methodology.html` / `methodology.md`: every input, calculation and assumption, with sources
- `series.json`, `history.json`: the data the charts draw, rebuilt every Saturday by the workflow in `.github/workflows/refresh.yml`
- `build_series.py`, `build_history.py`, `hashrate_feed.py`: the builders; `sources/`: the BEEST 1 and CBECI tables they read
- `banks-hacked.html`, `kyc-breaches.html`: rolling 60-day tables, rebuilt every day by `build_breaches.py` from `breaches.json` and `breaches-template.html`. The two crime lines and the methodology on the KYC page come from `kyc_method.py`. New incidents are added to `breaches.json` only; the date of the last search goes in `breaches-checked.txt`

## Banks table: what counts as hacked (rule set December 29, 2026)

- A bank is counted when someone got into its systems, or a supplier's, without permission: records exposed, money taken, or access stated by the bank, its supplier or a regulator.
- Not counted and not listed: DDoS attacks (traffic floods), attacks the bank says it stopped before anyone got in (even if it shut a service as a precaution), outages with no disclosed cause, leaks by the bank's own staff. Entries removed under this rule are kept in `breaches-excluded.json` with the reason, so they are not added again.
- Attack confirmed and a service shut, but access not stated either way: do NOT add it to `breaches.json`. Put it in `breaches-unsettled.json` (never shown on the site). Recheck every entry there at least every three days and update `last_checked`: move it into `breaches.json` when access is reported by the bank, a regulator or an investigator; move it to `breaches-excluded.json` when the bank reports a DDoS attack or a blocked attempt. The default is off the table until a hack is confirmed.
- **Every new fact is tested against all three tables in the same run**: Banks Hacked, Banks Offline and KYC Breaches. `cross_check.py` (run by `build_offline.py` and `search_status.py`) prints each name until each name is listed, or carries its reason (`not_hacked`, `not_offline`, `not_kyc`, or an entry in the unsettled or excluded file, by name or under `covers`).
- **The hacked rule is fixed (Daniel, January 1, 2027): do not loosen it.** An attack, a shutdown or "suspicious activity" is never enough on its own: someone must have got in. If a case seems to need a looser reading, leave it in `breaches-unsettled.json` and report it.
- **A confirmed break-in at a supplier, or at a system that banks share, counts for every bank shown to use the system that was broken into.** Look for all of them, not only the first named: `suppliers.json` lists every supplier, and `cross_check.py` says whose bank list to search next and which banks still have to be moved. Credit unions and labour banks count as banks. Added January 1, 2027.
- The test is applied before an entry is added, by whoever adds it and from whatever lead (the daily search, a form report, a list). Each new bank entry carries a `hack` field (basis, by, words) and each new KYC entry a `kyc_test` field (covered, ids, by); `build_breaches.py` refuses a new entry without it. Added December 29, 2026, after Hanseatic Bank was added from a form report on the strength of "cyber incident" and had to be moved to the unsettled list.
- `banks-history.json` keeps the day each bank entry was first seen; today's additions show in green, as on the KYC table.
- Both tables open on their newest 20 rows at every screen size. A link above each table opens the Jotform form for reporting a missed hack or breach.
