
import csv
import json
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "twiggy_genie_v1"

for filename in ["restaurants.csv", "dishes.csv"]:
    path = DATA_DIR / filename

    print(f"\n========== {filename} ==========")

    with open(path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        print("Columns:", reader.fieldnames)

        for i, row in enumerate(reader):
            if i == 0:
                print("First record:", row)
                break

for filename in ["restaurants.json", "dishes.json"]:
    path = DATA_DIR / filename

    print(f"\n========== {filename} ==========")

    with open(path, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("Data type:", type(data).__name__)

    if isinstance(data, list):
        print("Record count:", len(data))
        if data:
            print("First record:", data[0])
    elif isinstance(data, dict):
        print("Keys:", list(data.keys()))
