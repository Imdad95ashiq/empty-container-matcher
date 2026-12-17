"""Creates made-up sample data in data/ so the matcher can be tried out.

All names, container numbers and cities are invented.
"""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

random.seed(7)
DATA = Path(__file__).resolve().parent.parent / "data"
START = date(2026, 12, 14)

CITIES = {"Hamburg": "Depot Hamburg", "Bremen": "Depot Bremen", "Hannover": "Depot Hannover",
          "Berlin": "Depot Berlin", "Leipzig": "Depot Leipzig"}
TYPES = ["20GP", "40GP", "40HC"]

VENDORS = [
    ("V01", "Nordlicht Moebel GmbH", "logistics@nordlicht-example.de", "Hamburg"),
    ("V02", "Elbe Maschinenbau AG", "shipping@elbe-example.de", "Hamburg"),
    ("V03", "Weser Food Export", "export@weser-example.de", "Bremen"),
    ("V04", "Leine Chemie GmbH", "dispatch@leine-example.de", "Hannover"),
    ("V05", "Spree Textil KG", "orders@spree-example.de", "Berlin"),
    ("V06", "Sachsen Auto Parts", "logistik@sachsen-example.de", "Leipzig"),
]


def container_no(i):
    return f"DEMU{1000000 + i * 37:07d}"


def main():
    DATA.mkdir(exist_ok=True)

    with open(DATA / "vendors.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["vendor_id", "name", "email", "city"])
        w.writerows(VENDORS)

    with open(DATA / "containers.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["container_no", "type", "city", "empty_date", "home_depot"])
        for i in range(60):
            city = random.choice(list(CITIES))
            w.writerow([container_no(i), random.choice(TYPES), city,
                        START + timedelta(days=random.randint(0, 9)), CITIES[city]])

    with open(DATA / "requests.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["request_id", "vendor_id", "type", "city", "earliest_date", "latest_date"])
        for i in range(25):
            vendor = random.choice(VENDORS)
            earliest = START + timedelta(days=random.randint(0, 7))
            w.writerow([f"R{i + 1:03d}", vendor[0], random.choice(TYPES), vendor[3],
                        earliest, earliest + timedelta(days=random.randint(1, 4))])

    print(f"Sample data written to {DATA}")


if __name__ == "__main__":
    main()
