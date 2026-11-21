from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ReadingResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device: str
    name: str
    value: float
    datetimestamp: datetime


class AlertResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    device: str
    message: str
    datetimestamp: datetime
