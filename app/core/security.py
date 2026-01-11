from datetime import datetime, timedelta, UTC

from app.core.config import settings
from fastapi import HTTPException
import jwt

from app.users.schemas import TokenSchema


class UserToken:
    private_key = settings.PRIVATE_KEY
    algorithm = settings.TOKEN_ALGORITHM
    access_token_expire_time = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    refresh_token_expire_time = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_MINUTES)

    def encode_token(
        self,
        sub: int,
        exp: datetime,
        is_refresh: bool,
    ) -> str:
        time = datetime.now(UTC)
        payload = {
            "sub": sub,
            "token_type": "access" if not is_refresh else "refresh",
            "iss": f"{settings.SERVICE_NAME}-api",
            "iat": time,
            "exp": exp,
        }
        return jwt.encode(payload, self.private_key, self.algorithm)

    def decode_token(self, token: str) -> int:
        try:
            payload = jwt.decode(token, self.private_key, algorithms=[self.algorithm])
            return payload["sub"]
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=401, detail="Signature has expired")
        except jwt.InvalidTokenError:
            raise HTTPException(status_code=401, detail="Invalid token")
        except ValueError:
            raise HTTPException(status_code=401, detail="Invalid token")
        except Exception:
            raise HTTPException(status_code=401, detail="Invalid token")

    def create_refresh_token(self, user_id: int, time: datetime) -> str:
        exp = time + self.refresh_token_expire_time
        return self.encode_token(sub=user_id, exp=exp, is_refresh=True)

    def create_access_token(self, user_id: int, time: datetime) -> str:
        exp = time + self.access_token_expire_time
        return self.encode_token(sub=user_id, exp=exp, is_refresh=False)

    def refresh_access_token(self, token: str) -> (str, datetime):
        payload = jwt.decode(token, self.private_key, algorithms=[self.algorithm])
        if payload["token_type"] != "refresh":
            raise HTTPException(status_code=401, detail="Invalid token type")
        user_id = payload["sub"]
        time = datetime.now(UTC)
        access_token = self.create_access_token(user_id=user_id, time=time)
        return access_token, time + self.access_token_expire_time

    def create_session_token(self, user_id: int) -> TokenSchema:
        time = datetime.now(UTC)
        access_token = self.create_access_token(user_id, time)
        refresh_token = self.create_refresh_token(user_id, time)
        return TokenSchema(
            access_token=access_token,
            refresh_token=refresh_token,
            expires=time + self.access_token_expire_time,
        )
