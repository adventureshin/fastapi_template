from datetime import datetime

from fastapi_camelcase import CamelModel
from pydantic import BaseModel


class JustResponse(BaseModel):
    message: str = "success"


class BaseSchema(CamelModel):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
