import base64
from typing import TypeVar, Any, Callable
import humps

from sqlalchemy.orm import Session
from fastapi_pagination.cursor import CursorPage
from fastapi_pagination.ext.sqlalchemy import paginate


T = TypeVar("T")


class CamelizeCursorPage(CursorPage[T]):
    class Config:
        alias_generator = humps.camelize
        from_attributes = True
        arbitrary_types_allowed = True
        populate_by_name = True


def camelize_paginate(
    db: Session, query, *args: Any, **kwargs: Any
) -> CamelizeCursorPage[T]:
    count = None
    if "count" in kwargs:
        count = kwargs.pop("count")
    cursor_page = paginate(db, query, *args, **kwargs)
    return CamelizeCursorPage(
        items=cursor_page.items,
        total=count,
        current_page=cursor_page.current_page,
        current_page_backwards=cursor_page.current_page_backwards,
        previous_page=cursor_page.previous_page,
        next_page=cursor_page.next_page,
    )


def transformer_wrapper(transformer: Callable, *args, **kwargs) -> Callable:
    def wrapped_transformer(item):
        return transformer(item, *args, **kwargs)

    return wrapped_transformer


def make_cursor_by_last_id(
    last_id: int,
):
    cursor_str = f">i:{last_id}"
    cursor_bytes = cursor_str.encode("utf-8")
    cursor_base64 = base64.b64encode(cursor_bytes)
    return cursor_base64.decode("utf-8")
