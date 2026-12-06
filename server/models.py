from __future__ import annotations

from datetime import UTC, datetime
from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from database import Base


class User(Base):
    __tablename__ = "user"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    email: Mapped[str] = mapped_column(String(320), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(200), nullable=False)
    image_file: Mapped[str | None] = mapped_column(String(200), nullable=True, default=None)
    full_name: Mapped[str | None] = mapped_column(String(100), nullable=True, default=None)
    child_name: Mapped[str | None] = mapped_column(String(50), nullable=True, default=None)
    child_age: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    has_pets: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                 default=lambda: datetime.now(UTC))

    device: Mapped[Device | None] = relationship(back_populates="owner", cascade="all, delete-orphan")
    readings: Mapped[list[Reading]] = relationship(back_populates="author", cascade="all, delete-orphan")
    wake_events: Mapped[list[WakeEvent]] = relationship(back_populates="owner", cascade="all, delete-orphan")

    @property
    def image_path(self) -> str:
        if self.image_file:
            return f"/media/profile_pics/{self.image_file}"
        return "/static/images/default-profile.png"


class Device(Base):
    __tablename__ = "device"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), unique=True, nullable=False)
    mode: Mapped[str] = mapped_column(String(20), nullable=False, default="motion")
    night_light_level: Mapped[int | None] = mapped_column(Integer, nullable=True, default=None)
    calibrated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    owner: Mapped[User] = relationship(back_populates="device")


class Reading(Base):
    __tablename__ = "reading"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    sensor: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[float] = mapped_column(Float, nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    date_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                     default=lambda: datetime.now(UTC), index=True)

    author: Mapped[User] = relationship(back_populates="readings")


class WakeEvent(Base):
    __tablename__ = "wake_event"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    source: Mapped[str] = mapped_column(String(20), nullable=False)
    user_id: Mapped[int] = mapped_column(ForeignKey("user.id"), nullable=False, index=True)
    date_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True),
                                                     default=lambda: datetime.now(UTC), index=True)

    owner: Mapped[User] = relationship(back_populates="wake_events")
