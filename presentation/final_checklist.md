# Final Check Before the Presentation

Status checked on December 10, 2026 against the instructor's final-check form. "Evidence" says where a judge or grader can see each item.

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Team members | Connor Hairgrove (individual project) | — |
| 2 | Central question | Written | Slides 1 and 3; README header |
| 3 | One central question + 2–5 branches, each changes the answer | **Done** | Slide 3: three branches, each with a "Changed the answer" line |
| 4 | At least one branch makes a prediction | **Done** | Branch 1: linear regression tested on 3,365 held-out trips (test R² 0.906); slide 6 |
| 5 | One-sentence headline | **Done** | Slide 2 title; first line of `talking_points.md` |
| 6 | Recommendation fits the evidence (pilot or test, not a rollout) | **Done** | Slides 2 and 8: two 60-day pilots against control zones; "test first, don't roll out" |
| 7 | Can explain where numbers came from and how data was filtered | **Done** | Appendix A1 row flow (20,000 → 16,827); `queries/`; slide 7 notes |
| 8 | Can name the assumptions | **Done** | Slide 7 "Assumptions" box |
| 9 | Every number and chart matches our results | **Done** | Deck built from `data/` by `build_deck.js`; hard-coded figures re-checked against `results.json`. Two mismatches found and fixed: RMSE $8.33, not $8.34; gap total $70,635 everywhere |
| 10 | Can read the key output in plain English | Practice | "Reading the key output in plain English" in `talking_points.md` |
| 11 | Answer in 5 seconds; titles tell the story read alone | **Done** | Slide 2 shows the answer as three big numbers and one line; every slide has one idea, a finding as its title, and almost no other text |
| 12 | Labels directly on charts; bar charts start at zero | **Done** | Value labels on every bar; no chart legends (a two-word color key beside the one stacked chart); every bar axis starts at $0 or 0% |
| 13 | Color highlights only the data that proves the title | **Done** | Grey for context, orange for the proof: New York's rank, the per-trip effect, the final model, short-trip shares, Houston/LA driver value |
| 14 | No falsely precise numbers | **Done** | Presentation slides use whole % and 2-decimal R²; appendix trimmed to 2–3 decimals |
| 15 | Materials submitted (.pptx or URL) | **You** | Submit `BUS310_Final_Presentation.pptx` (and the appendix file) |
| 16 | Website link opens without login | **You** | Only if you submit the Streamlit dashboard. It isn't deployed yet, so submit the .pptx instead or deploy and test in a private window |
| 17 | AI disclosure names the tool, summarizes prompts, says what AI produced | **Done** | `AI_DISCLOSURE.md` (updated to cover the deck); full log in `docs/` |
| 18 | Practiced and timed out loud | **You** | Script runs about 4:50 |
| 19 | Can explain the board and take a judge's question | **You** | Q&A by audience in `talking_points.md` |
| 20 | Rehearsed likely judge questions | **You** | Same Q&A section |
| 21 | EXP Reflection Paper due Dec 17, 9:30 AM | **You** | — |
