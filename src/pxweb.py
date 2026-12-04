"""Small helper for the Statistics Finland PxWeb API.

Every table is queried the same way:
1. GET the table URL -> metadata (variables, codes, labels)
2. POST a JSON query -> data in JSON-stat2 format
3. Convert JSON-stat2 into a pandas DataFrame

Codes are always read from the metadata, never hardcoded, because
Statistics Finland renamed many identifiers in June 2026.
"""

from itertools import product

import pandas as pd
import requests

BASE_URL = "https://pxdata.stat.fi/PxWeb/api/v1/en/StatFin"
TIMEOUT = 60


def table_url(database, table):
    return f"{BASE_URL}/{database}/{table}"


def get_metadata(url):
    response = requests.get(url, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def find_variable(metadata, kind):
    """Return the Area, Information or Year variable of a table."""
    variables = metadata["variables"]

    if kind == "year":
        for v in variables:
            if v.get("time") or v["text"].lower() in ("year", "vuosi"):
                return v
    elif kind == "information":
        for v in variables:
            if v["code"].lower() == "contentscode" or v["text"].lower() == "information":
                return v
    elif kind == "area":
        for v in variables:
            if v["text"].lower() in ("area", "region", "municipality"):
                return v

    raise KeyError(f"Could not find the {kind} variable in the table metadata")


def municipality_codes(area_variable):
    """Keep only municipality codes (they start with KU)."""
    return [code for code in area_variable["values"] if code.startswith("KU")]


def find_indicator(information_variable, keywords, prefer=None):
    """Find the indicator code whose label contains all keywords."""
    matches = []
    for code, label in zip(information_variable["values"], information_variable["valueTexts"]):
        text = label.lower()
        if all(k.lower() in text for k in keywords):
            matches.append((code, label))

    if not matches:
        raise KeyError(f"No indicator matching {keywords}")

    if prefer:
        for code, label in matches:
            if prefer.lower() in label.lower():
                return code, label

    return matches[0]


def build_query(metadata, selections):
    """Build a PxWeb query.

    selections: {variable_code: [values]}.
    Any other variable in the table gets its first value (usually "Total").
    """
    query = []
    for v in metadata["variables"]:
        values = selections.get(v["code"], [v["values"][0]])
        query.append({
            "code": v["code"],
            "selection": {"filter": "item", "values": list(values)},
        })
    return {"query": query, "response": {"format": "json-stat2"}}


def post_query(url, query):
    response = requests.post(url, json=query, timeout=TIMEOUT)
    response.raise_for_status()
    return response.json()


def jsonstat_to_dataframe(data):
    """Convert a JSON-stat2 response into a long DataFrame.

    Output columns: <dimension>_code and <dimension>_label for every
    dimension, plus 'value'.
    """
    dims = data["id"]
    categories = []

    for dim in dims:
        category = data["dimension"][dim]["category"]
        index = category["index"]
        if isinstance(index, dict):
            codes = sorted(index, key=index.get)
        else:
            codes = list(index)
        labels = category.get("label", {})
        categories.append([(c, labels.get(c, c)) for c in codes])

    values = data["value"]
    if isinstance(values, dict):  # sparse format
        total = 1
        for size in data["size"]:
            total *= size
        values = [values.get(str(i)) for i in range(total)]

    rows = []
    for combo, value in zip(product(*categories), values):
        row = {}
        for dim, (code, label) in zip(dims, combo):
            row[f"{dim}_code"] = code
            row[f"{dim}_label"] = label
        row["value"] = value
        rows.append(row)

    return pd.DataFrame(rows)


def fetch_municipality_indicator(database, table, keywords, value_name, prefer=None):
    """Download one indicator for all municipalities and all years.

    Returns columns: Municipality, Municipality_Code, Year, <value_name>
    """
    url = table_url(database, table)
    metadata = get_metadata(url)

    area = find_variable(metadata, "area")
    info = find_variable(metadata, "information")
    year = find_variable(metadata, "year")

    codes = municipality_codes(area)
    indicator_code, indicator_label = find_indicator(info, keywords, prefer)

    query = build_query(metadata, {
        area["code"]: codes,
        info["code"]: [indicator_code],
        year["code"]: year["values"],
    })

    raw = jsonstat_to_dataframe(post_query(url, query))

    df = pd.DataFrame({
        "Municipality": raw[f"{area['code']}_label"],
        "Municipality_Code": raw[f"{area['code']}_code"],
        "Year": raw[f"{year['code']}_code"].astype(int),
        value_name: pd.to_numeric(raw["value"], errors="coerce"),
    })

    df = df.sort_values(["Municipality", "Year"]).reset_index(drop=True)
    df.attrs["indicator"] = indicator_label
    df.attrs["source"] = url
    return df
