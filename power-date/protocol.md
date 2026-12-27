# POWER-DATE-01 protocol
Fixed 2026-12-21, before any backtest outcome was scored. The kill test had already surfaced rough outcomes for Abilene, Black Pearl, Sweetwater 1, Rockdale and Helios, so this is not a blind test.

**Unit.** A power phase: a stated MW at one site with one claimed power date. Construction completion, "ready for service" and energization are recorded as different events and never swapped.

**Claimed date.** Most recent dated public statement by the owner, operator, customer or utility, as of the as-of date. "Q2 2026" means the period April 1 to June 30; its end is the claimed date. "Mid-year" = June 30. "Late/end" = December 31. "Early" = March 31.

**Stage, from evidence published by the as-of date**
| Stage | Evidence needed | Range around claimed date |
|---|---|---|
| B | Substation or on-site generation reported built, or energization testing under way | 1 month before to 3 after |
| C | Power construction under way AND a signed interconnection/power agreement or issued air permit | 1 month before to 6 after |
| D | Agreement or permit, no evidence of power construction | 0 to 12 after |
| E | Claim only | 0 to 24 after |
Stage A = energization reported; no range is given.
**Pause overlay.** If the phase needs a new ERCOT connection of 75 MW or more and no approval or energization is evidenced, add 6 months to the late end. If approval status is unknown, say so and add 6.
A range never starts before the as-of date. Widths are judgment, not fitted. They will not be changed after scoring.

**Backtest.** Texas phases with a reported energization date and an earlier dated claim. As-of date = date of the earliest retrievable claim 3 to 18 months before actual energization. Stage uses only evidence published by then. The pause overlay applies only to as-of dates after 2026-08-03. Every eligible phase found is scored, including misses. Phases whose claimed date has passed with no reported energization are listed as open, not dropped silently.
Report: number of phases and sites, share inside range, median and mean absolute error in days of the claimed date (baseline) and of the range midpoint, and direction of error. Survivorship: only phases that got power can be scored, which flatters any method.

**Confidence.** High = stage B or A with a filing. Medium = stage C with a filing. Low = otherwise.

**Site gate.** At least 10 sites, each with a claimed date and one milestone in a source actually opened. Fewer than 10 = stop.
**Value.** Contract revenue per MW-month, low/base/high, applied to the phase MW. It is revenue, not profit, loss or savings.

## Deviations, recorded 2026-12-21 after the evidence was read
1. Helios: Galaxy's latest statement (December 17) says only "in 2027". We used the more exact "second quarter of 2027" from October 27.
2. Actual dates known only as a period are scored at the midpoint. "By quarter end" is scored on the last day.
3. Delivery to a tenant is scored when the claim was also about delivery. It is not a grid energization record.
4. Two finished phases where the claim and report describe different events, or fall outside the 18-month window (Horizon 1; Abilene's last six buildings), are shown but kept out of the headline error.
5. Childress would be High by rule. We set it to Medium because the filing that moves the date does not name the site.
6. Black Pearl was first drafted from a February 2026 claim. An earlier one (November 2025) is in the window, so the protocol requires that one.
7. The site filter was written after the evidence was read. It is not a blind sample.

## Changes after the first internal check, 2026-12-21
8. **Stage error fixed.** Our first run scored sites already running on their own substation as stage E or D. The protocol's stage B is "substation reported built", so they are B. First run: 3 of 6 inside the window, middle miss 369 days. We publish both.
9. **Two phases added:** Riot's first Corsicana substation and Applied Digital's Garden City site. They were found by going company by company. SEC and several investor sites refused automated requests, so IREN Childress phases 1 to 3, older Cipher sites, Hut 8, Bitdeer and others were not checked. For both we use the earliest claim about that site and that event.
10. **Held and late defined.** Held: at most 7 days after the claimed date on the latest possible day. Late: more than 7 days after it on the earliest possible day, or nothing reported. Otherwise unclear. This was written after the results were known.
11. **The power split was noticed after the results.** Whether a site already had power was not in the original plan. It is a pattern to test, not a tested result.
12. **By construction,** stage D and E windows start at the company's date, so an early finish always falls outside them.
13. **The pause overlay** is applied to Pecos only, where we cannot tell whether the phase relies on power already on site or on a load still under study. Every other ERCOT phase has a company-reported approval or a live connection.
14. Riot Corsicana Phase II (claimed for the end of 2025) was halted by Riot in January 2025 to study AI use. It is listed here and not counted.
15. **Corsicana moved from D to C** when a second check found Riot's May 2025 statement on substation work.
16. **Contested rows.** Horizon 1, Abilene's last six buildings and Barber Lake each have a mismatch or an amended schedule. Without them the split is 4 of 4 against 1 of 4. Both are published.
17. **Final wording fixes** after round 3 changed labels and caveats only. No number, window or score changed.
