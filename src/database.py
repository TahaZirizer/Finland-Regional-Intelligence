"""Store both datasets in a SQLite database and run SQL queries on them."""

import sqlite3

import pandas as pd

from src.config import DATABASE_PATH, POPULATION_CSV, UNEMPLOYMENT_CSV

SCHEMA = """
DROP VIEW IF EXISTS municipality_year;
DROP TABLE IF EXISTS population;
DROP TABLE IF EXISTS unemployment;
DROP TABLE IF EXISTS municipalities;

CREATE TABLE municipalities (
    code TEXT PRIMARY KEY,
    name TEXT NOT NULL
);

CREATE TABLE population (
    code TEXT NOT NULL REFERENCES municipalities(code),
    year INTEGER NOT NULL,
    population INTEGER,
    PRIMARY KEY (code, year)
);

CREATE TABLE unemployment (
    code TEXT NOT NULL REFERENCES municipalities(code),
    year INTEGER NOT NULL,
    unemployment_rate REAL,
    PRIMARY KEY (code, year)
);

CREATE VIEW municipality_year AS
SELECT m.code, m.name, p.year, p.population, u.unemployment_rate
FROM population p
JOIN municipalities m ON m.code = p.code
LEFT JOIN unemployment u ON u.code = p.code AND u.year = p.year;
"""


def build_database(population, unemployment=None, path=DATABASE_PATH):
    path.parent.mkdir(exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.executescript(SCHEMA)

        municipalities = population[["Municipality_Code", "Municipality"]].drop_duplicates("Municipality_Code")
        conn.executemany("INSERT INTO municipalities VALUES (?, ?)",
                         municipalities.itertuples(index=False, name=None))

        conn.executemany(
            "INSERT INTO population VALUES (?, ?, ?)",
            [(c, int(y), None if pd.isna(p) else int(p))
             for c, y, p in population[["Municipality_Code", "Year", "Population"]].itertuples(index=False)],
        )

        if unemployment is not None:
            known = set(municipalities["Municipality_Code"])
            rows = unemployment[unemployment["Municipality_Code"].isin(known)]
            conn.executemany(
                "INSERT INTO unemployment VALUES (?, ?, ?)",
                [(c, int(y), None if pd.isna(r) else float(r))
                 for c, y, r in rows[["Municipality_Code", "Year", "Unemployment_Rate"]].itertuples(index=False)],
            )
    return path


def query(sql, params=(), path=DATABASE_PATH):
    with sqlite3.connect(path) as conn:
        return pd.read_sql_query(sql, conn, params=params)


def load_view(path=DATABASE_PATH):
    df = query("SELECT * FROM municipality_year ORDER BY name, year", path=path)
    return df.rename(columns={
        "code": "Municipality_Code", "name": "Municipality", "year": "Year",
        "population": "Population", "unemployment_rate": "Unemployment_Rate",
    })


EXAMPLE_QUERIES = {
    "10 largest municipalities (latest year)": """
        SELECT name, population FROM municipality_year
        WHERE year = (SELECT MAX(year) FROM population)
        ORDER BY population DESC LIMIT 10""",
    "Highest unemployment (latest year with data)": """
        SELECT name, unemployment_rate FROM municipality_year
        WHERE year = (SELECT MAX(year) FROM unemployment)
        ORDER BY unemployment_rate DESC LIMIT 10""",
    "Finland total population by year": """
        SELECT year, SUM(population) AS total_population
        FROM population GROUP BY year ORDER BY year""",
}


def main():
    population = pd.read_csv(POPULATION_CSV)
    unemployment = pd.read_csv(UNEMPLOYMENT_CSV) if UNEMPLOYMENT_CSV.exists() else None
    build_database(population, unemployment)
    print("Database created:", DATABASE_PATH)

    for title, sql in EXAMPLE_QUERIES.items():
        print(f"\n{title}")
        print(query(sql).head(10).to_string(index=False))


if __name__ == "__main__":
    main()
