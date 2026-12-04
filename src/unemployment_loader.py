"""Download the unemployment rate for all Finnish municipalities.

Source: Statistics Finland, table 115x
"Key indicators of employment statistics by area".
"""

from src.config import DATA_DIR, UNEMPLOYMENT_CSV, UNEMPLOYMENT_TABLE
from src.pxweb import fetch_municipality_indicator


def download_unemployment():
    database, table = UNEMPLOYMENT_TABLE
    print("Requesting unemployment data from Statistics Finland...")

    df = fetch_municipality_indicator(
        database, table,
        keywords=["unemployment rate"],
        value_name="Unemployment_Rate",
        prefer="18-64",
    )

    DATA_DIR.mkdir(exist_ok=True)
    df.to_csv(UNEMPLOYMENT_CSV, index=False, encoding="utf-8")

    print("Unemployment data saved:", UNEMPLOYMENT_CSV)
    print("Indicator:", df.attrs["indicator"])
    print("Observations:", len(df))
    print("Municipalities:", df["Municipality_Code"].nunique())
    print("Years:", df["Year"].min(), "-", df["Year"].max())
    return df


if __name__ == "__main__":
    download_unemployment()
