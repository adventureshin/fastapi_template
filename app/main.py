from fastapi import FastAPI
from fastapi_pagination import add_pagination
from starlette.middleware.cors import CORSMiddleware

from app.core.middlewares.camelcase_middleware import CamelCaseMiddleware
from app.core.routers.api_v1 import api_v1_router
from app.core.config import settings

app = FastAPI(
    title=settings.PROJECT_NAME, openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            str(origin).rstrip("/") for origin in settings.BACKEND_CORS_ORIGINS
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_v1_router, prefix=settings.API_V1_STR)
add_pagination(app)
app.add_middleware(CamelCaseMiddleware)


@app.get("/")
async def root():
    return {"message": "Hello World"}


# TODO: post request의 body와 response의 body를 로깅하는 코드, 로깅 필요할 때만, 주석 제거
# import logging  # noqa
#
# logger = logging.getLogger("main")
# logging.basicConfig(level=logging.DEBUG)
# steam_handler = logging.FileHandler("info.log", mode="w")
# logger.addHandler(steam_handler)
#
#
# def log_info(req_body):
#     logging.info(req_body)
#
#
# from fastapi import Request, Response  # noqa
# from starlette.types import Message  # noqa
#
#
# async def set_body(request: Request, body: bytes):
#     async def receive() -> Message:
#         return {"type": "http.request", "body": body}
#
#     request._receive = receive
#
#
# from starlette.background import BackgroundTask  # noqa
#
#
# @app.middleware("http")
# async def some_middleware(request: Request, call_next):
#     req_body = await request.body()
#     await set_body(request, req_body)
#     response = await call_next(request)
#
#     res_body = b""
#     async for chunk in response.body_iterator:
#         res_body += chunk
#
#     task = BackgroundTask(log_info, req_body)
#     return Response(
#         content=res_body,
#         status_code=response.status_code,
#         headers=dict(response.headers),
#         media_type=response.media_type,
#         background=task,
#     )
