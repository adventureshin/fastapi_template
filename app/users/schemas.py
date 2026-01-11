from datetime import datetime, date
from enum import Enum
from typing import Optional

from fastapi_camelcase import CamelModel
from pydantic import BaseModel

from app.core.schemas import BaseSchema


class GenderEnum(str, Enum):
    FEMALE = "F"
    MALE = "M"
    NON = "N"


class TokenSchema(CamelModel):
    access_token: str
    refresh_token: str
    expires: datetime


# 남들이 보는 유저 정보
class UserShortSchema(BaseSchema):
    name: str
    gender: GenderEnum
    birth_date: date
    profile_key: Optional[str] = None
    profile_thumbnail_key: Optional[str] = None


class UserSchema(UserShortSchema):
    region_code: str
    phone_number: str
    is_active: bool
    is_superuser: bool
    utc_offset_minutes: int
    pending_notification_count: int = 0
    following_count: int = 0
    follower_count: int = 0


class UserCreateSchema(BaseModel):
    name: str
    region_code: str
    gender: GenderEnum
    birth_date: date
    phone_number: str
    utc_offset_minutes: int
    profile_key: Optional[str] = None
    profile_thumbnail_key: Optional[str] = None
    is_active: bool = True
    is_superuser: bool = False


class UserUpdateSchema(BaseModel):
    is_active: Optional[bool] = None
    phone_number: Optional[str] = None
    profile_key: Optional[str] = None
    profile_thumbnail_key: Optional[str] = None


class UserCreateRequestSchema(UserCreateSchema):
    name: str
