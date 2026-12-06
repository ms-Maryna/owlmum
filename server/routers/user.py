import uuid
from datetime import timedelta
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from auth import CurrentUser, create_access_token, hash_password, verify_password
from config import settings
from database import get_db
from schemas import Token, UserCreate, UserPrivate, UserUpdate

router = APIRouter()

PROFILE_PICS = Path("media/profile_pics")
MAX_PICTURE_SIZE = 2 * 1024 * 1024
# The first bytes of each allowed image type, so a renamed file is refused
IMAGE_SIGNATURES = {
    b"\xff\xd8\xff": "jpg",
    b"\x89PNG\r\n\x1a\n": "png",
}


@router.post("", response_model=UserPrivate, status_code=status.HTTP_201_CREATED)
async def create_user(user: UserCreate, db: Annotated[AsyncSession, Depends(get_db)]):
    username = user.username or uuid.uuid4().hex[:20]
    result = await db.execute(select(models.User).where(func.lower(models.User.username) == username.lower()))
    if result.scalars().first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
    result = await db.execute(select(models.User).where(func.lower(models.User.email) == user.email.lower()))
    if result.scalars().first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
    new_user = models.User(
        username=username,
        email=user.email.lower(),
        password_hash=hash_password(user.password)
    )
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    return new_user


@router.post("/token", response_model=Token)
async def login_for_access_token(form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
                                 db: Annotated[AsyncSession, Depends(get_db)]):
    # OAuth2PasswordRequestForm uses the "username" field, we treat it as the email
    result = await db.execute(
        select(models.User).where(func.lower(models.User.email) == form_data.username.lower())
    )
    user = result.scalars().first()
    # Don't reveal which one failed
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token = create_access_token(
        data={"sub": str(user.id)},
        expires_delta=timedelta(minutes=settings.access_token_expire_minutes)
    )
    return Token(access_token=access_token, token_type="bearer")


@router.get("/me", response_model=UserPrivate)
async def get_me(current_user: CurrentUser):
    return current_user


def check_owner(user_id: int, current_user: models.User):
    if user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to change this user")


@router.patch("/{user_id}", response_model=UserPrivate)
async def update_user(user_id: int, user_update: UserUpdate, current_user: CurrentUser,
                      db: Annotated[AsyncSession, Depends(get_db)]):
    check_owner(user_id, current_user)
    user = current_user
    if user_update.username is not None and user_update.username.lower() != user.username.lower():
        result = await db.execute(select(models.User).where(func.lower(models.User.username) == user_update.username.lower()))
        if result.scalars().first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")
        user.username = user_update.username
    if user_update.email is not None and user_update.email.lower() != user.email.lower():
        result = await db.execute(select(models.User).where(func.lower(models.User.email) == user_update.email.lower()))
        if result.scalars().first():
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already exists")
        user.email = user_update.email.lower()
    for field in ("full_name", "child_name", "child_age", "has_pets"):
        if field in user_update.model_fields_set:
            setattr(user, field, getattr(user_update, field))
    await db.commit()
    await db.refresh(user)
    return user


@router.post("/{user_id}/picture", response_model=UserPrivate)
async def upload_picture(user_id: int, current_user: CurrentUser,
                         db: Annotated[AsyncSession, Depends(get_db)],
                         picture: UploadFile = File(...)):
    check_owner(user_id, current_user)
    content = await picture.read(MAX_PICTURE_SIZE + 1)
    if len(content) > MAX_PICTURE_SIZE:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="The picture must be smaller than 2 MB")
    extension = next((ext for sig, ext in IMAGE_SIGNATURES.items() if content.startswith(sig)), None)
    if extension is None:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Please upload a JPG or PNG picture")

    PROFILE_PICS.mkdir(parents=True, exist_ok=True)
    filename = f"{uuid.uuid4().hex}.{extension}"
    (PROFILE_PICS / filename).write_bytes(content)
    if current_user.image_file:
        (PROFILE_PICS / current_user.image_file).unlink(missing_ok=True)
    current_user.image_file = filename
    await db.commit()
    await db.refresh(current_user)
    return current_user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    check_owner(user_id, current_user)
    if current_user.image_file:
        (PROFILE_PICS / current_user.image_file).unlink(missing_ok=True)
    await db.delete(current_user)
    await db.commit()
