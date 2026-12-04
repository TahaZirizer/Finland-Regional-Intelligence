"""Run the whole data pipeline: download -> validate -> database."""

import pandas as pd

from src.config import DATABASE_PATH
from src.data_loader import download_population
from src.database import build_database
from src.unemployment_loader import download_unemployment
from src.validate_data import validate


def run_pipeline():
    population = download_population()
    try:
        unemployment = download_unemployment()
    except Exception as error:  # the app still works with population only
        print("Unemployment download failed:", error)
        unemployment = None

    problems = validate(population, "Population", "Population")
    if unemployment is not None:
        problems += validate(unemployment, "Unemployment_Rate", "Unemployment", max_value=100)
    for p in problems:
        print("WARNING:", p)

    build_database(population, unemployment)
    print("Pipeline finished. Database:", DATABASE_PATH)
    return population, unemployment


if __name__ == "__main__":
    run_pipeline()
