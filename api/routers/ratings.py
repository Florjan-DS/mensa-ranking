import psycopg
from fastapi import APIRouter, HTTPException

from database import connect
from schemas import Rating, RatingCreate

router = APIRouter(prefix="/dishes", tags=["ratings"])


@router.post("/{dish_id}/ratings", response_model=Rating, status_code=201)
def create_rating(dish_id: int, rating: RatingCreate):
    """Rate a dish, once per user."""
    with connect() as conn:
        dish = conn.execute(
            "SELECT id FROM dishes WHERE id = %s", (dish_id,)
        ).fetchone()
        if dish is None:
            raise HTTPException(status_code=404, detail="Dish not found")

        try:
            return conn.execute(
                "INSERT INTO ratings (user_id, dish_id, stars) "
                "VALUES (%s, %s, %s) RETURNING *",
                (rating.user_id, dish_id, rating.stars),
            ).fetchone()
        except psycopg.errors.ForeignKeyViolation:
            raise HTTPException(status_code=404, detail="User not found")
        except psycopg.errors.UniqueViolation:
            raise HTTPException(status_code=409, detail="Dish already rated")


@router.get("/{dish_id}/ratings", response_model=list[Rating])
def list_ratings(dish_id: int):
    """Return all ratings of a dish, newest first."""
    with connect() as conn:
        dish = conn.execute(
            "SELECT id FROM dishes WHERE id = %s", (dish_id,)
        ).fetchone()
        if dish is None:
            raise HTTPException(status_code=404, detail="Dish not found")

        return conn.execute(
            "SELECT * FROM ratings WHERE dish_id = %s ORDER BY created_at DESC",
            (dish_id,),
        ).fetchall()