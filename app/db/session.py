import json

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.config import settings

engine = create_engine(
    settings.SQLALCHEMY_DATABASE_URI,
    pool_size=settings.DB_CONNECTION_POOL_SIZE,
    max_overflow=settings.DB_CONNECTION_MAX_OVERFLOW,
    pool_pre_ping=True,
    json_serializer=lambda obj: json.dumps(obj, ensure_ascii=False),
    echo=settings.SQLALCHEMY_ECHO,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
