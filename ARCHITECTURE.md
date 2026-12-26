# Architecture

User
 |
 v
Genie Agent API (FastAPI)
 |
 v
Custom Agent Loop (Gemini)
 |
 v
MCP Client
 |
 v
Streamable HTTP MCP Server
 |
 v
Commerce API
 |
 v
PostgreSQL

External MCP Client
 |
 v
Streamable HTTP MCP Server

Genie and external MCP clients invoke the same MCP tools. Genie must not call commerce endpoints directly.

## Data model
Users own carts, confirmations, and orders. Dishes belong to restaurants. Confirmations bind a user to a cart fingerprint, total, expiry, and one-time-use state.

## Safety boundaries
`backend/guardrails.py` is the enforcement point for diet, allergens, quantity, and restaurant availability. The commerce API revalidates on every mutation. `place_order` additionally checks confirmation ownership, expiry, single-use state, cart fingerprint, and `confirm_high_value` for totals over ₹2,000.

## ETA
When no delivery address exists, use a configured default coordinate for the user's city (prefer dataset README coordinates if supplied), then estimate travel time from restaurant coordinates and a documented average speed. This is a fallback estimate, not live traffic.
