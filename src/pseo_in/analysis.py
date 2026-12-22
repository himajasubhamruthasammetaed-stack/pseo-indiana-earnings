"""Regressions: how much of the earnings gap between majors survives within the same college?

Unit of observation: college x 2-digit field (bachelor's, pooled cohorts).
Outcome: log of median earnings (2023 dollars). Weights: graduates behind the
median. Standard errors are clustered by college.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

BASE_FIELD = "52"  # Business, management and marketing: the largest field
MIN_COLLEGES = 8   # fields need this many colleges with published earnings


def regression_sample(panel: pd.DataFrame, outcome: str, weight: str,
                      min_colleges: int = MIN_COLLEGES) -> pd.DataFrame:
    """Rows with a published outcome, in fields observed at enough colleges."""
    s = panel.dropna(subset=[outcome, weight]).copy()
    counts = s.groupby("cipcode")["institution"].nunique()
    keep = counts[counts >= min_colleges].index
    s = s[s["cipcode"].isin(keep)].copy()
    if BASE_FIELD not in set(s["cipcode"]):
        raise ValueError("Base field missing from the regression sample")
    return s


def _fit(formula: str, data: pd.DataFrame, weight: str):
    return smf.wls(formula, data=data, weights=data[weight]).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(data["institution"])[0]}
    )


def field_premiums(panel: pd.DataFrame, outcome: str = "log_y5",
                   weight: str = "y5_grads_earn") -> tuple[pd.DataFrame, dict]:
    """Field coefficients with and without college fixed effects.

    Returns a table with one row per field and a dict of model fit statistics.
    """
    s = regression_sample(panel, outcome, weight)
    field_term = f"C(cipcode, Treatment('{BASE_FIELD}'))"
    m_field = _fit(f"{outcome} ~ {field_term}", s, weight)
    m_both = _fit(f"{outcome} ~ {field_term} + C(institution)", s, weight)
    m_college = _fit(f"{outcome} ~ C(institution)", s, weight)

    rows = []
    for code, title in s.groupby("cipcode")["field"].first().items():
        if code == BASE_FIELD:
            continue
        term = f"{field_term}[T.{code}]"
        rows.append({
            "cipcode": code,
            "field": title,
            "n_colleges": s.loc[s.cipcode == code, "institution"].nunique(),
            "raw_coef": m_field.params[term],
            "raw_se": m_field.bse[term],
            "within_coef": m_both.params[term],
            "within_se": m_both.bse[term],
        })
    table = pd.DataFrame(rows)
    table["raw_pct"] = 100 * (np.exp(table["raw_coef"]) - 1)
    table["within_pct"] = 100 * (np.exp(table["within_coef"]) - 1)
    table = table.sort_values("within_coef", ascending=False).reset_index(drop=True)

    stats = {
        "outcome": outcome,
        "n_cells": int(len(s)),
        "n_colleges": int(s["institution"].nunique()),
        "n_fields": int(s["cipcode"].nunique()),
        "graduates": int(s[weight].sum()),
        "r2_field_only": m_field.rsquared,
        "r2_college_only": m_college.rsquared,
        "r2_field_and_college": m_both.rsquared,
        # How much do field gaps shrink once we compare majors inside the same college?
        "corr_raw_within": float(np.corrcoef(table["raw_coef"], table["within_coef"])[0, 1]),
        "mean_abs_raw": float(table["raw_coef"].abs().mean()),
        "mean_abs_within": float(table["within_coef"].abs().mean()),
    }
    return table, stats


def growth_by_field(panel: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Do some majors catch up between year 1 and year 5? Within-college comparison."""
    s = regression_sample(panel, "growth_1_5", "y5_grads_earn")
    field_term = f"C(cipcode, Treatment('{BASE_FIELD}'))"
    m = _fit(f"growth_1_5 ~ {field_term} + C(institution)", s, "y5_grads_earn")
    base_growth = np.average(
        s.loc[s.cipcode == BASE_FIELD, "growth_1_5"],
        weights=s.loc[s.cipcode == BASE_FIELD, "y5_grads_earn"],
    )
    rows = []
    for code, title in s.groupby("cipcode")["field"].first().items():
        if code == BASE_FIELD:
            continue
        term = f"{field_term}[T.{code}]"
        rows.append({"cipcode": code, "field": title,
                     "coef": m.params[term], "se": m.bse[term]})
    table = pd.DataFrame(rows).sort_values("coef", ascending=False).reset_index(drop=True)
    stats = {"n_cells": int(len(s)), "n_colleges": int(s["institution"].nunique()),
             "base_field_weighted_growth_log": float(base_growth),
             "r2": m.rsquared}
    return table, stats


def field_summary(panel: pd.DataFrame, min_colleges: int = MIN_COLLEGES) -> pd.DataFrame:
    """Graduate-weighted typical median earnings by field at years 1 and 5."""
    out = []
    for code, g in panel.groupby("cipcode"):
        row = {"cipcode": code, "field": g["field"].iloc[0]}
        for h in (1, 5):
            gg = g.dropna(subset=[f"log_y{h}", f"y{h}_grads_earn"])
            row[f"n_colleges_y{h}"] = gg["institution"].nunique()
            row[f"graduates_y{h}"] = gg[f"y{h}_grads_earn"].sum()
            row[f"typical_median_y{h}"] = (
                float(np.exp(np.average(gg[f"log_y{h}"], weights=gg[f"y{h}_grads_earn"])))
                if len(gg) else np.nan
            )
        out.append(row)
    t = pd.DataFrame(out)
    t = t[t["n_colleges_y5"] >= min_colleges]
    return t.sort_values("typical_median_y5", ascending=False).reset_index(drop=True)
