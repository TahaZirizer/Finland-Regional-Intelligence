import pandas as pd

from src.database import build_database, load_view, query
from src.validate_data import validate


def population():
    return pd.DataFrame({
        "Municipality": ["Alpha", "Alpha", "Beta", "Beta"],
        "Municipality_Code": ["KU001", "KU001", "KU002", "KU002"],
        "Year": [2020, 2021, 2020, 2021],
        "Population": [1000, 1100, 2000, 1800],
    })


def unemployment():
    return pd.DataFrame({
        "Municipality": ["Alpha", "Beta"],
        "Municipality_Code": ["KU001", "KU002"],
        "Year": [2021, 2021],
        "Unemployment_Rate": [8.5, 11.0],
    })


def test_build_and_query_database(tmp_path):
    path = tmp_path / "test.db"
    build_database(population(), unemployment(), path=path)

    total = query("SELECT SUM(population) AS s FROM population WHERE year = 2021", path=path)
    assert total["s"].iloc[0] == 2900

    view = load_view(path=path)
    assert len(view) == 4
    assert view["Unemployment_Rate"].notna().sum() == 2


def test_validation_passes_clean_data():
    assert validate(population(), "Population", "Population") == []


def test_validation_finds_problems():
    bad = pd.concat([population(), population().head(1)])
    bad.loc[0, "Population"] = -5
    problems = validate(bad, "Population", "Population")
    assert any("duplicate" in p for p in problems)
    assert any("below" in p for p in problems)
