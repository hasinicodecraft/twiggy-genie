# Twiggy Genie

Twiggy Genie is an AI-powered food ordering assistant built using Python, FastAPI, Gemini, MCP tools, and PostgreSQL.

It helps users discover restaurants, explore menus, find food matching dietary preferences, manage carts, preview orders, and place orders with explicit confirmation.

## Tech Stack

- **Language:** Python
- **Backend:** FastAPI
- **AI Model:** Google Gemini
- **Tool Integration:** Model Context Protocol (MCP)
- **Database:** PostgreSQL
- **API Documentation:** Swagger UI

## Features

- Search restaurants by city and food preferences.
- Explore restaurant menus and dish details.
- Support vegetarian, eggetarian, and non-vegetarian preferences.
- Handle Jain-friendly food preferences and allergen restrictions.
- Add dishes to the cart and view cart details.
- Preview orders before placing them.
- Require explicit confirmation before order placement.
- Apply additional confirmation safeguards for high-value orders.
- Track and cancel orders through supported tools.
- Use bounded agent execution and tool calls.
- Treat restaurant descriptions as untrusted data to reduce prompt-injection risks.

## Architecture

The application uses three main services:

1. **Commerce API (port 8000):** Handles restaurant, menu, cart, and order operations.
2. **MCP Server (port 8001):** Exposes commerce operations as tools for the AI agent.
3. **Genie Agent API (port 8002):** Processes user requests using Gemini and the available MCP tools.

PostgreSQL stores restaurant, dish, user, cart, and order-related data.

## Project Structure

```text
twiggy-genie-ai/
├── agent/
├── backend/
├── evaluation/
├── mcp_server/
├── twiggy_genie_v1/
├── .env.example
├── .gitignore
├── ARCHITECTURE.md
├── docker-compose.yml
└── requirements.txt
```

## Local Setup

### Requirements

- Python 3.13 or later
- PostgreSQL
- Google Gemini API key

### Installation

Clone the repository:

```bash
git clone https://github.com/hasinicodecraft/twiggy-genie.git
cd twiggy-genie
```

Create and activate a virtual environment:

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create your local environment file using `.env.example` as a template. Update it with your own database connection details, JWT secret, and Gemini API key.

**Never commit your actual `.env` file or API keys.**

Configure PostgreSQL and initialize the database and dataset using the project's backend initialization and import scripts.

## API Endpoints

The application exposes API documentation through Swagger UI.

| Service | Local URL |
|---|---|
| Commerce API | `http://localhost:8000/docs` |
| MCP Server | `http://localhost:8001/mcp` |
| Genie Agent API | `http://localhost:8002/docs` |

## Evaluation

The project includes an evaluation suite in the `evaluation/` directory.

The latest recorded evaluation achieved **20 passing tests out of 25 (80%)**. Some dietary restriction and recommendation scenarios remain areas for improvement.

## Dataset

The project uses the provided Twiggy Genie dataset, containing:

- 120 restaurants across six Indian cities.
- 3,000 dishes.
- Sample user intents for evaluating agent behaviour.

The dataset is available in the `twiggy_genie_v1/` directory.

## AI Usage

Google Gemini is used as the runtime language model for interpreting user requests and coordinating available tools.

AI assistance was also used during development for code drafting, debugging, and documentation. The implementation was tested and evaluated as part of the project development process.

## Project Repository

[GitHub – Twiggy Genie](https://github.com/hasinicodecraft/twiggy-genie)