# AI Disclosure: Prompt Log
BUS 310 Final Project · Connor Hairgrove · Tool: Claude (Anthropic)

Every prompt Connor gave the AI is quoted below, followed by what the AI did in response. All database access was read-only (`sqlite3 ... ?mode=ro`) on RideShare.db. The exact prompts given to each AI agent are in [`agent_prompts.md`](agent_prompts.md), and every planning query is saved in [`../queries/00_baseline_queries.sql`](../queries/00_baseline_queries.sql).

## Session 1 (2026-11-17)
**Prompt 1:** "this is the Database that i am sharing with you"
**What Claude did:** Opened RideShare.db read-only and listed its 8 tables, row counts and columns. Flagged a duplicate payment-method field (trips vs. payments) and the personal data in `users` (names, emails, phones). → `queries/00_baseline_queries.sql` block B01

## Session 2 (2026-11-19)
**Prompt 2:** "i need you to come up with a central question based of the questions we already come up with" (Checkpoint 1 pasted)
**What Claude did:** Ran read-only checks: trip status counts, payment status counts, missing or duplicate payments, and revenue by city. Reworded the central question so the gap is split into volume vs. revenue per trip (revenue = volume × per-trip revenue). Flagged that 207 in-progress trips weren't excluded, that refunds are assumed to be full, and that the reference sheet's counts don't match the database. → blocks B02–B06
Result: Houston $183,343 (4,432 trips, $41.37 per trip) · Los Angeles $153,686 (3,580, $42.93) · New York $137,000 (4,836, $28.33) · Chicago $112,709 (3,979, $28.33).

**Prompt 3:** "name a metric and a comparison and a decision and then in one sentence what business decision does the answer inform"
**What Claude did:** Metric: collected revenue per completed trip. Comparison: the four cities, grouped by pickup city. Decision: grow each city through more trips or through more revenue per trip.

**Prompt 4:** "i give you full permission to fix and change anything however i still need you to inform and explain the changes"
**What Claude did:** Rewrote Checkpoint 1 as a doc with a change log that explains every edit (see [`checkpoint1_revised.md`](checkpoint1_revised.md)).

**Prompt 5:** "align with github because part of this presentation will be using github to share our findings"
**What Claude did:** Checked for connected GitHub repos and found none. Asked for the repo to use.

**Prompt 6:** "give me a branching question, the type of analysis ... then give me the outcome variable and its type ... then the tables and the columns that are needed"
**What Claude did:** Checked the per-city drivers read-only (block B07). Houston and LA average about 22 km per trip, while New York and Chicago average about 14 km. Proposed Branch 1: does trip distance explain the city gap in revenue per trip? The analysis is a linear regression.

**Prompt 7:** "following the same process come up with another branch question"
**What Claude did:** Checked the payment failure and refund rate by city (block B08). Proposed Branch 2: a chi-square test, payment failure × city.

**Prompt 8:** "another"
**What Claude did:** Checked the cancellation rate by city and by surge vs. no surge (block B09). Proposed Branch 3: city and surge → cancellation (initially a logistic regression).

**Prompt 9:** "which branches are predictive, what is our target variable, what are our predictors, all known before the outcome happens, and what is our model type linear or logistic regression"
**What Claude did:** Sorted the branches into predictive (1 and 3) and descriptive (2, a chi-square). Checked each predictor for leakage. Excluded total_fare, base_fare, duration_mins, completed_at, started_at and payment status.

**Prompt 10:** "you can only pick one model type linear for a number; logistic for yes/no"
**What Claude did:** Picked linear regression, because the central question is about revenue, a number, and the yes/no cancellation effects were small. Branches 2 and 3 became descriptive chi-square checks.

**Prompt 11:** "in 2-3 sentences how does our branches answer the central question"
**What Claude did:** Explained that revenue = trips × revenue per trip: Branch 1 tests revenue per trip, Branch 2 tests revenue lost to failed payments, and Branch 3 tests volume lost to cancellations.

## Session 3 (2026-12-01)
**Prompt 12:** "i am giving you the ability to create as many agents as needed ... a github agent ... an agent that plays devils advocate to question the numbers ... one to help formulate talking points for the final 3-5 min presentation ... one that will work on the python work, and another that will explain what that python does. does this all make sense"
**What Claude did:** Confirmed the five-agent plan and set the order they run in: Python → Explainer + Devil's Advocate → Talking Points → GitHub.

**Prompt 13:** "this is the link to my github https://github.com/connorace67"
**What Claude did:** Noted that this is a profile, not a repository, and asked for a repository to be created.

**Prompt 14:** Pasted the Final Project rubric with the note: "rather than knime we can use github ... i need the final in github"
**What Claude did:** Mapped every rubric criterion to a deliverable. Launched the **Python Agent** and the **Devil's Advocate**, which worked separately without seeing each other's work. Flagged that swapping GitHub in for KNIME should be confirmed with the instructor.

**Prompt 15:** "what description should i put for the repo"
**What Claude did:** Wrote the repository description and topic tags.

**Prompt 16:** "here is the new link https://github.com/connorace67/bus310-rideshare-city-revenue"
**What Claude did:** Connected and cloned the repo. Push access was refused until the Claude GitHub App was installed, and Claude gave the install steps.

**Prompt 17:** "the install should be done"
**What Claude did:** Confirmed push access by pushing a `.gitignore` that keeps the database, and the personal data in it, out of the repo.

**Agent results (no prompt from Connor; reported automatically):**
- **Devil's Advocate:** confirmed every planning number to the cent. Found that every city uses one identical fare formula, so New York and Chicago do *not* charge more per km. Found that the straight-line model curves, and that "distance is known before the trip" needed careful wording. Claude passed these findings to the Python Agent, which added Model C (a distance × surge term), robust standard errors and a fare-formula check.
- **Python Agent:** built the pipeline, 8 charts and 52/52 passing verification checks.
- Claude then launched the **Explainer** and **Talking Points** agents. The Explainer found a small parsing bug (a junk key in results.json) and a hard-coded chart label. Claude fixed both and re-ran the full pipeline. Claude corrected one line of the talking points so it credits all five agents.

**Prompt 18:** "i need you to run through all my data that i have presented to you. i need the queries and code saved, and i need to make sure that our baseline matches. three numbers checked a second way"
**What Claude did:** Saved every planning query to `queries/00_baseline_queries.sql` and wrote `analysis/reconcile_baseline.py`. The script re-runs those queries and compares 25 planning numbers with the final analysis. **All 25 match.** It also checks three headline numbers a second way by pulling raw rows and adding them up in Python loops instead of SQL:
- Houston revenue: $183,343.31
- Model A Houston coefficient: $13.0422
- Payment chi-square: χ² = 1.9348

All three match. It also compares the database with the course reference sheet: riders (1,600 vs. 1,700) and reviews (15,136 vs. ~12,000) differ, so the database values are used. Output: `data/baseline_reconciliation.md`.

**GitHub Agent result (reported automatically):** Copied the checked files into the repository and wrote a README organized around the rubric. Re-ran all three scripts from the repository root: every one exited 0 and the outputs came out identical. Confirmed that no database file or personal data is in the repository. Pushed five commits to `main`. The lead Claude session then confirmed that GitHub's copy matches the local commit.

**Prompt 19:** "we are allowed"
**What Claude did:** Recorded that the instructor approved GitHub + Python in place of KNIME, and added that note to the README's pipeline section.

**Prompt 20:** "yeah lets do both" (a slide deck and presenting from the GitHub repo)
**What Claude did:** Built a 12-slide deck from the talking-points slide outline. It uses the analysis charts, carries the speaker script in each slide's notes, and includes no new numbers. Previewed the densest slides to check that everything fits. Added a Presentation section near the top of the README that links the deck and the speaker script.

**Prompt 21:** "i have just forked over my teachers repository and that is sort of a template, using the github agent i would like you check over that and mine and make sure that our work flows well"
**What Claude did:** Connected and cloned the fork (`bju-bus-310-template-repo`). Checked the instructor's AGENTS.md baseline on both databases: 16,827 completed trips, mean fare $35.93, SD $26.44. **Matches exactly**, and the two database files are byte-identical. Launched the **GitHub Agent** in review-only mode to compare the template with this project. It found that the analysis runs cleanly on the template's setup (52/52, identical results). The gaps it found: no Streamlit dashboard (`app.py`), folder names (`queries/`, `data/`), a hard-coded database path, the baseline and rows-dropped reporting, the `AI_DISCLOSURE.md` format, and the README header. It recommended moving this project into the fork.

**Prompt 22:** "i am now giving you access to my VS code application"
**What Claude did:** Explained that VS Code access is click-only for code editors, so Claude can't push from it, and asked for GitHub App access to the fork instead. Launched the **GitHub Agent** (prompt saved word for word in `docs/agent_prompts.md`, section 5b) to integrate the project into the fork `bju-bus-310-template-repo`: merged the project with its full commit history; renamed `sql/` → `queries/` and `output/` → `data/`; made every script default to the repo-root `rideshare.db` (still read-only); added the **instructor baseline check** that runs first (16,827 completed trips, mean fare $35.93, SD $26.44, all PASS, plus the billed $604,589.92 → collected $586,737.58 bridge); added **row-flow reporting** (n before → n after, rows dropped, for every filter and join, saved to `data/row_flow.csv`); built the **Streamlit dashboard** (`app.py`, reads only `data/`); and filled in `AI_DISCLOSURE.md` and `AGENTS.md`. Every pre-existing number and CSV came out identical; verify 52/52 PASS; reconciliation all match.

**Prompt 23:** "ok i gave you access"
**What Claude did:** Confirmed push access to the fork, re-ran the checks (52/52, baseline matches), fetched missing history and pushed the integrated project to the fork's `main`.

## Session 4 (2026-12-08)
**Prompt 24:** "ok lets begin the process of wrapping this project up, we need to begin creating a powerpoint including all of our data tables and charts, make this editable put into ppt format, i want you to give us the information that we are going to share as talking points for a 3-5 min presentation. the type of people we are presenting to are executives who want outcomes and decisions not model details, a data leader who wants rigor how we reached our answer, and a partner one who wants tactical next steps"
**What Claude did:** Reproduced the instructor baseline first, as AGENTS.md requires: all checks match. Built `presentation/BUS310_Final_Presentation.pptx` with `presentation/build_deck.js` (pptxgenjs). It has 9 presentation slides plus an 11-slide appendix. Every chart and table is native PowerPoint and editable, with values read directly from `data/`. The two diagnostic charts that need the per-trip test predictions (A6 predicted vs actual, A8 residuals) use the analysis's own PNGs. The deck covers every data table in `data/`. Speaker notes carry the script on every slide, tagged by audience. Wrote `presentation/talking_points.md` with a run of show, a script by slide, and Q&A organized by audience (executives: decisions; data leader: rigor; partner: a 90-day plan). Computed two new figures from existing outputs: collected revenue per active driver (collected revenue ÷ active drivers) and the share of trips under 10 km by city. The file passed validation and every slide was rendered and checked visually. Owners in the 90-day plan are suggested roles, to be confirmed.

**Prompt 25:** "ok we want this to be able to present in about 5 min"
**What Claude did:** Counted the script: 679 words, about 4:50 at 140 words a minute. The old per-slide timings undercounted (slide 6 had 107 words in 30 seconds). Re-timed every slide to a 5:00 run of show, in both `presentation/talking_points.md` and the deck's speaker notes. Added a pacing section with checkpoints, cuts to make if running long, a line to add if running short, and what never to cut. Rebuilt and revalidated the PowerPoint. No content or numbers changed.

**Prompt 26:** "ok but the slides have 21 pages"
**What Claude did:** Split the deck in two. `presentation/BUS310_Final_Presentation.pptx` now holds only the 9 slides presented in 5 minutes. `presentation/BUS310_Appendix_Data_Tables.pptx` holds the 12 backup slides with every data table and chart. `build_deck.js` takes a `main` or `appendix` argument. Both files pass validation. No content or numbers changed. Updated the README and the talking points to point to both files.

## Session 5 (2026-12-10)
**Prompt 27:** (attached the instructor's final-check form) "make sure everything fits this critera"
**What Claude did:** Checked the deck, repo and disclosure against all 21 items and changed the 5-minute deck to match:
- Added a slide that sets out the central question and the three branches, each with its method, finding and how it changed the answer.
- Reworded the recommendation as two 60-day pilots measured against control zones ("test first, don't roll out").
- Added an explicit Assumptions box on the rigor slide.
- Rewrote every slide title as a finding.
- Replaced legends with direct labels and kept every bar chart starting at zero.
- Recolored so grey is context and orange marks only the data that proves each title.
- Rounded falsely precise figures.

Re-checked the hard-coded figures in the slides and notes against `data/results.json` and fixed two mismatches: an RMSE note said $8.34 instead of $8.33, and one total was rounded to $70,634 in one place and $70,635 in another. The deck is now 10 slides. Re-timed the script to 4:55 and rewrote `presentation/talking_points.md`. Added `presentation/final_checklist.md`, listing each item's status and where to see it, and updated `AI_DISCLOSURE.md` to cover the presentation files. Items only Connor can do (submitting, rehearsing, the reflection paper) are marked as his.

**Prompt 28:** "make this less about throwing in a ton of words and something that anyone can see and know exactly what were trying to convey"
**What Claude did:** Redesigned the 10 presented slides around one idea each: a title stating the finding, one chart or big number proving it, and almost no body text. Specific changes:
- **Answer slide:** three big numbers ($183K, 74%, 22 vs 14 km) and a single line, "Recommendation: pilot first, don't roll out".
- **Branches:** three simple cards ("Explains 90%", "No difference", "No difference").
- **One chart per slide:** the gap chart alone, average trip length beside a big "0 price differences", and an R² ladder (7% → 81% → 90%) in place of the coefficient chart.
- **Next steps:** two pilot cards in place of the 90-day table.
- **Stewardship:** short phrases.

Moved everything taken off the slides to four new appendix slides: A12 revenue by city, A13 $ per trip by distance band, A14 coefficients by model, A15 the 90-day plan and driver value. The appendix is now 16 slides. The full script stays in the speaker notes. Previewed the slides and fixed text that wrapped or overlapped. Both files pass validation. No numbers changed.

**Prompt 29:** (attached the BUS 310 Presentation Prep Guide and the judging rubric, with no added text)
**What Claude did:** Took the attachments as a request to align the presentation with both documents. Restructured the deck to the guide's order: hook and question, data, method, key output, assumptions, interpretation, recommendation, limits. It is now 12 slides. Additions:
- **Slide 1:** the decision-maker and the decision.
- **Data slide:** the source, one row = one completed trip, 20,000 → 16,827, and 0 rows lost in joins.
- **Uncertainty on the model slide:** +$1.69 per km (95% CI $1.67–$1.70); Houston vs Chicago for the same trip −$0.17 (95% CI −$0.54 to +$0.20); about an $8 typical miss on unseen trips.
- **Assumptions table:** assumption → how checked → result for data quality, linearity, equal spread, collinearity, normality and chi-square expected counts. The VIF, curvature and zone-type evidence comes from the Devil's Advocate report.
- **Pilots:** each names who acts and which slides back it.
- **Limits slide:** profit, cause, and a possible confounder.
- **Stewardship:** adds the course verse, 1 Kings 3:9.
- **Charts:** every chart has a title, axis units and the time window.

Trimmed the speaker notes to about 640 words (about 4:50). Rewrote `presentation/talking_points.md`: titles-only story, 3- and 5-minute versions, assumption sentences, plain-language interpretations, the what → so what → now what ladder, and answers to every judge question. Filled in the guide's notes template (`presentation/presentation_notes.md`). Both decks pass validation, and every slide was rendered and checked.
