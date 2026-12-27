# POWER-DATE-01 verification (internal check, not peer review)

Checked 2026-12-21 by a fresh reviewer who did not build the study. No contact with anyone, no git, no spend.
Method: started from the page source and ledger.json. Opened sources myself. I did not fetch SEC pages live. I used the saved raw copies (scratchpad `raw_sites` and `raw`). All 352 recorded sha256 hashes in manifest.jsonl matched their files. Wrote my own recompute code before reading model.py.

## What matched
- Galaxy: $3.5B 9.875% notes issued July 28, 2026; completion guarantee "not limited in amount"; Phase II 260 MW critical IT; deliveries start Q2 2027; $29M monthly interest recomputes ($28.8M).
- Cipher: $359.3M is "the first $359.3 million of costs in excess of the initial budgeted amount"; 300 MW gross, 300 MW interconnection approved; Phase I target Sept 30, 2026; halls Q4 2026 to Q1 2027, "on track with the revised delivery schedule". Tenant termination wording in the 10-K is present.
- Riot: rent starts "no later than 60 days after delivery of its powered pads"; 400 MW Sept 2027; $28B / 15 years / 910 MW; Corsicana expansion approved by ERCOT. Rockdale 96 MW Dec 2027, 25 MW delivered May 2026.
- ERCOT: Aug 3 directive and 75 MW threshold; Batch Zero study report Oct 8, 2027; Dec 17 slide says energization "resumes" for Base Load loads that meet conditions.
- Core Pecos 185 MW, 1H 2027; IREN $9.7B Microsoft; Horizon 1 accepted Aug 2026; Fermi air-permit court challenge and no final lease; Oracle Dec 14 completion "ahead of schedule"; Crusoe/DCD "mid-2026", "first half of 2025".
- SynMax's own check: 168 projects, 11 GW. Epoch is an open, satellite and permit based database.
- All numbers recompute: monthly revenue, ten windows (Helios is one day different only because of month-end rounding), all backtest day counts, medians (12 and 369 days), means, 3 of 6 inside, 5/1/3 held/unclear/moved, and the "loose" 22-day median and 60-day mean.

## What was wrong or weak (ranked)
1. Headline mixes events the method says must not be mixed. Two of the three "moved" dates (Horizon 1: commissioning vs customer acceptance; Abilene last six: completion vs power, and Oracle says "ahead of schedule") are kept out of the error rate for that reason, yet counted in the headline. Barber Lake is "moved" by the code rule because no delivery is reported, while Cipher says it is on track with its amended schedule. A company lawyer will point at this.
2. The held/unclear/moved rule is not in protocol.md. It is only in model.py: moved if delivery was 90+ days late (or none yet), held if delivered no more than 7 days late, else unclear. The page never states it. A 7-day and 90-day cutoff is a judgment that changes the 5/1/3 split.
3. Stage choices are conservative against protocol.md. Black Pearl, Rockdale 25 MW and Childress 4 and 5 were already-powered sites (the ledger notes say "site already had power") but were scored stage E (claim only, 0 to 24 months). Stage B would put all six backtest cases inside their windows. The "3 of 6" result and the "we lost" story depend on this.
4. The test is partly built to lose. For stages D and E the window starts at the company's date, so any early delivery is outside it by construction. The window midpoint is then compared to a date. The page does say the midpoint is not a predictor.
5. Childress: the page says IREN "gave no new delivery date". IREN's Q1 FY27 release says contracted ARR is "now targeted for January... may extend to the end of February" after a customer-requested design change. That is not a Childress date, but a reader may see it as one. Also, the 10-Q says the contract extends dates for customer-requested changes and talks are ongoing; "IREN extended the dates in November" is stronger than that. The table shows $121M a month without saying it is 150 of 200 MW.
6. Corsicana $68M is a 15-year average. Contract base rent is $130 per kW per month, escalating 3%, so year-one rent on 400 MW is about $52M. The page says early months are worth less, but the headline number overstates the first months by about 30%.
7. "Aug 3, the grid operator paused" is imprecise: Aug 3 is the governor's directive date, and ERCOT paused "in response". Fix: "After an August 3 directive from the governor, ERCOT paused..."
8. "SynMax ... puts a price on delay": not confirmed. SynMax's accuracy page I opened gives only "days shifted", no dollars. The kill test says otherwise, from a different page I did not see. Remove or cite the page.
9. Fermi: "No signed lease" omits that a hyperscaler signed a $200M prepayment agreement and is working toward a lease (Nov 12 release). Add it.
10. Table row for Abilene says "last two of eight buildings" while the backtest says "last six". Pecos "300 MW utility contract" is, in the source, "~300 MW current available power".
11. Pause overlay (+6 months) was applied to no site and is not mentioned on the page. model.py says approval is evidenced or the site is outside ERCOT. I could not confirm that for Pecos.

## Thesis attack
- Easy cases are in the "held" group (Rockdale 25 MW at an energized site, Childress 4 and 5 bitcoin load). The hard AI-campus cases are the ones that moved. This is survivorship, and it flatters the "held" count and the companies.
- Sample is mostly SEC filers. Vantage Frontier, Stargate Milam and others were rejected for lack of an opened document. Private campuses that lenders care about are under-represented. The page says "mostly SEC filings" but not that the biggest private sites are missing.
- Possible missed Texas case: Core Scientific Denton/CoreWeave delay in 2025. I recall it from memory, did not verify it here, and it was not backtested (kill-test records Denton as having no earlier dated claim retrieved). It would likely add one more "moved".
- Nine cases is anecdote. The page says six is small. The headline "A date tends to hold, or move by months" is a stronger sentence than nine cases support.

## Could not check
- TeraWulf's tenant termination wording: not found in the saved 10-Q. The page text says TeraWulf "tells investors". Cite the filing or drop TeraWulf.
- Cleanview, Sightline, Aterio: confirmed only by web search summaries. Aterio only by a secondary mention.
- Live rendering, mobile layout, and the CSV and zip downloads. I read source only.
- Whether the site-level "17 sites, three never opened, one refused" count matches (it matches the rejects list in sites.json).

## Scores (out of 10, honest)
- Novelty 6. Epoch, SynMax, Cleanview and Sightline already cover much of this. The Texas, document-per-date, open ledger is a narrow gap. No page change fixes it. Only a larger set of sites and backtest cases can.
- Evidence 8. Nearly every fact matched. Raise to 9 by fixing items 1 to 3 and 5 to 9 and citing TeraWulf.
- Usefulness 7. A lender wants power approval, not a company's date. Add the Riot 270-day termination right and rent credits after 60 days late (in the 10-Q) and show year-one rent. Needs more sites.
- Clarity 8. Strong writing. State the held/moved rule and avoid counting excluded events in the headline.
- Buyer value 6. Nine cases and ten sites will not convince a senior lender to pay. Only a larger, pre-registered backtest and a real free assessment can lift it.

## Round 2 (2026-12-21, second fresh reviewer; no contact, no git, no spend; saved copies only)

**Recomputed with my own code:** held 5, unclear 1, late 5. Already powered: 4 of 5 held. Had to be built: 1 held, 1 unclear, 4 late (1 of 6). Eight scored phases: claim miss median 22 days, mean 49.25; window-midpoint miss median 98, mean 161.75; 8 of 8 inside. First run 3 of 6 inside, median 369. Riot dates and dollars recompute: Nov 10 2027, Jun 7 2028, $52.0M a month, about $461M for 270 days. All match the page. Corsicana 2024 and Garden City 2023 promise and outcome match the saved sources. The live page matches the source file.

**What is still wrong or weak (ranked)**
1. **Pecos contradicts its own source.** The cited Q3 deck lists Pecos under "Power under load study, Batch Zero, Studied Load, about 200 MW", not under "secured grid-connected". ERCOT's Dec 17 slide resumes energization for Base Load only. The page says "about 300 MW of power at the site" (the 10-K utility table) and "None of the ten needed" the six-month pause. The protocol says add 6 months when approval status is unknown. Fix: state the deck's wording and apply the overlay (window to Dec 2028), or say the 185 MW may use the existing 300 MW and we cannot tell.
2. **Headline depends on the three contested rows.** Set aside Horizon 1, Abilene last six, and Barber Lake and the split is 4 of 4 versus 1 of 4. Fix: add that sentence next to the headline.
3. **Status line says "Date rules set before scoring."** The protocol says the held/late cutoffs (7 and 90 days) were written after results, stages were corrected after the first run, and two phases were added. Fix the status line to say so.
4. **ERCOT wording.** Dec 17 resumption applies only to Base Load that met the energization checklist; Studied Load stays waiting. The August pause covered crypto mining too and the Batch Zero study. Say "Base Load".
5. **Riot clause is Riot's 10-Q summary, not the lease** (the lease is not yet filed). Termination is a right to give 30 days' notice, curable. Dates apply the full-phase target to all 400 MW; credits and the first miss could start per block (first block June 28, 2027). Add all three.
6. **Corsicana is stage D, "no filing showing power construction".** Riot's May 1, 2025 release says substation work continues, due early 2026. Not cited. Stage C would put the window at Aug 2027 to Mar 2028.
7. **Barber Lake 180 days** is quoted correctly but drops "300 days for force majeure, extended for tenant delay". The Dec 2025 10-K no longer repeats the day count. Add both.
8. **Childress:** the 10-Q also says capacity targeted for Dec 31, 2026 now comes "during the following quarter". Cite it. Window is narrow for Low confidence.
9. Pecos $26.9M is a proxy, not a contract figure; label it "estimate". Fermi's "beginning in 2027" is read as Dec 31 2027.
10. 8 of 8 inside is close to guaranteed by 24-month windows. The page says so; keep it.

Fixed since round 1: Aug 3 wording, Fermi prepayment, Childress date, Corsicana year-one rent, SynMax claim, Abilene row.

**Not verified:** TeraWulf wording, Cleanview/Sightline/Aterio, mobile layout, downloads, Abilene Feb-to-Dec Crusoe dates beyond DCD.

**Scores:** novelty 7, evidence 7, usefulness 7, clarity 8, buyer value 6.

## Round 3 (2026-12-21, third fresh reviewer; no contact, no git, no spend; saved copies only)

**Round 2 fixes confirmed on the rendered page and in ledger.json:** Pecos (deck wording, six-month overlay, window to Dec 2028, "Our estimate" label); the 4 of 4 against 1 of 4 sentence; status line; ERCOT "base load" wording; Riot clause caveats (summary not lease, 30 days' notice and cure, per-block dates); Corsicana stage C with the May 2025 statement; Barber Lake 180 and 300 days with tenant delay and the later filings giving no day count; Childress "following quarter"; Fermi date reading. The new "If it runs late" column matches the saved filings for Corsicana, Barber Lake, Childress and Black Pearl; Helios, Rockdale and Pecos "Not found" holds.

**Recomputed with my own code:** eight scored phases: claim miss median 22, mean 49.25; window-midpoint miss median 98, mean 161.75; 8 of 8 inside; ten-phase loose median 30, mean 78.9. First run 3 of 6 inside, median 369. Held 5, unclear 1, late 5. Already powered 4 held of 5; had to be built 1 held, 1 unclear, 4 late. Without the three contested rows: 4 of 4 and 1 of 4. Riot: Nov 10 2027, Jun 7 2028, $52.0M a month, cap about $461.6M. Helios interest $28.8M. Corsicana stage C window Aug 31 2027 to Mar 31 2028. All ten windows and the monthly figures recompute.

**Still wrong or weak (ranked)**
1. The headline, the meta description and the table labels still count and label contested rows as plain lateness ("About 5 months late" for Abilene's last six, where Oracle says early; "About 7 months late" for Horizon 1, a different event). The caveat is below the fold. Fix: label those two rows "Reported 5 months after a March 2025 date; Oracle says early" and "Reported 7 months after the date; a later step than promised", and put "one of four, or one of six counting three rows that need care" in the description.
2. The selection rule on the page says "a named customer or lender". The rule actually applied (G4) is broader: Sweetwater has no named tenant or lender, and Fermi's customer is undisclosed. Fix the Method sentence.
3. Childress row says the date was "moved from year-end", but the filing does not name the site (the row says so itself). Mark it as our reading.
4. Black Pearl "Held, early" omits that Cipher's quarterly report says the lease milestone dates were amended three times between November 2025 and July 2026.
5. Sample page heading "Track record" rests on one earlier date. Rename "An earlier date at this site".
6. "A late month is usually rent that starts later, not rent that is lost" is unsupported and sits beside exit rights. Say "often".
7. Powered-versus-built split is post hoc, n=11, one-sided Fisher p about 0.07, and the powered group had shorter look-aheads. Two built cases are 2023 bitcoin sites.

**Not checked:** TeraWulf wording; Cleanview, Sightline, Aterio; mobile layout and downloads; Oracle's own schedule.

**Scores:** novelty 7, evidence 8, usefulness 7, clarity 8, buyer value 6.

### Response to round 3
All wording fixes (items 1 to 6) were applied after this review, and the caveats from item 7 sit under the first chart and in the page description. The founder accepted these scores and approved release below the 9 out of 10 gate. No number, window or score changed. No fourth review was run, so the scores above stand as final.
