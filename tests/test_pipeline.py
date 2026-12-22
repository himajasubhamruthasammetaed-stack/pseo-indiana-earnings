import numpy as np
import pandas as pd
import pytest

from pseo_in import analysis
from pseo_in.clean import build_clean, college_field_panel, load_raw, state_cohort_trend


@pytest.fixture(scope="module")
def clean():
    return build_clean()


@pytest.fixture(scope="module")
def panel(clean):
    return college_field_panel(clean)


def test_codes_keep_leading_zeros(clean):
    assert "01" in set(clean["cipcode"])
    assert clean.loc[clean.inst_level == "I", "institution"].str.len().eq(8).all()


def test_unpublished_cells_are_missing_not_zero(clean):
    raw, _ = load_raw()
    suppressed = raw["status_y5_earnings"] != "1"
    assert clean.loc[suppressed.values, "y5_p50_earnings"].isna().all()
    assert (clean["y5_p50_earnings"].dropna() > 0).all()


def test_published_values_match_raw_file(clean):
    raw, _ = load_raw()
    ok = raw["status_y1_earnings"] == "1"
    expected = pd.to_numeric(raw.loc[ok, "y1_p50_earnings"])
    assert np.allclose(clean.loc[ok.values, "y1_p50_earnings"], expected)


def test_every_institution_gets_a_name(clean):
    assert clean["institution_name"].notna().all()


def test_panel_is_one_level_one_row_per_cell(panel):
    assert not panel.duplicated(["institution", "cipcode"]).any()
    assert panel["cipcode"].str.len().eq(2).all()


def test_growth_only_where_both_years_published(panel):
    both = panel["log_y1"].notna() & panel["log_y5"].notna()
    assert panel.loc[~both, "growth_1_5"].isna().all()
    assert panel.loc[both, "growth_1_5"].notna().all()


def test_regression_sample_and_signs(panel):
    table, stats = analysis.field_premiums(panel)
    assert analysis.BASE_FIELD not in set(table["cipcode"])
    assert stats["n_fields"] >= 10 and stats["n_colleges"] >= 20
    assert (table["n_colleges"] >= analysis.MIN_COLLEGES).all()
    eng = table.set_index("cipcode").loc["14"]
    assert eng["within_coef"] > 0  # engineering out-earns business within colleges
    assert 0 < stats["r2_field_only"] <= stats["r2_field_and_college"] <= 1


def test_state_trend_cohort_labels(clean):
    trend = state_cohort_trend(clean)
    assert trend["cohort_label"].str.match(r"^\d{4}-\d{4}$").all()
    assert trend["grad_cohort"].ne("0000").all()
