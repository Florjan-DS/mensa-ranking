from typing import Annotated

import psycopg
from fastapi import APIRouter, HTTPException, Query

from database import connect
from schemas import Diet, Dish, DishCreate, DishWithRating

router = APIRouter(prefix="/dishes", tags=["dishes"])

DISHES_WITH_RATINGS = (
    "SELECT dishes.*, ROUND(AVG(ratings.stars), 1) AS avg_stars, "
    "COUNT(ratings.id) AS rating_count "
    "FROM dishes LEFT JOIN ratings ON ratings.dish_id = dishes.id "
)


@router.get("", response_model=list[DishWithRating])
def list_dishes(
    diet: Annotated[Diet | None, Query(description="Filter by diet")] = None,
):
    """Return all dishes with their rating summary, optionally filtered by diet."""
    with connect() as conn:
        if diet:
            return conn.execute(
                DISHES_WITH_RATINGS
                + "WHERE dishes.diet = %s GROUP BY dishes.id ORDER BY dishes.name",
                (diet,),
            ).fetchall()
        return conn.execute(
            DISHES_WITH_RATINGS + "GROUP BY dishes.id ORDER BY dishes.name"
        ).fetchall()


@router.get("/{dish_id}", response_model=DishWithRating)
def get_dish(dish_id: int):
    """Return one dish with its rating summary."""
    with connect() as conn:
        dish = conn.execute(
            DISHES_WITH_RATINGS + "WHERE dishes.id = %s GROUP BY dishes.id",
            (dish_id,),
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