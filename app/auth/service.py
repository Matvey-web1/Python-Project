import os
import secrets
from datetime import datetime, timedelta, timezone
from typing import Annotated

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerificationError
from fastapi import Depends, HTTPException, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db import cache, get_db
from app.models import User

DB = Annotated[Session, Depends(get_db)]
bearer = OAuth2PasswordBearer(tokenUrl="/auth/login")
hasher = PasswordHasher()
dummy = hasher.hash(secrets.token_hex(16))
secret = os.getenv("JWT_SECRET") or secrets.token_hex(48)
if len(secret) < 32:
    raise RuntimeError("JWT_SECRET должен содержать минимум 32 символа")


def register(db, data):
    user = User(email=data.email.lower(), password_hash=hasher.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Почта уже зарегистрирована")
    return user


def limit_login(request: Request):
    key = "login:" + request.client.host
    # INCR и установка TTL выполняются атомарно во всех процессах API.
    hits, ttl = cache.eval(
        """
    local n=redis.call('INCR',KEYS[1])
    if n==1 then redis.call('EXPIRE',KEYS[1],60) end
    return {n,redis.call('TTL',KEYS[1])}
    """,
        1,
        key,
    )
    if hits > 10:
        raise HTTPException(
            429,
            "Слишком много попыток. Попробуйте через минуту.",
            headers={"Retry-After": str(max(1, ttl))},
        )


def login(db, email, password):
    user = db.scalar(select(User).where(User.email == email.strip().lower()))
    try:
        hasher.verify(user.password_hash if user else dummy, password)
    except VerificationError:
        raise HTTPException(401, "Неверная почта или пароль")
    if not user:
        raise HTTPException(401, "Неверная почта или пароль")
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user.id), "iat": now, "exp": now + timedelta(hours=2)}
    return {"access_token": jwt.encode(payload, secret, algorithm="HS256")}


def current(db: DB, token: Annotated[str, Depends(bearer)]):
    try:
        payload = jwt.decode(
            token,
            secret,
            algorithms=["HS256"],
            options={"require": ["sub", "exp", "iat"]},
        )
        user = db.get(User, int(payload["sub"]))
    except (jwt.InvalidTokenError, ValueError, TypeError):
        user = None
    if not user:
        raise HTTPException(
            401, "Войдите в аккаунт", headers={"WWW-Authenticate": "Bearer"}
        )
    return user


Customer = Annotated[User, Depends(current)]


def admin(user: Customer):
    if user.role != "admin":
        raise HTTPException(403, "Требуются права администратора")
    return user


Admin = Annotated[User, Depends(admin)]
