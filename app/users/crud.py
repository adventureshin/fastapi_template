from typing import Any, Dict, Optional, Union

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.crud import CRUDBase
from app.users.models import User
from app.users.schemas import UserCreateSchema, UserUpdateSchema


class CRUDUser(CRUDBase[User, UserCreateSchema, UserUpdateSchema]):
    def create(self, db: Session, *, obj_in: UserCreateSchema) -> User:
        db_obj = User(
            full_name=obj_in.full_name,
            is_superuser=obj_in.is_superuser,
        )
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def update(
        self,
        db: Session,
        *,
        db_obj: User,
        obj_in: Union[UserUpdateSchema, Dict[str, Any]]
    ) -> User:
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.model_dump(exclude_unset=True)
        return super().update(db, db_obj=db_obj, obj_in=update_data)

    def get_query_all(self) -> select:
        return (
            select(self.model)
            .where(self.model.is_active == True)
            .order_by(self.model.id)
        )


users_crud = CRUDUser(User)
