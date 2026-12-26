# Architecture

## Diagram

```mermaid
flowchart TD
    W[Web chat page] --> A[Genie Agent API: FastAPI and Gemini loop]
    A -->|MCP over Streamable HTTP| M[MCP Server]
    X[External MCP client] -->|Streamable HTTP| M
    M --> C[Commerce API: FastAPI]
    C --> D[(PostgreSQL on Neon)]
    A -.->|profile token only| C
```

Genie and external MCP clients use the same MCP tools for all food-ordering operations. The one direct call from the agent service to the Commerce API is `/token`, which creates a demo profile for the web page.

## Data model
Users hold a city, diet, allergens and budget. They own carts, confirmations and orders. Dishes belong to restaurants. A confirmation binds a user to a cart fingerprint, total, expiry and one-time-use state.

## Safety boundaries
`backend/guardrails.py` checks diet and allergens. The Commerce API enforces the budget and revalidates before changes. Placing an order requires a valid preview confirmation, and totals over ₹2,000 need a separate confirmation. The agent places an order only after the user replies yes.

## Trade-offs

| Choice | Benefit | Cost |
|---|---|---|
| Three separate services | Clear boundaries; MCP is usable by other clients | More network hops and slower cold starts |
| Free Render and Neon plans | No cost | Services sleep after inactivity; usage limits apply |
| Chat history in memory | Simple | Lost on restart; does not scale past one instance |
| Passwordless demo profiles | Easy to evaluate | Not real authentication; anyone can create a profile |
| Custom agent loop | Direct control over order confirmation | More code to maintain |

## Limitations
Delivery ETA is not implemented; menus show preparation time only.
