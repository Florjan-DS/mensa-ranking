from datetime import date
from typing import Annotated

import psycopg
from fastapi import APIRouter, HTTPException, Query

from database import connect
from schemas import Dish, MenuEntry, MenuEntryCreate

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get("", response_model=list[Dish])
def get_menu(
    day: Annotated[date | None, Query(description="Day, default today")] = None,
):
    """Return the dishes served on a day (default: today)."""
    if day is None:
        day = date.today()
    with connect() as conn:
        return conn.execute(
            "SELECT dishes.* FROM menu_entries "
            "JOIN dishes ON dishes.id = menu_entries.dish_id "
            "WHERE menu_entries.served_on = %s ORDER BY dishes.name",
            (day,),
        ).fetchall()


@router.post("", response_model=MenuEntry, status_code=201)
def add_menu_entry(entry: MenuEntryCreate):
    """Put a dish on the menu for a day."""
    try:
        with connect() as conn:
            return conn.execute(
                "INSERT INTO menu_entries (dish_id, served_on) "
                "VALUES (%(dish_id)s, %(served_on)s) RETURNING *",
                entry.model_dump(),
            ).fetchone()
    except psycopg.errors.ForeignKeyViolation:
        raise HTTPException(status_code=404, detail="Dish not found")
    except psycopg.errors.UniqueViolation:
        raise HTTPException(status_code=409, detail="Dish already on the menu that day")