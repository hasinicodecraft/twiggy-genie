# Twiggy Genie — AI-Powered Food Ordering Assistant
## Live Demo

https://twiggy-agent-d8hx.onrender.com

Free hosting: the first reply can take a few minutes while the services wake up. Orders are demo orders.

Twiggy Genie is an AI-powered food-ordering assistant that uses natural-language conversations to help users discover restaurants, browse menus, manage carts, preview orders, place orders, track orders, and cancel orders.

## Project Status

The core application has been implemented and tested. The current evaluation result is **20 passing tests out of 25 (80%)**.

## Architecture

The application consists of four main components:

1. **Commerce API:** FastAPI backend for restaurant discovery, menus, carts, confirmations, and orders.
2. **Genie Agent:** Gemini-powered agent that understands user requests and coordinates MCP tools.
3. **MCP Server:** Streamable HTTP server exposing commerce operations as MCP tools.
4. **PostgreSQL:** Database for persistent application data.

## Features

- Restaurant discovery by city and cuisine.
- Restaurant menu browsing.
- Cart management and quantity validation.
- Order preview before placement.
- Confirmation-based order placement.
- High-value order confirmation for orders above ₹2,000.
- Order tracking and cancellation.
- Diet, allergen, and budget restrictions.
- Authenticated API and MCP tool operations.

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Gemini API (`google-genai`)
- Model Context Protocol (MCP)
- HTTPX
- Pydantic
- Uvicorn

## Project Structure

```text
twiggy-genie/
├── agent/
├── backend/
├── mcp_server/
├── evaluation/
├── twiggy_genie_v1/
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
├── docker-compose.yml
└── requirements.txt
```

## Local Setup

1. Clone the repository:
   `git clone https://github.com/hasinicodecraft/twiggy-genie.git`

2. Enter the project directory:
   `cd twiggy-genie`

3. Create and activate a Python virtual environment.

4. Install dependencies:
   `pip install -r requirements.txt`

5. Copy `.env.example` to `.env` and configure the required database credentials, Gemini API key, and a strong JWT secret.

6. Start PostgreSQL and run the three application components using their respective entry points:
   - Commerce API: `backend.main:app`
   - MCP Server: `mcp_server.server`
   - Genie Agent API: `agent.app:app`

Never commit `.env` or real credentials.

## API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Health check |
| POST | `/api/eval/token` | Generate evaluation token |
| GET | `/api/restaurants` | Search restaurants |
| GET | `/api/restaurants/{restaurant_id}/menu` | View menu |
| POST | `/api/cart/items` | Add items to cart |
| GET | `/api/cart` | View cart |
| POST | `/api/orders/preview` | Preview order |
| POST | `/api/orders