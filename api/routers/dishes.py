from typing import Annotated

import psycopg
from fastapi import APIRouter, HTTPException, Query

from database import connect
from schemas import Diet, Dish, DishCreate

router = APIRouter(prefix="/dishes", tags=["dishes"])


@router.get("", response_model=list[Dish])
def list_dishes(
    diet: Annotated[Diet | None, Query(description="Filter by diet")] = None,
):
    """Return all dishes, optionally filtered by diet."""
    with connect() as conn:
        if diet:
            return conn.execute(
                "SELECT * FROM dishes WHERE diet = %s ORDER BY name", (diet,)
            ).fetchall()
        return conn.execute("SELECT * FROM dishes ORDER BY name").fetchall()


@router.get("/{dish_id}", response_model=Dish)
def get_dish(dish_id: int):
    """Return one dish by its id."""
    with connect() as conn:
        dish = conn.execute(
            "SELECT * FROM dishes WHERE id = %s", (dish_id,)
        ).fetchone()
    if dish is None:
        raise HTTPException(status_code=404, detail="Dish not found")
    return dish


@router.post("", response_model=Dish, status_code=201)
def create_dish(dish: DishCreate):
    """Create a new dish."""
    try:
        with connect() as conn:
            return conn.execute(
                "INSERT INTO dishes (name, diet, price_cents) "
                "VALUES (%(name)s, %(diet)s, %(price_cents)s) RETURNING *",
                dish.model_dump(),
            ).fetchone()
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Dish already exists")