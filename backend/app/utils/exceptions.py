"""
Custom Exception Classes & Error Handling

Provides:
- Standardized error response format
- Custom exception classes for different error types
- Global exception handlers for FastAPI
"""

from typing import Any, Optional

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
from starlette.status import (
    HTTP_400_BAD_REQUEST,
    HTTP_401_UNAUTHORIZED,
    HTTP_403_FORBIDDEN,
    HTTP_404_NOT_FOUND,
    HTTP_413_CONTENT_TOO_LARGE,
    HTTP_429_TOO_MANY_REQUESTS,
    HTTP_500_INTERNAL_SERVER_ERROR,
)


from app.utils.logging import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Custom Exception Classes
# ---------------------------------------------------------------------------


class AppException(Exception):
    """Base application exception with structured error info."""

    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = HTTP_400_BAD_REQUEST,
        details: Optional[Any] = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details
        super().__init__(self.message)


class FileValidationError(AppException):
    """Raised when uploaded file fails validation."""

    def __init__(self, message: str = "Invalid file", details: Optional[Any] = None) -> None:
        super().__init__(
            code="INVALID_FILE",
            message=message,
            status_code=HTTP_400_BAD_REQUEST,
            details=details,
        )


class FileTooLargeError(AppException):
    """Raised when uploaded file exceeds size limit."""

    def __init__(self, max_size_mb: int, details: Optional[Any] = None) -> None:
        super().__init__(
            code="FILE_TOO_LARGE",
            message=f"File exceeds maximum size of {max_size_mb} MB",
            status_code=HTTP_413_CONTENT_TOO_LARGE,
            details=details,
        )



class ExtractionError(AppException):
    """Raised when PDF extraction fails."""

    def __init__(self, message: str = "Failed to extract data from PDF", details: Optional[Any] = None) -> None:
        super().__init__(
            code="EXTRACTION_FAILED",
            message=message,
            status_code=HTTP_400_BAD_REQUEST,
            details=details,
        )


class NotFoundError(AppException):
    """Raised when a requested resource is not found."""

    def __init__(self, resource: str = "Resource", details: Optional[Any] = None) -> None:
        super().__init__(
            code="NOT_FOUND",
            message=f"{resource} not found",
            status_code=HTTP_404_NOT_FOUND,
            details=details,
        )


class RateLimitError(AppException):
    """Raised when user exceeds rate limit."""

    def __init__(self, message: str = "Too many requests. Please try again later.", details: Optional[Any] = None) -> None:
        super().__init__(
            code="RATE_LIMIT_EXCEEDED",
            message=message,
            status_code=HTTP_429_TOO_MANY_REQUESTS,
            details=details,
        )


class UnauthorizedError(AppException):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Authentication required", details: Optional[Any] = None) -> None:
        super().__init__(
            code="UNAUTHORIZED",
            message=message,
            status_code=HTTP_401_UNAUTHORIZED,
            details=details,
        )


class ForbiddenError(AppException):
    """Raised when user lacks permission."""

    def __init__(self, message: str = "Access forbidden", details: Optional[Any] = None) -> None:
        super().__init__(
            code="FORBIDDEN",
            message=message,
            status_code=HTTP_403_FORBIDDEN,
            details=details,
        )


# ---------------------------------------------------------------------------
# Standardized Error Response Format
# ---------------------------------------------------------------------------

def error_response(
    code: str,
    message: str,
    details: Optional[Any] = None,
) -> dict[str, Any]:
    """
    Build a standardized error response body.

    Follows the API spec format:
    ```json
    {
      "success": false,
      "error": {
        "code": "INVALID_FILE",
        "message": "Only PDF files are accepted"
      }
    }
    ```
    """
    response: dict[str, Any] = {
        "success": False,
        "error": {
            "code": code,
            "message": message,
        },
    }
    if details is not None:
        response["error"]["details"] = details
    return response


# ---------------------------------------------------------------------------
# Global Exception Handlers
# ---------------------------------------------------------------------------


async def app_exception_handler(request: Request, exc: AppException) -> JSONResponse:
    """Handle custom AppException subclasses."""
    logger.warning(
        "AppException: %s | %s | path=%s",
        exc.code,
        exc.message,
        request.url.path,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(code=exc.code, message=exc.message, details=exc.details),
    )


async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Handle standard FastAPI/Starlette HTTP exceptions."""
    logger.warning(
        "HTTPException: %s | path=%s",
        exc.status_code,
        request.url.path,
    )
    return JSONResponse(
        status_code=exc.status_code,
        content=error_response(
            code=f"HTTP_{exc.status_code}",
            message=str(exc.detail),
        ),
    )


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all for unhandled exceptions (500 Internal Server Error)."""
    logger.exception(
        "Unhandled exception at path=%s: %s",
        request.url.path,
        str(exc),
    )
    return JSONResponse(
        status_code=HTTP_500_INTERNAL_SERVER_ERROR,
        content=error_response(
            code="INTERNAL_ERROR",
            message="An unexpected error occurred. Please try again later.",
        ),
    )
