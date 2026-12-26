import os

import httpx
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel, Field

from .genie import agent

app = FastAPI(title="Twiggy Genie Agent", version="1.0.0")

security = HTTPBearer(auto_error=False)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    session_id: str = Field(default="default", max_length=100)


PAGE = """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Twiggy Genie</title>
<style>
body{font-family:system-ui,sans-serif;max-width:640px;margin:auto;padding:16px}
#log div{white-space:pre-wrap;padding:10px;margin:8px 0;border-radius:8px;background:#f2f2f2;color:#111}
#log div.me{background:#ffe6cc}
#bar{display:flex;gap:8px}input{flex:1;padding:10px}button,select{padding:10px}
</style></head><body>
<h1>Twiggy Genie</h1>
<p>Demo food-ordering assistant. The first reply can take a few minutes while free servers wake up.</p>
<p><select id="city"><option>Hyderabad</option><option>Bengaluru</option><option>Mumbai</option><option>Delhi</option><option>Chennai</option><option>Pune</option></select>
<select id="diet"><option value="veg">Vegetarian</option><option value="jain">Jain</option><option value="eggetarian">Eggetarian</option><option value="nonveg">Non-veg</option></select></p>
<div id="log"></div>
<div id="bar"><input id="msg" maxlength="2000" placeholder="Show me some restaurants"><button id="send">Send</button></div>
<script>
const $ = id => document.getElementById(id);
const session = "web-" + Math.random().toString(36).slice(2);
let token = null;
function add(text, cls) {
  const d = document.createElement("div");
  d.textContent = text; d.className = cls || ""; $("log").appendChild(d); d.scrollIntoView();
  return d;
}
async function post(url, body, headers) {
  const r = await fetch(url, {method: "POST", headers: {"Content-Type": "application/json", ...headers}, body: JSON.stringify(body)});
  if (!r.ok) throw new Error(r.status);
  return r.json();
}
async function send() {
  const message = $("msg").value.trim();
  if (!message || $("send").disabled) return;
  $("msg").value = ""; add(message, "me");
  const out = add("Thinking...");
  $("send").disabled = true;
  try {
    if (!token) {
      token = (await post("/token", {city: $("city").value, diet: $("diet").value})).token;
      $("city").disabled = $("diet").disabled = true;
    }
    out.textContent = (await post("/chat", {message, session_id: session}, {Authorization: "Bearer " + token})).reply;
  } catch (e) {
    out.textContent = "Something went wrong. The servers may still be waking up, so please try again in a minute.";
  }
  $("send").disabled = false;
}
$("send").onclick = send;
$("msg").onkeydown = e => { if (e.key === "Enter") send(); };
</script></body></html>"""


class Profile(BaseModel):
    city: str
    diet: str


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


@app.post("/token")
async def token(profile: Profile):
    api = os.getenv("COMMERCE_API_URL", "http://127.0.0.1:8000").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=90.0) as client:
            response = await client.post(f"{api}/api/eval/token", json=profile.model_dump())
            response.raise_for_status()
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Commerce API unavailable")
    return response.json()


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