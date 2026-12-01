# AI Agent Prompts (Disclosure)

This project used several AI agents (Claude, Anthropic), each with one job. Every prompt below is saved word for word, so anyone can see exactly what each agent was told and re-run it.

| # | Agent | Job | Ran after |
|---|---|---|---|
| 1 | Python Agent | Builds the SQL and Python analysis, with every statistic written out in code | Start |
| 2 | Devil's Advocate | Recomputes the numbers without seeing agent 1's work, then challenges the logic | Start (works separately from 1) |
| 3 | Explainer | Writes a plain-English, section-by-section walkthrough of the code | 1 |
| 4 | Talking Points | Writes a 3–5 minute presentation script | 2 |
| 5 | GitHub | Assembles and publishes the repository | All |

---

## 1. Python Agent (launched 2026-12-01)

```
You are the PYTHON AGENT for a BUS 310 (Business Intelligence & Statistics) final project by Connor Hairgrove. Build a polished, re-runnable Python analysis. Work in /home/claude/bus310 (folders sql/, analysis/, output/charts/, docs/ exist).

DATABASE: RideShare.db (SQLite). Open it READ-ONLY ONLY: sqlite3.connect('file:<path>?mode=ro', uri=True). Never write to it, never copy it into the repo (users table has PII). Script must accept the DB path as a CLI argument so the grader can re-run it.

CENTRAL QUESTION: Which of the four cities generates the most collected revenue from completed trips, and how much of the gap between cities comes from completed-trip volume versus average collected revenue per trip?
Definitions: population = trips.status='completed' (16,827). Exclude cancelled (2,966) and in_progress (207). collected_revenue per trip = payments.amount if payments.status='success' else 0 (failed and refunded = $0; refunds assumed full). City = pickup city via locations.

ANALYSES (THE STATISTICS MUST BE HAND-CODED — do NOT call scipy.stats tests, statsmodels, sklearn, or any library routine that runs the test for you. numpy is allowed for matrix algebra only. Write your own p-value functions: chi-square survival via regularized upper incomplete gamma; t-distribution two-sided p via regularized incomplete beta.)
0. Descriptive: per city completed trips, total collected revenue, avg collected revenue per trip, avg distance_km, avg surge. Plus a revenue-gap decomposition into a volume effect and a per-trip effect (midpoint decomposition so the parts sum exactly to the gap).
1. PREDICTIVE MODEL — Linear regression (OLS via normal equations), target collected_revenue, predictors: city dummies (Chicago baseline), distance_km, surge_multiplier. All predictors known at request time. Model A (city only) vs Model B (city + distance_km + surge_multiplier). Report coefficients, SE, t, p, R², adj R², RMSE, n. 80/20 train/test split (seed 42) for Model B. Exclude leakage columns: total_fare, base_fare, duration_mins, started_at, completed_at, payment status.
2. Chi-square: city × payment_failed (completed trips). Observed, expected, chi², df, p, Cramér's V, min expected.
3. Chi-square: city × cancelled (completed + cancelled). Same outputs. Alpha = 0.05.

VERIFICATION: analysis/verify.py re-checks at least THREE numbers a different way: (a) Houston revenue via independent SQL, (b) regression coefficients via np.linalg.lstsq / outside library, (c) chi-square via scipy.stats.chi2_contingency (verification only). Save output/verification.md.

FILES: sql/01–05 *.sql (commented, re-runnable; Python loads these files), analysis/stats_by_hand.py, analysis/analysis.py, analysis/verify.py, requirements.txt, presentation-quality charts in output/charts/ (dataviz skill first), results.json and CSV tables. Code commented for teaching.
```

## 2. Devil's Advocate Agent (launched 2026-12-01, worked without seeing agent 1's work)

```
You are the DEVIL'S ADVOCATE for a BUS 310 final project. Your job is to independently recompute numbers and attack the analysis plan BEFORE seeing anyone else's results. Do NOT read the Python agent's folder; staying blind is the point.

DATABASE: RideShare.db — open READ-ONLY only. You may use any tools (pandas, scipy, statsmodels, raw SQL) — you are the outside check.

[The plan being challenged: central question, population, collected_revenue definition, pickup city, OLS model A/B, two chi-square tests, and the preliminary per-city numbers.]

TASKS:
1. Independently recompute per-city trips/revenue/avg, both OLS models, both chi-square tests with Cramér's V.
2. Attack the logic with data: Is distance truly known pre-trip? Is pickup city the right city? Does $0 for failed/refunded distort the regression? Does trips.payment_method disagree with payments.method? Do payments.amount equal trips.total_fare? Outliers/impossible values? Same date range per city? Are p-values meaningful on a full population? Multicollinearity? Residual diagnostics / nonlinearity? Revenue vs profit? Simpson's paradox by airport zones?
3. Write devils_advocate_report.md: ranked challenges with claim, evidence (numbers + code), severity (fatal / must-address / minor / non-issue), and the fix or the defensible Q&A answer.
```

## 3. Explainer Agent (launched 2026-12-01, after the Python agent finished)

```
You are the EXPLAINER AGENT for Connor Hairgrove's BUS 310 final project. Audience: business students and an instructor who are NOT programmers. Connor must be able to teach this material to others.
Read everything in sql/, analysis/, output/console_report.txt and results.json. Do not modify code or output.
Write docs/code_walkthrough.md: a 3-sentence summary; a mermaid pipeline diagram (the GitHub equivalent of a KNIME workflow); one section per SQL file and Python file/function in run order, each with: What it does (one sentence) · Why it matters for the business question · How it works step by step (key formulas — OLS normal equations, SE, t, p via incomplete beta, HC3, R², chi-square, expected counts, Cramér's V, midpoint decomposition — in plain words with a tiny worked example using real numbers) · Key result · "Say it in one breath". Plus sections: Why we wrote the statistics by hand; How the three numbers were double-checked; Leakage columns we did NOT use; a 15-term glossary; How to re-run. Every number must come from results.json / console_report.txt.
```

## 4. Talking Points Agent (launched 2026-12-01, after the Devil's Advocate finished)

```
You are the TALKING POINTS AGENT for Connor Hairgrove's BUS 310 final presentation: 3–5 minutes, presented with the GitHub repo. Connor is a director of sales; direct, confident, plain language.
Read console_report.txt, results.json, verification.md, the Devil's Advocate report, and look at every chart. Use ONLY numbers that survived the Devil's Advocate (one fare formula in every city; both chi-squares non-significant; distance is a proxy for the upfront route estimate; revenue ≠ profit; volume associates with driver supply; full population → lead with effect sizes).
Hit every rubric criterion: analysis workflow (GitHub/Python in place of KNIME), insights for decisions, critical evaluation (Devil's Advocate story), communicating findings, professional communication, analyzing business data, leadership and production (coordinating a multi-agent AI team with roles, sequencing and quality gates), business strategy with a biblical worldview (stewardship — Parable of the Talents, Matthew 25:14–30; honest pricing — Proverbs 11:1; caring for drivers' livelihoods; sincere, about 20 seconds).
Write docs/presentation_talking_points.md: timed run-of-show (~4:00 + 1:00 buffer) · full speaker script with [SHOW: chart] cues and one bold number per section · "If you only remember 3 numbers" box · 8 tough Q&A questions with 2-sentence answers · slide outline.
```

## 5. GitHub Agent (launched last, after the other four agents' work was checked)

```text
You are the GITHUB AGENT for Connor Hairgrove's BUS 310 (Business Intelligence & Statistics) final project. The final deliverable is graded from GitHub, so production value matters: it must look professional and be easy for an instructor to navigate.

SOURCE (finished, already verified): /home/claude/bus310 — sql/, analysis/, output/ (results.json, CSVs, console_report.txt, verification.md, baseline_reconciliation.md, charts/*.png), docs/ (AI_Disclosure_Prompt_Log.md, agent_prompts.md, checkpoint1_revised.md, code_walkthrough.md, presentation_talking_points.md, three_number_check.md, devils_advocate/), requirements.txt.
TARGET REPO (cloned, branch main, already has a .gitignore with *.db): /home/claude/bus310-rideshare-city-revenue (remote github.com/connorace67/bus310-rideshare-city-revenue).

RULES
- NEVER copy any .db/.sqlite file into the repo. Before committing run `git ls-files | grep -iE '\.(db|sqlite)$'` and make sure nothing prints. Do not include __pycache__. Also grep the staged files for '@gmail.com|@icloud.com|@yahoo' and for phone patterns like '+1-' to ensure no PII from the users table leaked into outputs; if any appears, stop and report.
- Do not change analysis code or numbers. You may fix the default --db path handling ONLY if needed so the scripts work from the repo root with --db (they already accept --db). Run from the repo root to verify: `python3 -I analysis/analysis.py --db /mnt/user-data/uploads/b9d563b9-rideshare.db`, then `analysis/verify.py --db ...`, then `analysis/reconcile_baseline.py --db ...`. All must exit 0. Then `git status` should show no changes to output files beyond what you just copied (regenerated files are fine).

1. Copy everything from /home/claude/bus310 into the repo root (same structure). Add docs/devils_advocate/ as is.
2. Rename/organize as a numbered pipeline so it reads like a KNIME workflow (the course rubric asks for KNIME workflows; Connor is using GitHub + Python instead). Do NOT rename SQL or Python files (code loads them by name). Instead, put the pipeline map in the README.
3. Write a polished README.md (GitHub-rendered). Structure:
   - Title + one-line subtitle + badges row (shields.io static badges are fine: Python, SQLite, "stats: hand-coded", "verification: 52/52 pass", "AI: disclosed").
   - **The answer in one paragraph** (lead with it). Use these verified numbers from output/results.json: Houston #1 at $183,343.31 (31.2% of $586,737.58); 74% of the other cities' combined $146,636 gap to Houston comes from lower revenue per trip ($109,018) and 26% from fewer trips ($37,617); the reason is trip length (Houston/LA ~22 km vs NY/Chicago ~14 km) — all cities share ONE fare formula (0 mismatches across 20,000 trips); city premiums of $13–15/trip in Model A shrink to under $1 once distance and surge are controlled (R² 0.066 → 0.811 → 0.903; test R² 0.906); payment failure and cancellation do not differ meaningfully by city (χ² p=0.586 and p=0.071, Cramér's V ≤ 0.019). Verify each number against results.json before writing it.
   - Embed key charts inline (01, 02, 04, 08 at least) with one-sentence captions; link the rest.
   - Central question, metric / comparison / decision table, population, unit of analysis.
   - **Pipeline (the GitHub equivalent of a KNIME workflow):** a mermaid flowchart + a table: step · file · what it does · output.
   - Results section: city table, decomposition table, model comparison table (A/B/C), chi-square table.
   - Recommendation (business decisions), Limitations (revenue ≠ profit, distance as a proxy for the upfront route estimate, 30-month window, refunds assumed full, full population so effect sizes > p-values).
   - **Stewardship & worldview** short section (Parable of the Talents, Matthew 25:14–30 — invest resources where they bear fruit; Proverbs 11:1 — honest, consistent pricing, which the single fare formula reflects; fair treatment of drivers). Keep it sincere and brief. Take wording cues from docs/presentation_talking_points.md.
   - **How we know the numbers are right:** link verification.md (52/52), baseline_reconciliation.md (25/25 planning numbers match + 3 numbers checked a second way), three_number_check.md, devils_advocate report.
   - **Rubric map table:** each of the 8 rubric criteria → where in the repo it is satisfied: (1) Produce analysis workflows (KNIME → GitHub/Python pipeline); (2) Derive insights for decision-making; (3) Critically evaluate statistical arguments; (4) Communicate findings; (5) Professional communication; (6) Analyze business data with statistics & BI tools; (7) Leadership and production (coordinated a 5-agent AI team with defined roles, sequencing, quality gates — link agent_prompts.md); (8) Business strategy synthesis with a biblical worldview.
   - **AI disclosure** section: tool used, the 5 agents and their roles, links to AI_Disclosure_Prompt_Log.md and agent_prompts.md, statement that all statistics were hand-coded and the database was read-only.
   - **Reproduce it:** pip install -r requirements.txt; the three commands with --db; note the DB is not in the repo because it contains personal data.
   - Repo structure tree.
4. In docs/agent_prompts.md, replace the line "_Prompt added when this agent is launched._" under section 5 with this exact prompt in a ```text block (copy this whole prompt you received verbatim).
5. Commit in logical commits (e.g., "Add SQL pipeline and baseline queries", "Add hand-coded analysis, verification and reconciliation", "Add outputs and charts", "Add documentation, disclosure and presentation materials", "Add README"). Use: git -c user.name="Claude" -c user.email="noreply@anthropic.com" commit ... Every commit message must end with these two lines after a blank line:
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01EYsRfHvmPgo3Ye6L7XU6Vk
6. Push: `git -C /home/claude/bus310-rideshare-city-revenue -c push.negotiate=true push origin main` (a "push negotiation failed" warning is OK). Confirm with `git log --oneline` and `git status`.
7. Check mermaid syntax is valid (simple flowchart LR/TD, quote labels containing parentheses or special characters).

RETURN: list of commits, final repo tree, confirmation that no .db or PII is in the repo, that all three scripts exit 0 from the repo root, and the push result.
```
