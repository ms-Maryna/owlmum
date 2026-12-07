import time
from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from auth import CurrentUser
from database import get_db
from live import device_state, mqtt, public_state
from schemas import DevicePair, DeviceResponse, DeviceSettingsUpdate, MoonlightCommand, WakeEventResponse

router = APIRouter()


def send_command(topic, payload):
    # If the server is not connected to the MQTT broker, tell the user nicely
    try:
        mqtt.publish(topic, payload)
    except (AttributeError, OSError):
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                            detail="OwlMum cannot reach your device right now. Please try again later.")


async def get_my_device(user: models.User, db: AsyncSession) -> models.Device:
    result = await db.execute(select(models.Device).where(models.Device.user_id == user.id))
    device = result.scalars().first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No device connected yet")
    return device


@router.get("", response_model=DeviceResponse)
async def get_device(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    return await get_my_device(current_user, db)


@router.put("", response_model=DeviceResponse)
async def pair_device(pair: DevicePair, current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    result = await db.execute(select(models.Device).where(models.Device.name == pair.name))
    existing = result.scalars().first()
    if existing and existing.user_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="This device is already connected to another account")
    result = await db.execute(select(models.Device).where(models.Device.user_id == current_user.id))
    device = result.scalars().first()
    if device:
        device.name = pair.name
    else:
        mode = "night_light" if current_user.has_pets else "motion"
        device = models.Device(name=pair.name, user_id=current_user.id, mode=mode)
        db.add(device)
    await db.commit()
    await db.refresh(device)
    return device


@router.patch("/settings", response_model=DeviceResponse)
async def update_settings(update: DeviceSettingsUpdate, current_user: CurrentUser,
                          db: Annotated[AsyncSession, Depends(get_db)]):
    device = await get_my_device(current_user, db)
    device.mode = update.mode
    await db.commit()
    await db.refresh(device)
    return device


@router.delete("", status_code=status.HTTP_204_NO_CONTENT)
async def disconnect_device(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    """Free the device so it can be connected to another account.
    The user's saved readings and wake ups stay in their account."""
    device = await get_my_device(current_user, db)
    await db.delete(device)
    await db.commit()


@router.get("/live")
async def get_live(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    device = await get_my_device(current_user, db)
    return public_state(device)


@router.post("/calibrate")
async def calibrate(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)]):
    device = await get_my_device(current_user, db)
    send_command(f"commands/{device.name}/calibrate", "start")
    state = device_state(device.name)
    state["calibrating"] = True
    state["calibration_started"] = time.time()
    state["calibration_result"] = None
    return {"status": "measuring"}


@router.post("/moonlight")
async def moonlight(command: MoonlightCommand, current_user: CurrentUser,
                    db: Annotated[AsyncSession, Depends(get_db)]):
    device = await get_my_device(current_user, db)
    send_command(f"commands/{device.name}/moonlight", "on" if command.on else "off")
    return {"status": "sent"}


@router.get("/wake-events", response_model=list[WakeEventResponse])
async def wake_events(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)], hours: int = 12, start: datetime | None = None, end: datetime | None = None):
    if start is not None or end is not None:
        if start is None or end is None or start.tzinfo is None or end.tzinfo is None or not timedelta(0) < end - start <= timedelta(hours=25):
            raise HTTPException(status_code=400, detail="Select a valid day")
        result = await db.execute(select(models.WakeEvent).where(
            models.WakeEvent.user_id == current_user.id, models.WakeEvent.date_timestamp >= start,
            models.WakeEvent.date_timestamp < end).order_by(models.WakeEvent.date_timestamp.asc()))
        return result.scalars().all()
    since = datetime.now(UTC) - timedelta(hours=min(max(hours, 1), 24 * 30))
    result = await db.execute(
        select(models.WakeEvent)
        .where(models.WakeEvent.user_id == current_user.id, models.WakeEvent.date_timestamp >= since)
        .order_by(models.WakeEvent.date_timestamp.desc())
    )
    return result.scalars().all()
