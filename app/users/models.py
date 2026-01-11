from typing import Optional
from urllib.parse import urljoin
from datetime import datetime

from sqlalchemy import Boolean, String, Integer, VARCHAR, DATE
from sqlalchemy.orm import mapped_column, Mapped
from sqlalchemy_utils import ChoiceType

from app.core.config import settings
from app.core.models import BaseModel
from app.users.schemas import GenderEnum


class User(BaseModel):
    name: Mapped[str] = mapped_column(String, index=True)
    region_code: Mapped[str] = mapped_column(VARCHAR(5), nullable=False)
    gender: Mapped[GenderEnum] = mapped_column(
        ChoiceType(GenderEnum, impl=VARCHAR(3)),
        nullable=False,
        default=GenderEnum.NON,
        server_default=GenderEnum.NON,
    )
    birth_date: Mapped[datetime] = mapped_column(DATE, nullable=False)
    phone_number: Mapped[str] = mapped_column(
        String, index=True, nullable=False, unique=True
    )
    utc_offset_minutes: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, default=True, nullable=False, server_default="1"
    )
    is_superuser: Mapped[bool] = mapped_column(
        Boolean, default=False, nullable=False, server_default="0"
    )
    profile_key: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    profile_thumbnail_key: Mapped[Optional[str]] = mapped_column(String, nullable=True)

    # META
    pending_notification_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    following_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )
    follower_count: Mapped[int] = mapped_column(
        Integer, nullable=False, default=0, server_default="0"
    )

    @property
    def profile_url(self) -> str:
        return urljoin(settings.AWS_CLOUDFRONT_URL, self.profile_key)

    @property
    def profile_thumbnail_url(self) -> str:
        return urljoin(settings.AWS_CLOUDFRONT_URL, self.profile_thumbnail_key)

    def __str__(self):
        return self.name
