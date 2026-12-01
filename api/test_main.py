import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from main import app

FALAFEL = {"name": "Falafel Burger", "diet": "vegan", "price_cents": 635}
SCHNITZEL = {"name": "Schweineschnitzel", "diet": "meat", "price_cents": 415}
ERNIE = {"username": "ernie", "password": "secret123"}
BERT = {"username": "bert", "password": "secret456"}


@pytest.fixture(name="client")
def client_fixture():
    """Empty the tables and add two known test dishes."""
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("TRUNCATE dishes, menu_entries, users, ratings RESTART IDENTITY")
    client = TestClient(app)
    client.post("/dishes", json=FALAFEL)
    client.post("/dishes", json=SCHNITZEL)
    client.post("/menu", json={"dish_id": 1, "served_on": "2026-12-02"})
    client.post("/users", json=ERNIE)
    yield client


# -- GET /health --


def test_health_returns_ok(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# -- GET /dishes --


def test_get_all_dishes(client):
    response = client.get("/dishes")
    assert response.status_code == 200
    assert len(response.json()) == 2


def test_filter_by_diet(client):
    response = client.get("/dishes?diet=vegan")
    assert [d["name"] for d in response.json()] == ["Falafel Burger"]


def test_get_dish_by_id(client):
    assert client.get("/dishes/1").status_code == 200


def test_get_missing_dish_returns_404(client):
    assert client.get("/dishes/999").status_code == 404


# -- POST /dishes --


def test_duplicate_dish_returns_409(client):
    assert client.post("/dishes", json=FALAFEL).status_code == 409


def test_invalid_diet_returns_422(client):
    response = client.post("/dishes", json={**FALAFEL, "name": "X", "diet": "vegann"})
    assert response.status_code == 422


def test_negative_price_returns_422(client):
    response = client.post("/dishes", json={**FALAFEL, "name": "X", "price_cents": -1})
    assert response.status_code == 422


# -- /menu --


def test_menu_for_day(client):
    response = client.get("/menu?day=2026-12-02")
    assert response.status_code == 200
    assert [d["name"] for d in response.json()] == ["Falafel Burger"]


def test_menu_for_empty_day(client):
    assert client.get("/menu?day=2026-12-25").json() == []


def test_menu_unknown_dish_returns_404(client):
    response = client.post("/menu", json={"dish_id": 999, "served_on": "2026-12-02"})
    assert response.status_code == 404


def test_menu_duplicate_returns_409(client):
    response = client.post("/menu", json={"dish_id": 1, "served_on": "2026-12-02"})
    assert response.status_code == 409


# -- POST /users --


def test_create_user_hides_password(client):
    response = client.post("/users", json=BERT)
    assert response.status_code == 201
    assert response.json() == {"id": 2, "username": "bert"}


def test_password_is_stored_as_argon2_hash(client):
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        stored = conn.execute("SELECT hashed_password FROM users").fetchone()[0]
    assert stored.startswith("$argon2id$")


def test_duplicate_username_returns_409(client):
    assert client.post("/users", json=ERNIE).status_code == 409


def test_short_password_returns_422(client):
    response = client.post("/users", json={"username": "x", "password": "123"})
    assert response.status_code == 422


# -- POST /dishes/{id}/ratings --


def test_create_rating(client):
    response = client.post("/dishes/1/ratings", json={"user_id": 1, "stars": 8})
    assert response.status_code == 201
    assert response.json()["stars"] == 8


def test_second_rating_returns_409(client):
    client.post("/dishes/1/ratings", json={"user_id": 1, "stars": 8})
    response = client.post("/dishes/1/ratings", json={"user_id": 1, "stars": 3})
    assert response.status_code == 409


def test_rating_unknown_dish_returns_404(client):
    response = client.post("/dishes/999/ratings", json={"user_id": 1, "stars": 8})
    assert response.status_code == 404


def test_rating_unknown_user_returns_404(client):
    response = client.post("/dishes/1/ratings", json={"user_id": 999, "stars": 8})
    assert response.status_code == 404


def test_stars_above_10_returns_422(client):
    response = client.post("/dishes/1/ratings", json={"user_id": 1, "stars": 11})
    assert response.status_code == 422


# -- GET /dishes/{id}/ratings --


def test_list_ratings_newest_first(client):
    client.post("/users", json=BERT)
    client.post("/dishes/1/ratings", json={"user_id": 1, "stars": 8})
    client.post("/dishes/1/ratings", json={"user_id": 2, "stars": 5})
    response = client.get("/dishes/1/ratings")
    assert [rating["user_id"] for rating in response.json()] == [2, 1]


def test_list_ratings_unknown_dish_returns_404(client):
    assert client.get("/dishes/999/ratings").status_code == 404


# -- rating summary in GET /dishes --


def test_dish_shows_average_and_count(client):
    client.post("/users", json=BERT)
    client.post("/dishes/1/ratings", json={"user_id": 1, "stars": 8})
    client.post("/dishes/1/ratings", json={"user_id": 2, "stars": 5})
    dish = client.get("/dishes/1").json()
    assert dish["avg_stars"] == 6.5
    assert dish["rating_count"] == 2


def test_dish_without_ratings_has_no_average(client):
    dish = client.get("/dishes/2").json()
    assert dish["avg_stars"] is None
    assert dish["rating_count"] == 0
