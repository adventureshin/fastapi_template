from urllib.parse import urlencode

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request


def camel_to_snake(name):
    return "".join(["_" + i.lower() if i.isupper() else i for i in name]).lstrip("_")


class CamelCaseMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        query_params = {
            camel_to_snake(key): value for key, value in request.query_params.items()
        }
        request.scope["query_string"] = urlencode(query_params).encode("utf-8")
        response = await call_next(request)
        return response
