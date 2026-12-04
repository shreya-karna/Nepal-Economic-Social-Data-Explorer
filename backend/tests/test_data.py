import pandas as pd
import pytest

from app import data as d

META = {"x": {"unit": "Rs bn"}}


def frame(rows):
    return pd.DataFrame(rows, columns=["indicator_id", "period", "start_year", "value", "confidence"])


def test_filter_range_and_order():
    _, df, _ = d.load()
    obs, _ = d.observations(df, "cpi", 2021, 2023)
    assert [o["year"] for o in obs] == [2021, 2022, 2023]


def test_start_after_end_rejected():
    _, df, _ = d.load()
    with pytest.raises(d.DataError):
        d.observations(df, "cpi", 2025, 2020)


def test_duplicates_rejected():
    df = frame([("x", "2020", 2020, 1, "verified"), ("x", "2020", 2020, 2, "verified")])
    with pytest.raises(d.DataError):
        d.validate(df, META)


def test_missing_column_rejected():
    with pytest.raises(d.DataError):
        d.validate(pd.DataFrame({"indicator_id": ["x"]}), META)


def test_missing_value_is_not_zero():
    df = d.validate(frame([("x", "2020", 2020, None, "verified"), ("x", "2021", 2021, 5, "verified")]), META)
    obs, n_missing = d.observations(df, "x")
    assert n_missing == 1 and [o["value"] for o in obs] == [5.0]


def test_summary_zero_denominator():
    obs = [
        {"period": "a", "year": 2020, "value": 0.0, "confidence": "verified"},
        {"period": "b", "year": 2021, "value": 5.0, "confidence": "verified"},
    ]
    summary = d.summarize(obs, "Rs bn")
    assert summary["change_pct"] is None and summary["cagr_pct"] is None
    assert summary["change_abs"] == 5.0


def test_cagr():
    obs = [
        {"period": "a", "year": 2020, "value": 100.0, "confidence": "verified"},
        {"period": "b", "year": 2022, "value": 121.0, "confidence": "verified"},
    ]
    assert d.summarize(obs, "Rs bn")["cagr_pct"] == 10.0


def test_single_observation_keeps_confidence_flags():
    observation = {"period": "a", "year": 2020, "value": 1.0, "confidence": "approximate"}
    summary = d.summarize([observation], "%")
    assert summary == {"n": 1, "has_approximate": True, "has_derived": False}


def test_derived_values_are_not_labelled_approximate():
    obs = [
        {"period": "a", "year": 2020, "value": 100.0, "confidence": "derived"},
        {"period": "b", "year": 2021, "value": 110.0, "confidence": "verified"},
    ]
    summary = d.summarize(obs, "Rs bn")
    assert summary["has_derived"] is True
    assert summary["has_approximate"] is False


def test_unknown_confidence_rejected():
    df = frame([("x", "2020", 2020, 1, "guess")])
    with pytest.raises(d.DataError):
        d.validate(df, META)
