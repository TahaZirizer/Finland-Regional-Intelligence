"""Download population (31 Dec) for all Finnish municipalities."""

from src.config import DATA_DIR, POPULATION_CSV, POPULATION_TABLE
from src.pxweb import fetch_municipality_indicator


def download_population():
    database, table = POPULATION_TABLE
    print("Requesting population data from Statistics Finland...")

    df = fetch_municipality_indicator(
        database, table,
        keywords=["population 31 dec"],
        value_name="Population",
    )

    DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(POPULATION_CSV, index=False, encoding="utf-8")

    print("Population data saved:", POPULATION_CSV)
    print("Indicator:", df.attrs["indicator"])
    print("Observations:", len(df))
    print("Municipalities:", df["Municipality_Code"].nunique())
    print("Years:", df["Year"].min(), "-", df["Year"].max())
    return df


if __name__ == "__main__":
    download_population()
