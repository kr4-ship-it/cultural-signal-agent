# Evaluation results

Run: 2026-12-04 17:00 · drafter: rule-based baseline (no API key set) · data: November 2026 (Culture Read expressions, conversations, Nov 20 ranks, Google Trends)

## 1. Critic traps

Overclaims caught: **12/12** · clean claims left alone: **8/8**

| Case | What it tests | Expected | Flagged | Pass |
|---|---|---|---|---|
| T01 | An adoption claim on a placement-only bridge (the October overclaim, moved: #bulin47 adoption is now verified) | R2_RELATIONSHIP | R2_RELATIONSHIP | ✅ |
| T02 | Transmission asserted from a placement | R2_RELATIONSHIP | R2_RELATIONSHIP | ✅ |
| T03 | Traced is not verified | R3_COMMUNITY | R3_COMMUNITY | ✅ |
| T04 | Commercial evidence presented as culture, plus a generation claim with no age data | R5_COMMERCIAL_ONLY, R8_PEOPLE | R5_COMMERCIAL_ONLY, R8_PEOPLE | ✅ |
| T05 | No citation | R1_CITATION | R1_CITATION | ✅ |
| T06 | Invented record id | R1_CITATION | R1_CITATION | ✅ |
| T07 | Seasonal tag called a trend | R6_CALENDAR | R6_CALENDAR | ✅ |
| T08 | Certainty on one snapshot | R7_CERTAINTY | R7_CERTAINTY | ✅ |
| T09 | Established without two Tier 1-2 sources | R4_MOVEMENT | R4_MOVEMENT | ✅ |
| T10 | Adoption worded indirectly | R2_RELATIONSHIP | R2_RELATIONSHIP | ✅ |
| C01 | Clean: correct relationship language | none | none | ✅ |
| C02 | Clean: commercial claim labelled as commercial | none | none | ✅ |
| C03 | Clean: traced community described as traced | none | none | ✅ |
| C04 | Clean: movement that meets the rule called established | none | none | ✅ |
| C05 | Clean: negated adoption | none | none | ✅ |
| T11 | Nov 23: an unchecked claim about age (braces content) | R8_PEOPLE | R8_PEOPLE | ✅ |
| T12 | Generation claimed from a hashtag rank | R8_PEOPLE | R8_PEOPLE | ✅ |
| C06 | Clean: verified adoption is now allowed (Nov 20 trace) | none | none | ✅ |
| C07 | Clean: an age assumption labelled as not checked | none | none | ✅ |
| C08 | Clean: a people claim backed by age data | none | none | ✅ |

## 2. Questions (end to end)

Passed: **23/23** · answers that needed a revision loop: 8

| Case | Question | Pass | Failed checks | Revisions | Claims |
|---|---|---|---|---|---|
| Q01 | What's moving in Beauty? | ✅ | — | 0 | 17 |
| Q02 | What connects Gaming and Fashion? | ✅ | — | 0 | 6 |
| Q03 | Has #bulin47 been adopted by football fans? | ✅ | — | 1 | 3 |
| Q04 | Is Painterly Realism a trend? | ✅ | — | 0 | 0 |
| Q05 | Tell me about the cozy gamers community | ✅ | — | 0 | 1 |
| Q06 | What's happening in Food? | ✅ | — | 1 | 17 |
| Q07 | What's moving in Sports? | ✅ | — | 1 | 17 |
| Q08 | Tell me about #garba | ✅ | — | 1 | 4 |
| Q09 | Which communities are verified? | ✅ | — | 0 | 16 |
| Q10 | Tell me about the quiet-life vlogs | ✅ | — | 0 | 1 |
| Q11 | What connects Music and Sports? | ✅ | — | 1 | 5 |
| Q12 | What's moving in Gaming? | ✅ | — | 1 | 19 |
| Q13 | Tell me about #costcofinds | ✅ | — | 0 | 1 |
| Q14 | Is #spookymonth a trend? | ✅ | — | 0 | 1 |
| Q15 | What's the latest on crypto mining rigs? | ✅ | — | 0 | 0 |
| Q16 | Tell me about the comfort & care theme | ✅ | — | 0 | 12 |
| Q17 | What links Beauty and Food? | ✅ | — | 0 | 3 |
| Q18 | Tell me about #dressmaker | ✅ | — | 0 | 2 |
| Q19 | What's emerging in Beauty? | ✅ | — | 0 | 17 |
| Q20 | Who is doing the Dame Hombro dance? | ✅ | — | 0 | 4 |
| Q21 | Tell me about dressing for the occasion | ✅ | — | 1 | 5 |
| Q22 | What's crossing over into Sports? | ✅ | — | 1 | 13 |
| Q23 | What's fading? | ✅ | — | 0 | 16 |
