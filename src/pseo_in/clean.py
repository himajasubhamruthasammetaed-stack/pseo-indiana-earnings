"""Load and clean the Census PSEO earnings file for Indiana.

Key rules:
* Every identifier is read as text, so CIP codes and institution IDs keep
  their leading zeros ("01" stays "01").
* An earnings value is kept only when its status flag is 1 (published).
  Suppressed (5) and not-yet-observed (-1) cells become missing, never zero.
* Analysis tables use ONE aggregation level at a time (e.g. 2-digit fields
  only), so graduates are never counted twice across levels.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

from .labels import DEGREE_LEVELS, STATUS_OK, cip2_title

RAW_DIR = Path(__file__).resolve().parents[2] / "data" / "raw"
HORIZONS = (1, 5, 10)


def load_raw(raw_dir: Path = RAW_DIR) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Read the earnings file and the institution list, all columns as strings."""
    earn = pd.read_csv(raw_dir / "pseoe_in.csv", dtype=str)
    inst = pd.read_csv(raw_dir / "pseo_in_institutions.csv", dtype=str, encoding="utf-8-sig")
    return earn, inst


def mask_unpublished(earn: pd.DataFrame) -> pd.DataFrame:
    """Convert earnings and counts to numbers, blanking anything not flagged as published."""
    out = earn.copy()
    for h in HORIZONS:
        ok_earn = out[f"status_y{h}_earnings"] == STATUS_OK
        ok_n = out[f"status_y{h}_grads_earn"] == STATUS_OK
        for p in ("p25", "p50", "p75"):
            col = f"y{h}_{p}_earnings"
            out[col] = pd.to_numeric(out[col], errors="coerce").where(ok_earn)
        col = f"y{h}_grads_earn"
        out[col] = pd.to_numeric(out[col], errors="coerce").where(ok_n)
        out[f"avail_y{h}"] = ok_earn & out[f"y{h}_p50_earnings"].notna()
    return out


def add_labels(earn: pd.DataFrame, inst: pd.DataFrame) -> pd.DataFrame:
    """Merge institution names and add degree and field labels."""
    names = inst[["institution", "label"]].rename(columns={"label": "institution_name"})
    out = earn.merge(names, on="institution", how="left", validate="many_to_one")
    state_rows = out["inst_level"] == "S"
    out.loc[state_rows, "institution_name"] = "Indiana (all institutions)"
    out["degree"] = out["degree_level"].map(DEGREE_LEVELS)
    out["field"] = np.where(out["cip_level"] == "2", out["cipcode"].map(cip2_title), None)
    return out


def build_clean(raw_dir: Path = RAW_DIR) -> pd.DataFrame:
    earn, inst = load_raw(raw_dir)
    return add_labels(mask_unpublished(earn), inst)


def college_field_panel(clean: pd.DataFrame, degree_level: str = "05") -> pd.DataFrame:
    """One row per college x 2-digit field, pooled cohorts, for one degree level.

    Adds log earnings and the 1-to-5-year log growth where both are published.
    """
    sel = (
        (clean["inst_level"] == "I")
        & (clean["degree_level"] == degree_level)
        & (clean["cip_level"] == "2")
        & (clean["grad_cohort"] == "0000")
    )
    keep = [
        "institution", "institution_name", "cipcode", "field",
        "y1_p25_earnings", "y1_p50_earnings", "y1_p75_earnings", "y1_grads_earn", "avail_y1",
        "y5_p25_earnings", "y5_p50_earnings", "y5_p75_earnings", "y5_grads_earn", "avail_y5",
    ]
    panel = clean.loc[sel, keep].copy()
    if panel.duplicated(["institution", "cipcode"]).any():
        raise ValueError("Expected one row per college x field in the pooled snapshot")
    panel["log_y1"] = np.log(panel["y1_p50_earnings"])
    panel["log_y5"] = np.log(panel["y5_p50_earnings"])
    panel["growth_1_5"] = panel["log_y5"] - panel["log_y1"]
    return panel.reset_index(drop=True)


def state_cohort_trend(clean: pd.DataFrame, degree_level: str = "05") -> pd.DataFrame:
    """Statewide median earnings by graduation cohort and 2-digit field."""
    sel = (
        (clean["inst_level"] == "S")
        & (clean["degree_level"] == degree_level)
        & (clean["cip_level"] == "2")
        & (clean["grad_cohort"] != "0000")
    )
    cols = ["grad_cohort", "grad_cohort_years", "cipcode", "field",
            "y1_p50_earnings", "y1_grads_earn", "y5_p50_earnings", "y5_grads_earn"]
    out = clean.loc[sel, cols].copy()
    out["cohort_start"] = out["grad_cohort"].astype(int)
    out["cohort_label"] = out.apply(
        lambda r: f"{r.cohort_start}-{r.cohort_start + int(r.grad_cohort_years) - 1}", axis=1
    )
    return out.sort_values(["cipcode", "cohort_start"]).reset_index(drop=True)
