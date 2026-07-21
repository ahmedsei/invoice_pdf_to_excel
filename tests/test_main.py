"""
Tests for the FastAPI backend application.
"""

from fastapi.testclient import TestClient
from fastapi import HTTPException
import sys
import os

# Add the backend directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "backend"))

from app.main import app
from app.utils.exceptions import (
    AppException,
    FileValidationError,
    FileTooLargeError,
    ExtractionError,
    NotFoundError,
    RateLimitError,
    UnauthorizedError,
    ForbiddenError,
    error_response,
)

client = TestClient(app)


# ---------------------------------------------------------------------------
# Root Endpoint Tests
# ---------------------------------------------------------------------------


def test_root_endpoint():
    """Test the root endpoint returns correct response."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "Invoice PDF → Excel Extractor API"
    assert data["version"] == "1.0.0"
    assert data["status"] == "running"
    assert "docs" in data


# ---------------------------------------------------------------------------
# Health Check Tests
# ---------------------------------------------------------------------------


def test_health_check():
    """Test the health check endpoint at /api/v1/health."""
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"


def test_legacy_health_check_not_found():
    """Test that the old /health endpoint no longer exists (moved to /api/v1/health)."""
    response = client.get("/health")
    assert response.status_code == 404


# ---------------------------------------------------------------------------
# CORS Tests
# ---------------------------------------------------------------------------


def test_cors_headers():
    """Test CORS headers are present."""
    response = client.options(
        "/",
        headers={
            "Origin": "http://localhost:3000",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert "access-control-allow-origin" in response.headers


def test_cors_multiple_origins():
    """Test CORS with multiple allowed origins."""
    for origin in ["http://localhost:3000", "http://localhost:5173"]:
        response = client.options(
            "/",
            headers={
                "Origin": origin,
                "Access-Control-Request-Method": "GET",
            },
        )
        assert response.status_code == 200
        assert response.headers.get("access-control-allow-origin") == origin


# ---------------------------------------------------------------------------
# Error Handling Tests
# ---------------------------------------------------------------------------


def test_error_response_format():
    """Test the standardized error response format."""
    result = error_response(code="TEST_ERROR", message="Test message")
    assert result == {
        "success": False,
        "error": {
            "code": "TEST_ERROR",
            "message": "Test message",
        },
    }


def test_error_response_with_details():
    """Test error response with optional details."""
    result = error_response(
        code="INVALID_FILE",
        message="Only PDF files are accepted",
        details={"received": "image/png"},
    )
    assert result["success"] is False
    assert result["error"]["code"] == "INVALID_FILE"
    assert result["error"]["details"] == {"received": "image/png"}


def test_404_error_format():
    """Test that 404 errors follow the standardized format."""
    response = client.get("/nonexistent-route")
    assert response.status_code == 404
    data = response.json()
    assert data["success"] is False
    assert "error" in data
    assert "code" in data["error"]
    assert "message" in data["error"]


# ---------------------------------------------------------------------------
# Exception Class Tests
# ---------------------------------------------------------------------------


def test_file_validation_error():
    """Test FileValidationError exception."""
    exc = FileValidationError("Only PDF files are accepted")
    assert exc.code == "INVALID_FILE"
    assert exc.message == "Only PDF files are accepted"
    assert exc.status_code == 400


def test_file_too_large_error():
    """Test FileTooLargeError exception."""
    exc = FileTooLargeError(max_size_mb=20)
    assert exc.code == "FILE_TOO_LARGE"
    assert "20 MB" in exc.message
    assert exc.status_code == 413


def test_extraction_error():
    """Test ExtractionError exception."""
    exc = ExtractionError("Failed to parse PDF")
    assert exc.code == "EXTRACTION_FAILED"
    assert exc.status_code == 400


def test_not_found_error():
    """Test NotFoundError exception."""
    exc = NotFoundError(resource="Job")
    assert exc.code == "NOT_FOUND"
    assert "Job" in exc.message
    assert exc.status_code == 404


def test_rate_limit_error():
    """Test RateLimitError exception."""
    exc = RateLimitError()
    assert exc.code == "RATE_LIMIT_EXCEEDED"
    assert exc.status_code == 429


def test_unauthorized_error():
    """Test UnauthorizedError exception."""
    exc = UnauthorizedError()
    assert exc.code == "UNAUTHORIZED"
    assert exc.status_code == 401


def test_forbidden_error():
    """Test ForbiddenError exception."""
    exc = ForbiddenError()
    assert exc.code == "FORBIDDEN"
    assert exc.status_code == 403


# ---------------------------------------------------------------------------
# API Documentation Tests
# ---------------------------------------------------------------------------


def test_openapi_docs_available():
    """Test that OpenAPI docs are accessible."""
    response = client.get("/docs")
    assert response.status_code == 200


def test_openapi_schema():
    """Test that OpenAPI schema is generated."""
    response = client.get("/openapi.json")
    assert response.status_code == 200
    schema = response.json()
    assert schema["info"]["title"] == "Invoice PDF to Excel Extractor"

    assert schema["info"]["version"] == "1.0.0"


def test_api_v1_health_in_openapi():
    """Test that the /api/v1/health endpoint appears in OpenAPI schema."""
    response = client.get("/openapi.json")
    schema = response.json()
    paths = schema.get("paths", {})
    assert "/api/v1/health" in paths
