from fastapi import APIRouter

from app.users.apis import api_v1 as users_api_v1

api_v1_router = APIRouter()
api_v1_router.include_router(users_api_v1.router, prefix="/users", tags=["users"])
