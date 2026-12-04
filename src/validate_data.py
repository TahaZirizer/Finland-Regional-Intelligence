"""Data quality checks for both datasets."""

import pandas as pd

from src.config import POPULATION_CSV, UNEMPLOYMENT_CSV


def validate(df, value_column, name, min_value=0, max_value=None):
    """Return a list of problems. Empty list = dataset passed."""
    problems = []

    required = {"Municipality", "Municipality_Code", "Year", value_column}
    missing_cols = required - set(df.columns)
    if missing_cols:
        return [f"{name}: missing columns {sorted(missing_cols)}"]

    if df.empty:
        problems.append(f"{name}: dataset is empty")

    dupes = df.duplicated(subset=["Municipality_Code", "Year"]).sum()
    if dupes:
        problems.append(f"{name}: {dupes} duplicate municipality-year rows")

    missing = df[value_column].isna().sum()
    if missing:
        problems.append(f"{name}: {missing} missing values in {value_column}")

    values = df[value_column].dropna()
    if (values < min_value).any():
        problems.append(f"{name}: values below {min_value}")
    if max_value is not None and (values > max_value).any():
        problems.append(f"{name}: values above {max_value}")

    if not df["Municipality_Code"].astype(str).str.startswith("KU").all():
        problems.append(f"{name}: non-municipality codes found")

    per_muni = df.groupby("Municipality_Code")["Year"].nunique()
    if per_muni.nunique() > 1:
        problems.append(f"{name}: municipalities have different numbers of years")

    return problems


def print_report(df, value_column, name, **limits):
    print(f"\n=== {name} ===")
    print("Rows:", len(df))
    print("Municipalities:", df["Municipality_Code"].nunique())
    print("Years:", df["Year"].min(), "-", df["Year"].max())
    print(df[value_column].describe().round(2).to_string())

    problems = validate(df, value_column, name, **limits)
    if problems:
        print("RESULT: WARNINGS")
        for p in problems:
            print(" -", p)
    else:
        print("RESULT: PASSED")
    return problems


def main():
    problems = []
    population = pd.read_csv(POPULATION_CSV)
    problems += print_report(population, "Population", "Population")

    if UNEMPLOYMENT_CSV.exists():
        unemployment = pd.read_csv(UNEMPLOYMENT_CSV)
        problems += print_report(
            unemployment, "Unemployment_Rate", "Unemployment", max_value=100
        )
    else:
        print("\nUnemployment data not downloaded yet.")

    return problems


if __name__ == "__main__":
    main()
