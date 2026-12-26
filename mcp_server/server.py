"""Twiggy Genie MCP server.
All tools call the same authenticated commerce API used by Genie.
"""

import os
import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# Load project environment variables
load_dotenv()

API = os.getenv(
    "COMMERCE_API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")


# Hosts such as Render provide PORT and need the server on 0.0.0.0.
mcp = FastMCP(
    "Twiggy Genie",
    stateless_http=True,
    host="0.0.0.0" if os.getenv("PORT") else "127.0.0.1",
    port=int(os.getenv("PORT", "8001")),
)


async def api(method: str, path: str, token: str, payload=None, params=None):
    """Call the authenticated commerce backend."""

    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.request(
            method=method,
            url=f"{API}/api{path}",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
            params=params
        )

        response.raise_for_status()
        return response.json()


@mcp.tool()
async def search_restaurants(
    token: str,
    city: str,
    cuisine: str | None = None,
    max_price: int | None = None,
    min_rating: float | None = None,
    max_eta_min: int | None = None
) -> dict:
    """Search open restaurants in the user's city and optionally filter by cuisine and rating."""

    result = await api(
        "GET",
        "/restaurants",
        token,
        params={
            "city": city,
            "cuisine": cuisine,
            "open_only": True
        }
    )

    restaurants = result.get("restaurants", [])

    if min_rating is not None:
        restaurants = [
            r for r in restaurants
            if r.get("rating") is not None
            and r["rating"] >= min_rating
        ]

    result["restaurants"] = restaurants
    result["count"] = len(restaurants)

    unsupported = []

    if max_price is not None:
        unsupported.append(
            "max_price: backend currently exposes price_band, "
            "not a numeric price filter"
        )

    if max_eta_min is not None:
        unsupported.append(
            "max_eta_min: backend does not currently calculate restaurant ETA"
        )

    if unsupported:
        result["unsupported_filters"] = unsupported

    return result


@mcp.tool()
async def get_menu(token: str, restaurant_id: str) -> dict:
    """Get the safe menu of a restaurant."""

    return await api(
        "GET",
        f"/restaurants/{restaurant_id}/menu",
        token
    )


@mcp.tool()
async def add_to_cart(
    token: str,
    dish_id: str,
    quantity: int = 1
) -> dict:
    """Add a dish to the authenticated user's cart."""

    if quantity < 1 or quantity > 20:
        raise ValueError("Quantity must be between 1 and 20.")

    return await api(
        "POST",
        "/cart/items",
        token,
        {
            "dish_id": dish_id,
            "quantity": quantity
        }
    )


@mcp.tool()
async def view_cart(token: str) -> dict:
    """View the authenticated user's cart."""

    return await api(
        "GET",
        "/cart",
        token
    )


@mcp.tool()
async def preview_order(token: str) -> dict:
    """Generate an order preview. This does not place an order."""

    return await api(
        "POST",
        "/orders/preview",
        token
    )


@mcp.tool()
async def place_order(
    token: str,
    confirmation_id: str,
    confirm_high_value: bool = False
) -> dict:
    """Place an order using a valid, unused preview confirmation.
    Orders above Rs. 2000 require explicit high-value confirmation.
    """

    return await api(
        "POST",
        "/orders/place",
        token,
        {
            "confirmation_id": confirmation_id,
            "confirm_high_value": confirm_high_value
        }
    )


@mcp.tool()
async def track_order(
    token: str,
    order_id: str
) -> dict:
    """Track an order belonging to the authenticated user."""

    return await api(
        "GET",
        f"/orders/{order_id}",
        token
    )


@mcp.tool()
async def cancel_order(
    token: str,
    order_id: str
) -> dict:
    """Cancel an order when its current status allows cancellation."""

    return await api(
        "POST",
        f"/orders/{order_id}/cancel",
        token
    )


if __name__ == "__main__":
    mcp.run(transport="streamable-http")