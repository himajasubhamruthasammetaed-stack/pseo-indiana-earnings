# Early-career earnings by college major in Indiana

**Key findings (Indiana, bachelor's graduates, year 5):**
- Field of study explains 75% of the variation in median earnings across college × field cells; college explains 27%.
- Gaps between majors hold within the same college (engineering +27%, computer science +16%, arts −38% vs. business).
- Health majors start high but grow ~15 log points less than business majors by year 5.

![Field premiums at year 5](outputs/figures/fig2_field_premium_within_college.png)

**Question:** How much do early-career earnings differ across college majors, and do those gaps hold up when you compare majors *inside the same college*?

This is a personal research project using public U.S. Census Bureau data. Everything here (tables and figures) is rebuilt from the raw file with one command.

## Data

**Post-Secondary Employment Outcomes (PSEO)**, U.S. Census Bureau, earnings file for Indiana (`data/raw/pseoe_in.csv`, 34,459 rows) and the institution list (`data/raw/pseo_in_institutions.csv`). PSEO links graduates of participating colleges to Census employer records and publishes the 25th, 50th and 75th percentile of annual earnings 1, 5 and 10 years after graduation, by college, degree level and field of study (CIP code).

* Earnings are in **2023 dollars** (CPI-U), per the Census notice for release R2025Q4 (the release this file comes from, according to the notes that came with it).
* Earnings cover graduates with enough labor-force attachment: people earning less than full-time work at the federal minimum wage, or with two or more quarters without earnings, are left out.
* Cells with fewer than 30 graduates are suppressed (status flag 5), and Census adds noise to the earnings distribution before computing percentiles.
* Documentation: https://lehd.ces.census.gov/data/pseo_documentation.html

## What the code does

```
data/raw/pseoe_in.csv ──► clean.py ──► college × field panel ──► analysis.py ──► tables/
data/raw/institutions ─┘   │                                  └► figures.py ──► figures/
                           └─ status flags → missing, IDs stay text, one CIP level at a time
```

| Step | File | What it does |
|---|---|---|
| Load | `src/pseo_in/clean.py` | Reads every column as text, so CIP codes and college IDs keep leading zeros |
| Clean | `clean.py` | Keeps an earnings value only when its status flag is 1 (published). Suppressed cells become missing, never zero |
| Merge | `clean.py` | Adds college names, degree labels and CIP 2020 field titles (`labels.py`) |
| Sample | `clean.py` | Bachelor's degrees, college × 2-digit field, all cohorts pooled. Uses a single CIP level so graduates are never counted twice |
| Model | `src/pseo_in/analysis.py` | Weighted least squares of log median earnings on field (and college) fixed effects, SEs clustered by college |
| Figures | `src/pseo_in/figures.py` | Four PNG figures in `outputs/figures/` |
| Tests | `tests/test_pipeline.py` | Leading zeros, suppressed cells, values match the raw file, one row per cell, regression sanity checks |

### Model

For college *c* and field *f* (bachelor's, cohorts pooled):

log(median earnings<sub>cf</sub>) = α<sub>f</sub> + γ<sub>c</sub> + ε<sub>cf</sub>

weighted by the number of graduates behind the median, with standard errors clustered by college. Business (CIP 52), the largest field, is the base. Fields observed at fewer than 8 colleges are left out. I compare the field effects α<sub>f</sub> with and without the college effects γ<sub>c</sub>: if the gap between two majors mostly reflects *which colleges* offer them, it should shrink once γ<sub>c</sub> is added.

## Results

Sample for year 5: 448 college × field cells, 37 colleges, 22 fields.

**1. Field of study explains most of the variation in early-career earnings.** Field effects alone explain 75% of the (graduate-weighted) variation in year-5 log medians across college × field cells. College effects alone explain 27%, and both together 89%.

**2. The gaps between majors survive within the same college.** Field effects estimated with and without college fixed effects are almost identical (correlation 0.99). Five years out, engineering graduates earn about 27% more than business graduates *at the same college*, computer science about 16% more, and visual and performing arts about 38% less.

![Earnings by field](outputs/figures/fig1_earnings_ladder.png)

(The field-gap figure is at the top of this page.)

**3. Some majors catch up between years 1 and 5.** Business medians grow about 33 log points from year 1 to year 5. Within the same college, health professions grow about 15 points less (they start high), while biological and biomedical sciences grow about 20 points more. One possible reason, which these data can't test, is that many biology graduates are in graduate or professional school during year 1.

![Growth from year 1 to year 5](outputs/figures/fig3_growth_1_to_5.png)

**4. Statewide, year-1 earnings rose for recent cohorts in some fields but not others.** In 2023 dollars, the statewide year-1 median for computer and information sciences rose from $56,363 (2001–2003 graduates) to $69,272 (2019–2021), while psychology stayed between about $32,000 and $35,000.

![Year-1 earnings by cohort](outputs/figures/fig4_cohort_trend.png)

All numbers come from `outputs/tables/` (`model_stats.json`, `field_premiums_y5.csv`, `growth_1_to_5.csv`, `state_cohort_trend.csv`).

## Limitations

* **Descriptive, not causal.** Students choose majors. These gaps mix the value of a major with who chooses it, so they are not the effect of switching majors.
* **Coverage.** Only Indiana colleges that take part in PSEO, and only graduates with enough earnings to be counted. Graduates still in school or working part-time drop out, which matters most at year 1.
* **Suppression.** Programs with fewer than 30 graduates are not published, so small programs and small colleges are under-represented. Ten-year earnings are almost entirely suppressed in the pooled file, so this project uses years 1 and 5.
* **Aggregation.** Results are at the 2-digit field level. Majors inside one field (e.g. nursing vs. health administration) can differ a lot.
* **Noise.** Census adds noise to protect privacy, which mostly affects small cells.
* **Pooled cohorts.** The main sample pools graduates from 2001 to 2021, so it mixes labor markets.

## Run it

```bash
pip install -r requirements.txt
pytest -q          # 8 tests
python run_all.py  # rebuilds outputs/tables and outputs/figures
```

## Next steps

* Repeat the analysis at the 4-digit major level within the largest fields.
* Add college characteristics (public vs. private, selectivity) from IPEDS to explain the college effects.
* Use the cohort rows to test whether field gaps widened after the 2008 recession.
* Bring in the PSEO flows file to study where graduates work, including the share who stay in Indiana.

## Source

U.S. Census Bureau, Post-Secondary Employment Outcomes (PSEO), release R2025Q4, Indiana earnings file. CIP titles: NCES Classification of Instructional Programs (CIP 2020).
