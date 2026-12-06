from typing import Annotated
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

import models
from auth import CurrentUser
from database import get_db
from schemas import ReadingResponse

router = APIRouter()


@router.get("", response_model=list[ReadingResponse])
async def get_my_readings(current_user: CurrentUser, db: Annotated[AsyncSession, Depends(get_db)],
                          limit: int = 100, start: datetime | None = None, end: datetime | None = None):
    if start is not None or end is not None:
        if start is None or end is None or start.tzinfo is None or end.tzinfo is None or not timedelta(0) < end - start <= timedelta(hours=25):
            raise HTTPException(status_code=400, detail="Select a valid day")
        result = await db.execute(
            select(models.Reading).where(models.Reading.user_id == current_user.id,
                models.Reading.date_timestamp >= start, models.Reading.date_timestamp < end)
            .order_by(models.Reading.date_timestamp.asc())
        )
        return result.scalars().all()
    result = await db.execute(
        select(models.Reading)
        .where(models.Reading.user_id == current_user.id)
        .order_by(models.Reading.date_timestamp.desc())
        .limit(min(max(limit, 1), 500))
    )
    return result.scalars().all()
