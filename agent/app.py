from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from .genie import agent

app = FastAPI(title="Twiggy Genie Agent", version="1.0.0")

security = HTTPBearer(auto_error=False)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(default="default", max_length=100)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat")
async def chat(
    body: ChatRequest,
    credentials: HTTPAuthorizationCredentials | None = Depends(security)
):
    if not credentials:
        raise HTTPException(
            status_code=401,
            detail="Missing bearer token"
        )

    token = credentials.credentials

    reply = await agent.run(
        message=body.message,
        token=token,
        session_id=body.session_id
    )

    return {
        "reply": reply,
        "session_id": body.session_id
    }