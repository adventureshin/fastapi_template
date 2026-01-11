from fastapi import Request


def get_client_ip(request: Request):
    x_forwarded_for = request.headers.get("X-Forwarded-For")
    if not x_forwarded_for:
        return request.client.host
    return x_forwarded_for.split(",")[0]
