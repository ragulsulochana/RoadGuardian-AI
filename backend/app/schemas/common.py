from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class HealthCheckResponse(BaseModel):
    status: str
    database: str
    redis: str


class PaginationMeta(BaseModel):
    page: int
    page_size: int
    total_items: int
    total_pages: int


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    meta: PaginationMeta
