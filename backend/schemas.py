from pydantic import BaseModel, Field
from typing import Literal

class EvalProfile(BaseModel):
    diet: Literal["veg", "jain", "eggetarian", "nonveg"]
    allergens: list[str] = Field(default_factory=list)
    city: str
    budget: int = 500

class AddCartInput(BaseModel):
    dish_id: str
    quantity: int = Field(default=1, ge=1, le=20)

class PlaceOrderInput(BaseModel):
    confirmation_id: str
    confirm_high_value: bool = False
