"""Import dishes and menu entries from the CSV files in data/ via the API."""

import csv

import httpx

API_URL = "http://localhost:8000"
DISHES_CSV = "data/dishes.csv"
MENU_CSV = "data/menu.csv"


def read_csv(path):
    """Return all rows of a CSV file as dicts."""
    with open(path, encoding="utf-8") as csv_file:
        return list(csv.DictReader(csv_file))


def import_dishes():
    """Send every dish from the CSV file to POST /dishes."""
    for dish in read_csv(DISHES_CSV):
        response = httpx.post(f"{API_URL}/dishes", json=dish)
        print(response.status_code, dish["name"])


def get_dish_ids():
    """Return a mapping from dish name to dish id."""
    dishes = httpx.get(f"{API_URL}/dishes").json()
    return {dish["name"]: dish["id"] for dish in dishes}


def import_menu():
    """Send every menu entry from the CSV file to POST /menu."""
    dish_ids = get_dish_ids()
    for entry in read_csv(MENU_CSV):
        menu_entry = {
            "dish_id": dish_ids[entry["dish_name"]],
            "served_on": entry["served_on"],
        }
        response = httpx.post(f"{API_URL}/menu", json=menu_entry)
        print(response.status_code, entry["served_on"], entry["dish_name"])


if __name__ == "__main__":
    import_dishes()
    import_menu()
