# Twiggy Genie

AI-first food ordering with a commerce API, a remote Streamable HTTP MCP server, and Genie using the same MCP tools.

## Status
Initial scaffold. Dataset import, full commerce routes, MCP transport/auth hardening, agent MCP client, UI, and evaluation suite are not yet complete.

## Run locally
1. Copy `.env.example` to `.env` and set a strong `JWT_SECRET`.
2. Start PostgreSQL: `docker compose up -d db`
3. Install: `pip install -r requirements.txt`
4. Run API: `uvicorn backend.main:app --reload`
5. Run MCP: `python -m mcp_server.server`

## Evaluation token
`POST /api/eval/token` accepts:
```json
{"diet":"veg","allergens":["peanuts"],"city":"Hyderabad","budget":500}
```
It creates a fresh user and returns `{"token":"..."}`. Use the token as a Bearer credential when invoking MCP tools.

## ETA assumption
The evaluation token supplies a city, not a street address. Unless the dataset README provides a city reference coordinate, ETA calculations will use a documented default point for that city and a configurable average travel speed. This is an approximation, not live traffic routing.

## Safety
All cart/order mutations must pass backend guardrails. Egg-only dishes are eligible for eggetarian users only when the source data explicitly distinguishes them from meat; otherwise non-vegetarian-classified dishes are blocked. Missing allergen data fails closed for users with declared allergens. `place_order` must reject totals above ₹2,000 unless `confirm_high_value=true`, and still requires a valid, unused, unexpired confirmation ID bound to the user's cart.

## AI usage log
AI assistance is used for implementation support and code review. The project owner must review, test, and understand all submitted code.
