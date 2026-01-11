import os
import secrets
from typing import List, Optional, Literal

from dotenv import load_dotenv
from pydantic import AnyHttpUrl, HttpUrl
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    PRIVATE_KEY: str = os.getenv("PRIVATE_KEY")
    TOKEN_ALGORITHM: str = "EdDSA"
    SERVICE_NAME: str = "example"
    ENVIRONMENT: Literal["prod", "stating", "local"] = os.getenv("ENVIRONMENT", "local")
    API_V1_STR: str = "/api/v1"
    # TODO: Change this to secret key
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 4
    REFRESH_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 30 * 6
    SERVER_HOST: AnyHttpUrl = os.getenv("SERVER_HOST", "http://localhost:8000")
    DB_CONNECTION_POOL_SIZE: int = int(os.getenv("DB_CONNECTION_POOL_SIZE", 20))
    DB_CONNECTION_MAX_OVERFLOW: int = int(os.getenv("DB_CONNECTION_MAX_OVERFLOW", 40))
    SQLALCHEMY_ECHO: bool = False

    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    PROJECT_NAME: str = "Celebrate API"
    SENTRY_DSN: Optional[HttpUrl] = None

    POSTGRES_SERVER: str = os.getenv("POSTGRES_SERVER", "localhost")
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "postgres")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "postgres")
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "app")
    SQLALCHEMY_DATABASE_URI: str = (
        f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_SERVER}/{POSTGRES_DB}"
    )

    USERS_OPEN_REGISTRATION: bool = False

    AWS_ACCESS_KEY_ID: str = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: str = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_REGION_NAME: str = os.getenv("AWS_REGION_NAME")
    AWS_BUCKET_NAME: str = os.getenv("AWS_BUCKET_NAME")
    AWS_CLOUDFRONT_URL: str = os.getenv("AWS_CLOUDFRONT_URL")

    REDIS_HOST: str = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT: int = int(os.getenv("REDIS_PORT", 6379))

    NAVER_SMS_ACCESS_KEY: str = os.getenv("NAVER_SMS_ACCESS_KEY")
    NAVER_SMS_SECRET_KEY: str = os.getenv("NAVER_SMS_SECRET_KEY")
    NAVER_SMS_SERVICE_ID: str = os.getenv("NAVER_SMS_SERVICE_ID")
    NAVER_SMS_PHONE_NUMBER: str = os.getenv("NAVER_SMS_PHONE_NUMBER")

    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER")

    class Config:
        case_sensitive = True


settings = Settings()
