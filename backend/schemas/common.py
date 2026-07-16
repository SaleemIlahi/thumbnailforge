from typing import Generic, Literal, TypeVar
from pydantic import BaseModel
from fastapi import status

T = TypeVar("T")


class CommonResponse(BaseModel):
    status_code: int = status.HTTP_200_OK
    message: str = ""


class ApiSuccessResponse(CommonResponse, Generic[T]):
    success: Literal[True] = True
    data: T


class ApiErrorResponse(CommonResponse):
    success: Literal[False] = False
    error: str
