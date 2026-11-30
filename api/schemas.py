from datetime import date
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


class MenuEntryCreate(BaseModel):
    dish_id: int
    served_on: date


class MenuEntry(MenuEntryCreate):
    id: int