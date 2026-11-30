import os

import psycopg
import pytest
from fastapi.testclient import TestClient

from main import app

FALAFEL = {"name": "Falafel Burger", "diet": "vegan", "price_cents": 635}
SCHNITZEL = {"name": "Schweineschnitzel", "diet": "meat", "price_cents": 415}


@pytest.fixture(name="client")
def client_fixture():
    """Empty the tables and add two known test dishes."""
    with psycopg.connect(os.environ["DATABASE_URL"]) as conn:
        conn.execute("TRUNCATE dishes, menu_entries RESTART IDENTITY")
    client = TestClient(app)
    client.post("/dishes", json=FALAFEL)
    client.post("/dishes", json=SCHNITZEL)
    client.post("/menu", json={"dish_id": 1, "served_on": "2026-12-02"})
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