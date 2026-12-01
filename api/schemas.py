from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

Diet = Literal["vegan", "vegetarian", "meat", "fish"]


class DishBase(BaseModel):
    name: str = Field(min_length=1)
    diet: Diet
    price_cents: int = Field(ge=0)


class DishCreate(DishBase):
    pass


class Dish(DishBase):
    id: int


class DishWithRating(Dish):
    avg_stars: float | None
    rating_count: int


class MenuEntryCreate(BaseModel):
    dish_id: int
    served_on: date


class MenuEntry(MenuEntryCreate):
    id: int


class UserCreate(BaseModel):
    username: str = Field(min_length=1)
    password: str = Field(min_length=8)


class User(BaseModel):
    id: int
    username: str


class RatingCreate(BaseModel):
    user_id: int
    stars: int = Field(ge=1, le=10)


class Rating(RatingCreate):
    id: int
    dish_id: int
    created_at: datetime
