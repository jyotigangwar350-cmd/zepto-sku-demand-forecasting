# AI Log

I used an AI assistant as a mentor during this project. The assistant explained concepts step by step, helped write code and SQL, and helped draft documents. I ran every command myself in Colab, checked every output against the brief, and corrected mistakes before moving to the next step. The supplied files `generate_data.py` and `run_sql.py` were used unchanged.

## Part A

- **A1:** AI helped write `clean_data.py` rule by rule and explain each rule. I ran each rule and verified: 30,374 to 30,324 rows, distinct SKUs 96 to 33, blank units 254.
- **A2:** AI helped write `sql/01_weekly_demand.sql`. I ran it with `run_sql.py` and verified `weekly_demand.csv` has 4,332 rows, weeks 1-144, 33 SKUs.
- **A3:** AI helped draft the data-quality log. I wrote it in README only after checking the counts from the clean file.

## Part B

- **B1:** AI helped write `forecast.py` (baseline, festive multipliers, make_forecast). I tested SKU001 baseline and origin 144 forecast before accepting it.
- **B2:** AI helped run the origin 144 forecast. I verified 120 rows, week 147 Diwali peak, and that SKU031-033 were excluded as cold-start.
- **B3:** AI helped write `sql/02_rank_forecast.sql`. I ran it and matched the 18-row ranking table in README with the SQL output.

## Part C

- **C1:** AI helped write `backtest.py` for origins 94, 113, 134. I verified `backtest.csv` has 360 rows with no missing actuals.
- **C2:** AI helped group MAPE overall, festive/non-festive, and by category. I checked model vs no-uplift numbers before writing the sentences.
- **C3:** AI helped compute e, mu, s and the 1.96 band. I verified the shares (66.94%, 96.94%, 96.67%) and the lower/upper columns in the forecast file.

## Part D

- **D1:** AI helped write the prompt in `ai/prompt_library.md` using the Task/Context/Constraints/Format structure from the brief and the R2-R4 rules.
- **D2:** AI helped audit the draft query. I ran the draft and proof queries myself on the raw data and verified each defect with a number (for example 50 duplicates, 12 rows above 1000, 2,149 unmatched rows) before writing `ai/draft_audit.md`.
- **D3:** AI helped write the reusable prompt-library entry and the Check Before Sending list, mapped to the D2 defects. I verified the placeholders and the 2026-12-22 date.

## Part E

- **E1:** AI helped structure and word the decision memo. I first locked every number from the verified CSVs (forecast totals, band, top 5 SKUs, cold-start INR 4,043,766.49) and kept the memo at 273 words.
- **E2:** AI helped draft the model card. I trimmed it to 250 words, inside the 350-word limit, keeping all required points.
- **E3:** AI helped write `sql/03_cold_start.sql` and the cold-start forecast loop. I verified SKU031-033 with n=2, the 12-row forecast file, and the week 143-144 Navratri reality check.
- **E4:** This log. I wrote it honestly per task after completing each part.
- **E5:** AI helped turn notebook work into standalone scripts (`clean_data.py`, `forecast.py`, `backtest.py`) and write the run order. I reran the full chain in that order and re-verified all totals before submission.

I understand and can explain the submitted code and numbers; no part was submitted unchecked.
