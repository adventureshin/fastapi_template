from typing import Annotated, Union, Generator, Optional

from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from app.users.services import (
    get_user_id_by_authorization,
)
from app.users import (
    models as users_models,
)
from app.users.crud import users_crud
from app.db.session import SessionLocal


def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    except:
        db.rollback()
        raise
    finally:
        db.commit()
        db.close()


def get_current_user(
    db: Session = Depends(get_db),
    authorization: str = Header(...),
) -> users_models.User:
    current_user_id = get_user_id_by_authorization(authorization, raise_exception=True)
    user = users_crud.get(db, id=current_user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


def get_current_public_user(
    db: Session = Depends(get_db),
    authorization: str = Header(None),
) -> Optional[users_models.User]:
    if authorization is None:
        return None
    current_user_id = get_user_id_by_authorization(authorization, raise_exception=False)
    user = users_crud.get(db, id=current_user_id)
    if user is None:
        return None
    return user


PublicUserIdDeps = Annotated[Union[int, None], Depends(get_user_id_by_authorization)]
UserIdDeps = Annotated[Union[int], Depends(get_user_id_by_authorization)]
UserDeps = Annotated[users_models.User, Depends(get_current_user)]
PublicUserDeps = Annotated[
    Union[users_models.User, None], Depends(get_current_public_user)
]
