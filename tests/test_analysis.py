import pandas as pd

from src.analysis import (
    calculate_population_growth, compare_municipalities, correlation,
    get_municipality_history, get_population_rankings, merge_datasets,
)


def sample_data():
    return pd.DataFrame({
        "Municipality": ["Alpha", "Alpha", "Beta", "Beta", "Gamma", "Gamma"],
        "Municipality_Code": ["KU001", "KU001", "KU002", "KU002", "KU003", "KU003"],
        "Year": [2020, 2021] * 3,
        "Population": [1000, 1100, 2000, 1800, 500, 600],
    })


def test_growth():
    growth = calculate_population_growth(sample_data(), 2020, 2021)
    alpha = growth[growth["Municipality"] == "Alpha"].iloc[0]
    assert alpha["Population_Change"] == 100
    assert alpha["Growth_Percentage"] == 10.0
    assert alpha["Annual_Growth_Percentage"] == 10.0
    assert growth.iloc[0]["Municipality"] == "Gamma"   # +20 %, fastest
    assert growth.iloc[-1]["Municipality"] == "Beta"   # -10 %, slowest


def test_rankings():
    ranked = get_population_rankings(sample_data(), year=2021, top_n=2)
    assert list(ranked["Municipality"]) == ["Beta", "Alpha"]
    assert list(ranked["Rank"]) == [1, 2]


def test_history():
    history = get_municipality_history(sample_data(), "KU003")
    assert list(history["Population"]) == [500, 600]


def test_compare():
    result = compare_municipalities(sample_data(), ["KU001", "KU002"], 2020, 2021)
    assert set(result["Municipality"]) == {"Alpha", "Beta"}


def test_merge_and_correlation():
    unemployment = pd.DataFrame({
        "Municipality_Code": ["KU001", "KU002", "KU003"],
        "Year": [2021] * 3,
        "Unemployment_Rate": [8.0, 12.0, 6.0],
    })
    merged = merge_datasets(sample_data(), unemployment)
    assert len(merged) == 3
    growth = calculate_population_growth(sample_data(), 2020, 2021).merge(
        unemployment, on="Municipality_Code")
    assert correlation(growth, "Growth_Percentage", "Unemployment_Rate") < 0
