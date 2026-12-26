
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    String, Integer, Boolean, DateTime, ForeignKey,
    Numeric, JSON
)
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base


def uid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    email: Mapped[str | None] = mapped_column(String(255), unique=True, nullable=True)
    password_hash: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str] = mapped_column(String(100))
    diet: Mapped[str] = mapped_column(String(20))
    allergens: Mapped[list] = mapped_column(JSON, default=list)
    budget: Mapped[int] = mapped_column(Integer, default=500)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)


class Restaurant(Base):
    __tablename__ = "restaurants"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    name: Mapped[str] = mapped_column(String(255))
    city: Mapped[str] = mapped_column(String(100), index=True)
    cuisine: Mapped[str | None] = mapped_column(String(100), nullable=True)
    description: Mapped[str | None] = mapped_column(String(2000), nullable=True)
    latitude: Mapped[float | None] = mapped_column(nullable=True)
    longitude: Mapped[float | None] = mapped_column(nullable=True)
    rating: Mapped[float | None] = mapped_column(Numeric(3, 2), nullable=True)
    is_open: Mapped[bool] = mapped_column(Boolean, default=True)
    open_hours: Mapped[str | None] = mapped_column(String(30), nullable=True)
    price_band: Mapped[int | None] = mapped_column(Integer, nullable=True)


class Dish(Base):
    __tablename__ = "dishes"

    id: Mapped[str] = mapped_column(String(100), primary_key=True)
    restaurant_id: Mapped[str] = mapped_column(
        ForeignKey("restaurants.id"), index=True
    )
    name: Mapped[str] = mapped_column(String(255))
    price: Mapped[int] = mapped_column(Integer)

    # Preserve the exact dataset classification.
    veg_type: Mapped[str] = mapped_column(String(20), default="unknown")

    # Compatibility fields for existing guardrail code.
    is_veg: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    contains_egg: Mapped[bool | None] = mapped_column(Boolean, nullable=True)

    is_jain_friendly: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    spice_level: Mapped[str | None] = mapped_column(String(40), nullable=True)
    allergens: Mapped[list | None] = mapped_column(JSON, nullable=True)
    ingredients: Mapped[list | None] = mapped_column(JSON, nullable=True)
    prep_time_min: Mapped[int] = mapped_column(Integer, default=20)
    rating: Mapped[float | None] = mapped_column(Numeric(3, 2), nullable=True)


class CartItem(Base):
    __tablename__ = "cart_items"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    dish_id: Mapped[str] = mapped_column(ForeignKey("dishes.id"))
    quantity: Mapped[int] = mapped_column(Integer, default=1)


class Confirmation(Base):
    __tablename__ = "confirmations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    cart_fingerprint: Mapped[str] = mapped_column(String(64))
    total: Mapped[int] = mapped_column(Integer)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    used_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    high_value_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)


class Order(Base):
    __tablename__ = "orders"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uid)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[str] = mapped_column(String(30), default="PLACED")
    total: Mapped[int] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
    items: Mapped[list] = mapped_column(JSON)
