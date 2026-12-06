from __future__ import annotations
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=20)
    email: EmailStr = Field(max_length=320)


class UserCreate(BaseModel):
    email: EmailStr = Field(max_length=320)
    username: str | None = Field(default=None, min_length=3, max_length=20)
    password: str = Field(min_length=10)


class UserPublic(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str
    image_file: str | None
    image_path: str


class UserPrivate(UserPublic):
    email: EmailStr = Field(max_length=320)
    full_name: str | None
    child_name: str | None
    child_age: int | None
    has_pets: bool


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=3, max_length=20)
    email: EmailStr | None = Field(default=None, max_length=320)
    full_name: str | None = Field(default=None, max_length=100)
    child_name: str | None = Field(default=None, max_length=50)
    child_age: int | None = Field(default=None, ge=0, le=18)
    has_pets: bool | None = None


class Token(BaseModel):
    access_token: str
    token_type: str


class DevicePair(BaseModel):
    name: str = Field(min_length=3, max_length=50, pattern=r"^[a-z0-9_-]+$")


class DeviceSettingsUpdate(BaseModel):
    mode: Literal["motion", "night_light"]


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    mode: str
    night_light_level: int | None
    calibrated_at: datetime | None


class MoonlightCommand(BaseModel):
    on: bool


class ReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sensor: str
    content: float
    user_id: int
    date_timestamp: datetime


class WakeEventResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    source: str
    date_timestamp: datetime
