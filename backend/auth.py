
import os
from datetime import datetime, timedelta, timezone

from jose import jwt, JWTError
from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session

from .models import User
from .database import get_db

SECRET = os.getenv("JWT_SECRET", "dev-only-change-me")
ALGORITHM = "HS256"


def create_token(user: User) -> str:
    payload = {
        "sub": user.id,
        "exp": datetime.now(timezone.utc) + timedelta(days=7)
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db)
):
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(status_code=401, detail="Missing bearer token")

    try:
        token = authorization.split(" ", 1)[1]
        payload = jwt.decode(token, SECRET, algorithms=[ALGORITHM])
        user_id = payload["sub"]

    except (JWTError, KeyError):
        raise HTTPException(status_code=401, detail="Invalid or expired token")

    user = db.get(User, user_id)

    if not user:
        raise HTTPException(status_code=401, detail="Unknown user")

    return user
