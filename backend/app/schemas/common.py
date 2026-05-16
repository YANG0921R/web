from pydantic import BaseModel
from typing import Any, Optional


class ErrorResponse(BaseModel):
    detail: str
    error_code: Optional[str] = None


class HealthResponse(BaseModel):
    status: str = 'ok'
    version: str = '1.0.0'


class PaginatedResponse(BaseModel):
    items: list[Any]
    total: int
    page: int
    page_size: int
