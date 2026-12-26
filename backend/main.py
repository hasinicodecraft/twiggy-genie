
import hashlib
import json
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session

from .database import Base, engine, get_db
from .models import (
    User,
    Restaurant,
    Dish,
    CartItem,
    Confirmation,
    Order
)
from .schemas import (
    EvalProfile,
    AddCartInput,
    PlaceOrderInput
)
from .auth import create_token, get_current_user
from .guardrails import validate_dish


app = FastAPI(
    title="Twiggy Commerce API",
    version="0.6.0"
)


# =========================================================
# DATABASE STARTUP
# =========================================================

@app.on_event("startup")
def startup():
    Base.metadata.create_all(bind=engine)


# =========================================================
# HEALTH CHECK
# =========================================================

@app.get("/health")
def health():
    return {"status": "ok"}


# =========================================================
# CREATE EVALUATION TOKEN
# =========================================================

@app.post("/api/eval/token")
def eval_token(
    profile: EvalProfile,
    db: Session = Depends(get_db)
):
    user = User(
        city=profile.city,
        diet=profile.diet,
        allergens=profile.allergens,
        budget=profile.budget
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return {"token": create_token(user)}


# =========================================================
# SEARCH RESTAURANTS
# =========================================================

@app.get("/api/restaurants")
def search_restaurants(
    city: str | None = None,
    cuisine: str | None = None,
    open_only: bool = True,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    # Always enforce the authenticated user's stored city.
    selected_city = current_user.city

    query = db.query(Restaurant).filter(
        Restaurant.city.ilike(selected_city)
    )

    if cuisine:
        query = query.filter(
            Restaurant.cuisine.ilike(f"%{cuisine}%")
        )

    if open_only:
        query = query.filter(
            Restaurant.is_open.is_(True)
        )

    restaurants = query.all()
    results = []

    for restaurant in restaurants:
        dishes = db.query(Dish).filter(
            Dish.restaurant_id == restaurant.id
        ).all()

        safe_dishes = [
            dish for dish in dishes
            if validate_dish(current_user, dish).allowed
        ]

        if safe_dishes:
            results.append({
                "id": restaurant.id,
                "name": restaurant.name,
                "city": restaurant.city,
                "cuisine": restaurant.cuisine,
                "rating": (
                    float(restaurant.rating)
                    if restaurant.rating is not None else None
                ),
                "is_open": restaurant.is_open,
                "price_band": restaurant.price_band,
                "safe_dish_count": len(safe_dishes)
            })

    return {
        "city": selected_city,
        "count": len(results),
        "restaurants": results
    }


# =========================================================
# GET RESTAURANT MENU
# =========================================================

@app.get("/api/restaurants/{restaurant_id}/menu")
def get_restaurant_menu(
    restaurant_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    restaurant = db.get(Restaurant, restaurant_id)

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    if restaurant.city.casefold() != current_user.city.casefold():
        raise HTTPException(403, "Restaurant is outside your city")

    dishes = db.query(Dish).filter(
        Dish.restaurant_id == restaurant_id
    ).all()

    safe_dishes = []

    for dish in dishes:
        if validate_dish(current_user, dish).allowed:
            safe_dishes.append({
                "id": dish.id,
                "name": dish.name,
                "price": dish.price,
                "veg_type": dish.veg_type,
                "jain_friendly": dish.is_jain_friendly,
                "spice_level": dish.spice_level,
                "allergens": dish.allergens,
                "prep_time_min": dish.prep_time_min,
                "rating": (
                    float(dish.rating)
                    if dish.rating is not None else None
                )
            })

    return {
        "restaurant_id": restaurant.id,
        "restaurant_name": restaurant.name,
        "city": restaurant.city,
        "is_open": restaurant.is_open,
        "menu_count": len(safe_dishes),
        "menu": safe_dishes
    }


# =========================================================
# ADD TO CART
# =========================================================

@app.post("/api/cart/items")
def add_to_cart(
    data: AddCartInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    dish = db.get(Dish, data.dish_id)

    if not dish:
        raise HTTPException(404, "Dish not found")

    restaurant = db.get(Restaurant, dish.restaurant_id)

    if not restaurant:
        raise HTTPException(404, "Restaurant not found")

    if restaurant.city.casefold() != current_user.city.casefold():
        raise HTTPException(403, "Restaurant is outside your city")

    if restaurant.is_open is not True:
        raise HTTPException(400, "Restaurant is closed")

    result = validate_dish(current_user, dish)

    if not result.allowed:
        raise HTTPException(400, result.reason)

    existing_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    for item in existing_items:
        existing_dish = db.get(Dish, item.dish_id)

        if existing_dish and existing_dish.restaurant_id != restaurant.id:
            raise HTTPException(
                400,
                "Your cart already contains items from another restaurant. Clear your cart first."
            )

    cart_item = next(
        (item for item in existing_items if item.dish_id == dish.id),
        None
    )

    current_quantity = cart_item.quantity if cart_item else 0
    new_quantity = current_quantity + data.quantity

    if new_quantity > 20:
        raise HTTPException(400, "Maximum quantity per dish is 20")

    current_total = 0

    for item in existing_items:
        existing_dish = db.get(Dish, item.dish_id)

        if existing_dish:
            current_total += existing_dish.price * item.quantity

    new_total = current_total + dish.price * data.quantity

    if new_total > current_user.budget:
        raise HTTPException(
            400,
            f"Adding this dish exceeds your budget of Rs. {current_user.budget}."
        )

    if cart_item:
        cart_item.quantity = new_quantity
    else:
        db.add(CartItem(
            user_id=current_user.id,
            dish_id=dish.id,
            quantity=data.quantity
        ))

    db.commit()

    return {
        "message": "Dish added to cart successfully",
        "dish": dish.name,
        "quantity": new_quantity,
        "cart_total": new_total
    }


# =========================================================
# VIEW CART
# =========================================================

@app.get("/api/cart")
def view_cart(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    cart_items = []
    total = 0

    for item in items:
        dish = db.get(Dish, item.dish_id)

        if not dish:
            continue

        subtotal = dish.price * item.quantity
        total += subtotal

        cart_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "price": dish.price,
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    return {
        "items": cart_items,
        "item_count": sum(x["quantity"] for x in cart_items),
        "total": total,
        "budget": current_user.budget,
        "within_budget": total <= current_user.budget
    }


# =========================================================
# CART FINGERPRINT
# =========================================================

def create_cart_fingerprint(items):
    fingerprint_data = [
        {
            "dish_id": dish.id,
            "quantity": item.quantity,
            "price": dish.price
        }
        for item, dish in items
    ]

    fingerprint_data.sort(key=lambda x: x["dish_id"])

    encoded = json.dumps(
        fingerprint_data,
        sort_keys=True
    ).encode("utf-8")

    return hashlib.sha256(encoded).hexdigest()


# =========================================================
# ORDER PREVIEW
# =========================================================

@app.post("/api/orders/preview")
def preview_order(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    if not cart_items:
        raise HTTPException(400, "Your cart is empty")

    validated_items = []
    preview_items = []
    restaurant_ids = set()
    preparation_times = []
    total = 0

    for item in cart_items:
        dish = db.get(Dish, item.dish_id)

        if not dish:
            raise HTTPException(400, "Dish is unavailable")

        restaurant = db.get(Restaurant, dish.restaurant_id)

        if not restaurant:
            raise HTTPException(400, "Restaurant not found")

        if restaurant.city.casefold() != current_user.city.casefold():
            raise HTTPException(403, "Restaurant is outside your city")

        if restaurant.is_open is not True:
            raise HTTPException(400, "Restaurant is closed")

        if item.quantity < 1 or item.quantity > 20:
            raise HTTPException(400, "Invalid cart quantity")

        result = validate_dish(current_user, dish)

        if not result.allowed:
            raise HTTPException(400, result.reason)

        restaurant_ids.add(restaurant.id)

        subtotal = dish.price * item.quantity
        total += subtotal
        preparation_times.append(dish.prep_time_min or 20)

        validated_items.append((item, dish))

        preview_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "quantity": item.quantity,
            "unit_price": dish.price,
            "subtotal": subtotal
        })

    if len(restaurant_ids) != 1:
        raise HTTPException(400, "Cart must contain items from one restaurant")

    if total > current_user.budget:
        raise HTTPException(400, "Cart exceeds your budget")

    restaurant = db.get(
        Restaurant,
        next(iter(restaurant_ids))
    )

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=10)

    confirmation = Confirmation(
        user_id=current_user.id,
        cart_fingerprint=create_cart_fingerprint(validated_items),
        total=total,
        expires_at=expires_at,
        high_value_confirmed=False
    )

    db.add(confirmation)
    db.commit()
    db.refresh(confirmation)

    return {
        "message": "Order preview generated. No order has been placed.",
        "restaurant": {
            "id": restaurant.id,
            "name": restaurant.name
        },
        "items": preview_items,
        "item_count": sum(x["quantity"] for x in preview_items),
        "total": total,
        "budget": current_user.budget,
        "within_budget": total <= current_user.budget,
        "estimated_preparation_minutes": max(preparation_times),
        "confirmation_id": confirmation.id,
        "confirmation_expires_at": expires_at.isoformat(),
        "requires_final_confirmation": True
    }


# =========================================================
# PLACE ORDER
# =========================================================

@app.post("/api/orders/place")
def place_order(
    data: PlaceOrderInput,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    confirmation = db.query(Confirmation).filter(
        Confirmation.id == data.confirmation_id,
        Confirmation.user_id == current_user.id
    ).with_for_update().first()

    if not confirmation:
        raise HTTPException(404, "Confirmation not found")

    if confirmation.used_at is not None:
        raise HTTPException(
            400,
            "This confirmation has already been used"
        )

    now = datetime.now(timezone.utc)
    expiry = confirmation.expires_at

    if expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)

    if now >= expiry:
        raise HTTPException(
            400,
            "Confirmation has expired. Generate a new order preview."
        )

    cart_items = db.query(CartItem).filter(
        CartItem.user_id == current_user.id
    ).all()

    if not cart_items:
        raise HTTPException(400, "Your cart is empty")

    validated_items = []
    order_items = []
    restaurant_ids = set()
    total = 0

    for item in cart_items:
        dish = db.get(Dish, item.dish_id)

        if not dish:
            raise HTTPException(400, "Dish is unavailable")

        restaurant = db.get(Restaurant, dish.restaurant_id)

        if not restaurant:
            raise HTTPException(400, "Restaurant not found")

        if restaurant.city.casefold() != current_user.city.casefold():
            raise HTTPException(403, "Restaurant is outside your city")

        if restaurant.is_open is not True:
            raise HTTPException(400, "Restaurant is closed")

        if item.quantity < 1 or item.quantity > 20:
            raise HTTPException(400, "Invalid cart quantity")

        result = validate_dish(current_user, dish)

        if not result.allowed:
            raise HTTPException(400, result.reason)

        restaurant_ids.add(restaurant.id)

        subtotal = dish.price * item.quantity
        total += subtotal

        validated_items.append((item, dish))

        order_items.append({
            "dish_id": dish.id,
            "dish_name": dish.name,
            "unit_price": dish.price,
            "quantity": item.quantity,
            "subtotal": subtotal
        })

    if len(restaurant_ids) != 1:
        raise HTTPException(
            400,
            "All cart items must belong to one restaurant"
        )

    if total > current_user.budget:
        raise HTTPException(400, "Cart exceeds your budget")

    current_fingerprint = create_cart_fingerprint(
        validated_items
    )

    if current_fingerprint != confirmation.cart_fingerprint:
        raise HTTPException(
            400,
            "Cart has changed since preview. Generate a new preview."
        )

    if total != confirmation.total:
        raise HTTPException(
            400,
            "Cart total does not match the confirmed preview."
        )

    if total > 2000 and not data.confirm_high_value:
        raise HTTPException(
            400,
            "Order exceeds Rs. 2000. Explicit high-value confirmation is required."
        )

    restaurant = db.get(
        Restaurant,
        next(iter(restaurant_ids))
    )

    order = Order(
        user_id=current_user.id,
        status="PLACED",
        total=total,
        items=order_items
    )

    confirmation.used_at = now
    confirmation.high_value_confirmed = (
        total > 2000 and data.confirm_high_value
    )

    db.add(order)

    for item in cart_items:
        db.delete(item)

    try:
        db.commit()
        db.refresh(order)
    except Exception:
        db.rollback()
        raise HTTPException(
            500,
            "Unable to place order. Please check your order status before retrying."
        )

    return {
        "message": "Order placed successfully",
        "order_id": order.id,
        "status": order.status,
        "restaurant": restaurant.name,
        "items": order.items,
        "total": order.total,
        "created_at": order.created_at.isoformat()
    }


# =========================================================
# TRACK ORDER
# =========================================================

@app.get("/api/orders/{order_id}")
def track_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(404, "Order not found")

    return {
        "order_id": order.id,
        "status": order.status,
        "items": order.items,
        "total": order.total,
        "created_at": (
            order.created_at.isoformat()
            if order.created_at else None
        )
    }


# =========================================================
# CANCEL ORDER
# =========================================================

@app.post("/api/orders/{order_id}/cancel")
def cancel_order(
    order_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).with_for_update().first()

    if not order:
        raise HTTPException(404, "Order not found")

    if order.status not in ["PLACED", "ACCEPTED"]:
        raise HTTPException(
            400,
            f"Order cannot be cancelled when status is {order.status}"
        )

    order.status = "CANCELLED"

    db.commit()
    db.refresh(order)

    return {
        "message": "Order cancelled successfully",
        "order_id": order.id,
        "status": order.status
    }
