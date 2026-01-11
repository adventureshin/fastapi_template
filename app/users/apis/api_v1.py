from fastapi import (
    APIRouter,
    Depends,
    Request,
)
from sqlalchemy.orm import Session

from app.core import deps
from app.core.utils.pagination_utils import (
    CamelizeCursorPage,
    camelize_paginate,
    transformer_wrapper,
)
from app.users import (
    schemas as users_schemas,
)

router = APIRouter()


@router.get("/me", response_model=users_schemas.UserSchema)
def get_user_me(
    request: Request,
    user: deps.UserDeps,
    db: Session = Depends(deps.get_db),
) -> users_schemas.UserSchema:
    return user


@router.get("", response_model=CamelizeCursorPage[users_schemas.UserShortSchema])
def get_users(
    db: Session = Depends(deps.get_db),
    page: int = 1,
    limit: int = 10,
) -> CamelizeCursorPage[users_schemas.UserShortSchema]:
    users = deps.users_crud.get_query_all()
    return camelize_paginate(db, users, page=page, limit=limit)
