# Exp-254 · shot details from a judge · fixed before any answer · 23 December 2026

**Why.** On shifted films, joined shots without details score 3.0 to 4.0 of 10; with perfect details 4.75 to 5.5 (`ten.py`). Details are the largest single loss.
**Sheets.** `detail.py K`: one per joined shot (exp-251 rules), whole view, two close views at the release, 12 basket views 0.24 s apart. No labels are read. 56 at k = 3, 53 at k = 4.
**Judge.** Fresh Claude sessions, at most 20 sheets each: went in (0 to 100), kind (2, 3 or free throw).
**Development, k = 3.** Choose between "the app's detail first, judge fills gaps" and "judge first, app fills gaps". Went in means 50 or more.
**Check, k = 4, scored once with the choice fixed.** Pass: make or miss right on at least 90% of matched shots, kind right on at least 95%, and the ten-stat score up by at least 1.0 over "judge shots, details unknown". Scorer and references unchanged.
**Limit.** Same four games. The shot rules were already written on them.

## Choice after k = 3, fixed before any k = 4 answer
App's detail first, judge fills gaps: make 51 of 52, kind 52 of 52, ten-stat 4.75 (5.25 with exp-252's rebound rule) against 3.25. Judge first was worse, 47 of 52 on makes. Sheets with no basket time now use a wider view from our player towards the nearer end (`detail2.py`); 13 of 56 at k = 3 had shown no basket. Primary judge for the check is Claude; Gemini Helium Low judges the same sheets and is reported beside it.

## Rendering fault, found before any scoring
The first k = 4 sheets with a known basket time lost their 12 basket pictures (my edit). The judges reported it. The fixed maker asserts no blank cell. The 37 affected sheets are judged again by fresh sessions; answers for the 16 unaffected sheets, whose pictures are byte-identical, are kept. The first Gemini batch had the same fault and is dropped for those 37.
