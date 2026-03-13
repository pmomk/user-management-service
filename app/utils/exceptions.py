from __future__ import annotations

from fastapi import status


class AppError(Exception):
    code: str = "APP_ERROR"
    message: str = "Something went wrong"
    status_code: int = status.HTTP_400_BAD_REQUEST
    details: list[dict] = []

    def __init__(self, message: str | None = None, details: list[dict] | None = None):
        if message:
            self.message = message
        if details is not None:
            self.details = details


class NotFoundError(AppError):
    code = "NOT_FOUND"
    message = "Resource not found"
    status_code = status.HTTP_404_NOT_FOUND


class UnauthorizedError(AppError):
    code = "UNAUTHORIZED"
    message = "Unauthorized"
    status_code = status.HTTP_401_UNAUTHORIZED


class ForbiddenError(AppError):
    code = "FORBIDDEN"
    message = "Forbidden"
    status_code = status.HTTP_403_FORBIDDEN


class ValidationError(AppError):
    code = "VALIDATION_ERROR"
    message = "Invalid input"
    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY


class ConflictError(AppError):
    code = "CONFLICT"
    message = "Conflict"
    status_code = status.HTTP_409_CONFLICT


class RateLimitedError(AppError):
    code = "RATE_LIMITED"
    message = "Too many requests"
    status_code = status.HTTP_429_TOO_MANY_REQUESTS