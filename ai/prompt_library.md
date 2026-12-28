
# Prompt library

## D1. Prompt for the Part B multiplier step (R2, R3 and R4)

Task: Write a Python function festive_multipliers(origin) for forecast.py. It returns the R4 multiplier for each (category, festival_label) pair at the given origin week.

Context:
- weekly_demand: one row per SKU per week. Columns: sku_id TEXT, week_no INTEGER, week_start TEXT as YYYY-MM-DD, is_festive_week INTEGER (0 or 1), festival_label TEXT or NULL when blank, weekly_units REAL, price_inr INTEGER.
- sku_master: sku_id TEXT, sku_name TEXT, category TEXT, launch_date TEXT as YYYY-MM-DD.
- calendar: date TEXT as YYYY-MM-DD, week_start TEXT as YYYY-MM-DD, week_no INTEGER, festival_label TEXT or NULL when blank, is_festive_week INTEGER (0 or 1).

Rules:
1. R2 baseline: For a SKU in week W, baseline is the mean of weekly_units for week_no between W-12 and W-1 inclusive, keeping only is_festive_week = 0 rows. If fewer than 4 such rows exist, the SKU does not qualify for week W. Skip it, do not fill any value.
2. R3 festive ratio: For a festive week W (is_festive_week = 1) of a qualifying SKU, ratio = weekly_units of week W / baseline for week W.
3. R4 multiplier: Group all ratios by category (from sku_master) and festival_label, and take the mean of the SKU-week ratios in each group. Use only rows with week_no <= origin, including inside every baseline window. Nothing after origin may be used.
4. A blank festival_label is NULL. Use is_festive_week = 0 to pick non-festive weeks. Do not use festival_label = ''.

Constraints:
- Use only the columns listed in Context.
- List assumptions instead of guessing. If any needed column or rule is missing, stop and list the question instead of inventing a rule.
- Use the cleaned weekly_demand table, not raw daily sales.
- The multiplier is the mean of ratios, not the ratio of sums.

Format:
1. Python code with the function festive_multipliers(origin) and a docstring.
2. A result table for festive_multipliers(144) with columns category, festival_label, multiplier rounded to 4 decimals, sorted by category then festival_label.
3. A separate Assumptions list at the end.

## D3. Reusable entry - Festive uplift query

Name: Festive uplift query on cleaned weekly table

Use When: When a festival-week uplift by category has to be calculated from a cleaned weekly table where weekly_units is already built correctly.

Inputs:
- {clean_weekly_table}: cleaned weekly table name, example weekly_demand
- {sku_table}: SKU master table name, example sku_master
- {calendar_table}: calendar table name, example calendar
- {festival_label}: target festival label, example Diwali
- {target_week_no}: target week number, verified from the calendar table
- {weeks_before}: number of calendar weeks before the target week to use for the base, example 12
- {origin_week}: last week number allowed in the calculation

Prompt:
Task: For each category, calculate the uplift for {festival_label} in week {target_week_no}. Uplift = units in the target week divided by the average weekly units of the base weeks.
Context: Fill in the table names and column names with types for {clean_weekly_table}, {sku_table} and {calendar_table} before sending. Use only the columns listed in Context.

Rules:
- Verify {target_week_no} from {calendar_table} by {festival_label} and week_start date. Do not assume the week number.
- Base weeks are the {weeks_before} calendar weeks immediately before the target week.
- Keep only base weeks with is_festive_week = 0, and list the eligible weeks.
- Use only rows with week_no <= {origin_week}, including inside base weeks. Nothing after origin may be used.
- Sum clean weekly_units by category and week first, then average the eligible base weeks by category.
- A blank festival_label is NULL, so use the is_festive_week flag and not festival_label = ''.

Constraints:
- Use only the columns listed in Context.
- List assumptions instead of guessing.
- Use the cleaned weekly table, not raw daily sales.

Format:
- One SQL query in a code block.
- A result table with columns category, target_week_units, base_units, uplift, sorted by category.
- A separate Assumptions list at the end.

Check Before Sending:
- [ ] Target week verified from calendar by festival_label and week_start date, not assumed (D2 Defect 1).
- [ ] Base weeks have an is_festive_week = 0 filter, and the eligible week count is listed (D2 Defect 2).
- [ ] Base window checked: start week = target_week_no - weeks_before, end week = target_week_no - 1 (D2 Defect 3).
- [ ] Join check: unmatched sku_id count against sku_master is 0 in the cleaned table (D2 Defect 4).
- [ ] Duplicate check: source table is deduplicated, exact duplicate count is 0 (D2 Defect 5).
- [ ] Entry-error check: values above the project limit are blanked or removed before aggregation, count after cleaning is 0 (D2 Defect 6).
- [ ] Weekly definition check: weekly_units is built as 7 x the average of non-blank daily values, and blank days are not treated as zero sales (D2 Defect 7).
- [ ] Only listed columns used, no week after {origin_week} used, and the Assumptions list is present.

Last Updated: 2026-12-22
