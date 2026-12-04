"""Project paths and data sources in one place."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

POPULATION_CSV = DATA_DIR / "population.csv"
UNEMPLOYMENT_CSV = DATA_DIR / "unemployment.csv"
DATABASE_PATH = DATA_DIR / "finland.db"

# Statistics Finland tables
POPULATION_TABLE = ("vaerak", "11ra.px")     # Key figures on population, 1990-
UNEMPLOYMENT_TABLE = ("tyokay", "115x.px")   # Key indicators of employment statistics, 1987-

HOME_MUNICIPALITY = "KU405"  # Lappeenranta

# Comparison group: municipalities with a university (selected group)
UNIVERSITY_CITIES = {
    "KU091": "Helsinki",
    "KU049": "Espoo",
    "KU837": "Tampere",
    "KU853": "Turku",
    "KU564": "Oulu",
    "KU179": "Jyväskylä",
    "KU297": "Kuopio",
    "KU405": "Lappeenranta",
    "KU167": "Joensuu",
    "KU905": "Vaasa",
    "KU698": "Rovaniemi",
}
