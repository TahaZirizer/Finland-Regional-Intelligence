import pytest

from src.pxweb import (
    build_query, find_indicator, find_variable, jsonstat_to_dataframe, municipality_codes,
)

METADATA = {
    "title": "Test table",
    "variables": [
        {"code": "alue", "text": "Area",
         "values": ["SSS", "KU001", "KU002", "SK091"],
         "valueTexts": ["WHOLE COUNTRY", "Alpha", "Beta", "SK091 Region"]},
        {"code": "contentscode", "text": "Information",
         "values": ["a", "b", "c"],
         "valueTexts": ["Population 31 Dec", "Unemployment rate, %",
                        "Unemployment rate, 18-64 year olds, %"]},
        {"code": "vuosi", "text": "Year", "time": True, "values": ["2020", "2021"],
         "valueTexts": ["2020", "2021"]},
    ],
}


def test_find_variables():
    assert find_variable(METADATA, "area")["code"] == "alue"
    assert find_variable(METADATA, "information")["code"] == "contentscode"
    assert find_variable(METADATA, "year")["code"] == "vuosi"


def test_municipality_codes_only_ku():
    area = find_variable(METADATA, "area")
    assert municipality_codes(area) == ["KU001", "KU002"]


def test_find_indicator_prefers_match():
    info = find_variable(METADATA, "information")
    assert find_indicator(info, ["unemployment rate"], prefer="18-64")[0] == "c"
    assert find_indicator(info, ["population 31 dec"])[0] == "a"
    with pytest.raises(KeyError):
        find_indicator(info, ["income"])


def test_build_query_uses_all_variables():
    q = build_query(METADATA, {"alue": ["KU001"]})
    codes = [part["code"] for part in q["query"]]
    assert codes == ["alue", "contentscode", "vuosi"]
    assert q["query"][1]["selection"]["values"] == ["a"]
    assert q["response"]["format"] == "json-stat2"


def test_jsonstat_to_dataframe():
    data = {
        "id": ["alue", "vuosi"],
        "size": [2, 2],
        "dimension": {
            "alue": {"category": {"index": {"KU001": 0, "KU002": 1},
                                  "label": {"KU001": "Alpha", "KU002": "Beta"}}},
            "vuosi": {"category": {"index": {"2020": 0, "2021": 1},
                                   "label": {"2020": "2020", "2021": "2021"}}},
        },
        "value": [10, 11, 20, None],
    }
    df = jsonstat_to_dataframe(data)
    assert len(df) == 4
    row = df[(df["alue_code"] == "KU002") & (df["vuosi_code"] == "2020")].iloc[0]
    assert row["alue_label"] == "Beta"
    assert row["value"] == 20
    assert df["value"].isna().sum() == 1
