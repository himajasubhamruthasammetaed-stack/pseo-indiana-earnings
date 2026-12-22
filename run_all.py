"""Reproduce every table and figure: python run_all.py"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from pseo_in import analysis, figures  # noqa: E402
from pseo_in.clean import build_clean, college_field_panel, state_cohort_trend  # noqa: E402

TABLES = ROOT / "outputs" / "tables"
FIGS = ROOT / "outputs" / "figures"


def main() -> dict:
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)

    clean = build_clean()
    panel = college_field_panel(clean)
    panel.to_csv(TABLES / "college_field_panel.csv", index=False)

    summary = analysis.field_summary(panel)
    summary.to_csv(TABLES / "field_summary.csv", index=False)

    prem5, stats5 = analysis.field_premiums(panel, "log_y5", "y5_grads_earn")
    prem1, stats1 = analysis.field_premiums(panel, "log_y1", "y1_grads_earn")
    growth, gstats = analysis.growth_by_field(panel)
    prem5.to_csv(TABLES / "field_premiums_y5.csv", index=False)
    prem1.to_csv(TABLES / "field_premiums_y1.csv", index=False)
    growth.to_csv(TABLES / "growth_1_to_5.csv", index=False)

    trend = state_cohort_trend(clean)
    trend.to_csv(TABLES / "state_cohort_trend.csv", index=False)

    base = "business"
    figures.earnings_ladder(summary, FIGS / "fig1_earnings_ladder.png")
    figures.premium_plot(prem5, FIGS / "fig2_field_premium_within_college.png", base)
    figures.growth_plot(growth, FIGS / "fig3_growth_1_to_5.png", base,
                        gstats["base_field_weighted_growth_log"])
    figures.cohort_trend(trend, ["11", "51", "52", "13", "42"], FIGS / "fig4_cohort_trend.png")

    stats = {"year5": stats5, "year1": stats1, "growth": gstats}
    (TABLES / "model_stats.json").write_text(json.dumps(stats, indent=2, default=float))
    return stats


if __name__ == "__main__":
    print(json.dumps(main(), indent=2, default=float))
