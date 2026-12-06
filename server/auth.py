from datetime import UTC, datetime, timedelta
from typing import Annotated

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from config import settings
from database import get_db

# PasswordHash.recommended() uses Argon2id, the winner of the Password Hashing
# Competition (2015) and the standard in RFC 9106 (2021).
# A new random salt is created for every password automatically, and it is stored
# inside the hash string itself, for example:
#   $argon2id$v=19$m=65536,t=3,p=4$<salt>$<hash>
# m = memory in KiB, t = number of passes, p = parallel threads.
# So we do not need bcrypt.gensalt() or b"..." bytes like in older projects.
password_hash = PasswordHash.recommended()
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/user/token")


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Create a JWT access token"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(UTC) + expires_delta
    else:
        expire = datetime.now(UTC) + timedelta(minutes=settings.access_token_expire_minutes)
    to_encode.update({"exp": expire})
    return jwt.encode(
        to_encode,
        settings.secret_key.get_secret_value(),
        algorithm=settings.algorithm
    )


def verify_access_token(token: str) -> str | None:
    """Verify a JWT access token and return the user_id if valid"""
    try:
        payload = jwt.decode(
            token,
            settings.secret_key.get_secret_value(),
            algorithms=[settings.algorithm],
            options={"require": ["exp", "sub"]},
        )
    except jwt.InvalidTokenError:
        return None
    return payload.get("sub")


def credentials_error(detail="Invalid or expired token"):
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"}
    )


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    db: Annotated[AsyncSession, Depends(get_db)]
) -> models.User:
    user_id = verify_access_token(token)
    if user_id is None:
        raise credentials_error()
    try:
        user_id_int = int(user_id)
    except (TypeError, ValueError):
        raise credentials_error()
    result = await db.execute(select(models.User).where(models.User.id == user_id_int))
    user = result.scalars().first()
    if not user:
        raise credentials_error("User not found")
    return user


CurrentUser = Annotated[models.User, Depends(get_current_user)]
