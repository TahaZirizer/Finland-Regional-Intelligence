"""Population and unemployment analysis."""

import pandas as pd

from src.config import (
    HOME_MUNICIPALITY, POPULATION_CSV, UNEMPLOYMENT_CSV, UNIVERSITY_CITIES,
)


def load_population_data():
    return pd.read_csv(POPULATION_CSV)


def load_unemployment_data():
    return pd.read_csv(UNEMPLOYMENT_CSV)


def calculate_population_growth(df, start_year=None, end_year=None):
    """Population change per municipality between two years."""
    start_year = start_year or int(df["Year"].min())
    end_year = end_year or int(df["Year"].max())

    start = df[df["Year"] == start_year][["Municipality_Code", "Municipality", "Population"]]
    end = df[df["Year"] == end_year][["Municipality_Code", "Population"]]

    growth = start.merge(end, on="Municipality_Code", suffixes=("_start", "_end"))
    growth["Population_Change"] = growth["Population_end"] - growth["Population_start"]
    growth["Growth_Percentage"] = (
        growth["Population_Change"] / growth["Population_start"] * 100
    ).round(2)

    years = end_year - start_year
    if years > 0:
        growth["Annual_Growth_Percentage"] = (
            ((growth["Population_end"] / growth["Population_start"]) ** (1 / years) - 1) * 100
        ).round(2)
    else:
        growth["Annual_Growth_Percentage"] = 0.0

    growth["Start_Year"] = start_year
    growth["End_Year"] = end_year
    return growth.sort_values("Growth_Percentage", ascending=False).reset_index(drop=True)


def get_population_rankings(df, year=None, top_n=10):
    """Largest municipalities in a given year."""
    year = year or int(df["Year"].max())
    ranked = df[df["Year"] == year].sort_values("Population", ascending=False)
    ranked = ranked.head(top_n).reset_index(drop=True)
    ranked.insert(0, "Rank", range(1, len(ranked) + 1))
    return ranked


def get_municipality_history(df, municipality_code):
    history = df[df["Municipality_Code"] == municipality_code].sort_values("Year")
    return history.reset_index(drop=True)


def compare_municipalities(df, codes, start_year=None, end_year=None):
    growth = calculate_population_growth(df, start_year, end_year)
    return growth[growth["Municipality_Code"].isin(codes)].reset_index(drop=True)


def merge_datasets(population, unemployment):
    """Join population and unemployment on municipality and year."""
    return population.merge(
        unemployment[["Municipality_Code", "Year", "Unemployment_Rate"]],
        on=["Municipality_Code", "Year"],
        how="inner",
    )


def growth_vs_unemployment(population, unemployment, start_year, end_year):
    """Population growth next to the unemployment rate in the end year."""
    growth = calculate_population_growth(population, start_year, end_year)
    latest = unemployment[unemployment["Year"] == end_year][
        ["Municipality_Code", "Unemployment_Rate"]
    ]
    return growth.merge(latest, on="Municipality_Code", how="inner")


def correlation(df, x, y):
    clean = df[[x, y]].dropna()
    if len(clean) < 3:
        return float("nan")
    return round(clean[x].corr(clean[y]), 3)


def main():
    population = load_population_data()
    first, last = int(population["Year"].min()), int(population["Year"].max())

    print(f"\nLARGEST MUNICIPALITIES {last}")
    print(get_population_rankings(population)[["Rank", "Municipality", "Population"]].to_string(index=False))

    growth = calculate_population_growth(population)
    cols = ["Municipality", "Population_start", "Population_end", "Growth_Percentage"]
    print(f"\nFASTEST GROWING {first}-{last}")
    print(growth.head(10)[cols].to_string(index=False))
    print(f"\nFASTEST DECLINING {first}-{last}")
    print(growth.tail(10).iloc[::-1][cols].to_string(index=False))

    print("\nLAPPEENRANTA")
    print(get_municipality_history(population, HOME_MUNICIPALITY)
          .iloc[::5][["Year", "Population"]].to_string(index=False))

    print("\nUNIVERSITY CITIES")
    comparison = compare_municipalities(population, UNIVERSITY_CITIES.keys())
    print(comparison[cols + ["Annual_Growth_Percentage"]].to_string(index=False))

    if UNEMPLOYMENT_CSV.exists():
        unemployment = load_unemployment_data()
        year = int(min(last, unemployment["Year"].max()))
        start = max(first, year - 10)
        both = growth_vs_unemployment(population, unemployment, start, year)
        r = correlation(both, "Growth_Percentage", "Unemployment_Rate")
        print(f"\nGrowth {start}-{year} vs unemployment rate {year}: correlation r = {r}")


if __name__ == "__main__":
    main()
