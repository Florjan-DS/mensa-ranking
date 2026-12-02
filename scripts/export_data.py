"""Export dishes, this week's menu and all ratings from the API to CSV files."""

import csv
import os
import sys
from datetime import date, timedelta

import httpx

API_URL = "http://localhost:8000"
WORKDAYS = 5
DISH_FIELDS = ["name", "diet", "price_cents"]
EXPORT_DIR = "export"
DISHES_EXPORT = "export/dishes.csv"

MONDAY = 0
MENU_FIELDS = ["served_on", "dish_name"]
MENU_EXPORT = "export/menu.csv"

RATING_FIELDS = ["dish_name", "user_id", "stars"]
RATINGS_EXPORT = "export/ratings.csv"


def check_api():
    """Stop the script with a clear message if the API does not answer."""
    try:
        httpx.get(f"{API_URL}/health").raise_for_status()
    except httpx.HTTPError:
        sys.exit(f"API not reachable at {API_URL}")


def export_dishes():
    """Write all dishes from GET /dishes to a CSV file."""
    dishes = httpx.get(f"{API_URL}/dishes").json()
    with open(DISHES_EXPORT, "w") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(DISH_FIELDS)
        for dish in dishes:
            writer.writerow([dish["name"], dish["diet"], dish["price_cents"]])


def export_menu():
    """Write this week's menu from GET /menu to a CSV file."""
    week_start = date.today()
    while week_start.weekday() != MONDAY:
        week_start = week_start - timedelta(days=1)
    with open(MENU_EXPORT, "w") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(MENU_FIELDS)
        for day_number in range(WORKDAYS):
            day = week_start + timedelta(days=day_number)
            dishes = httpx.get(f"{API_URL}/menu?day={day}").json()
            for dish in dishes:
                writer.writerow([day, dish["name"]])


def export_ratings():
    """Write the ratings of every dish to a CSV file."""
    dishes = httpx.get(f"{API_URL}/dishes").json()
    with open(RATINGS_EXPORT, "w") as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(RATING_FIELDS)
        for dish in dishes:
            ratings = httpx.get(f"{API_URL}/dishes/{dish['id']}/ratings").json()
            for rating in ratings:
                writer.writerow([dish["name"], rating["user_id"], rating["stars"]])


if __name__ == "__main__":
    check_api()
    os.makedirs(EXPORT_DIR, exist_ok=True)
    export_dishes()
    export_menu()
    export_ratings()
