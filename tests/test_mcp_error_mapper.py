"""Unit tests for MCP error mapper."""
import pytest

from src.domain.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError,
    StorageError,
    DomainError,
)
from src.mcp.error_mapper import ErrorMapper


class TestErrorMapper:
    """Test suite for ErrorMapper."""

    def test_map_validation_error(self):
        """Test mapping ValidationError to invalid_request."""
        error = ValidationError("Invalid input")
        result = ErrorMapper.map_exception(error)

        assert result["code"] == "invalid_request"
        assert result["message"] == "Invalid input"

    def test_map_not_found_error(self):
        """Test mapping NotFoundError to not_found."""
        error = NotFoundError("Receipt not found")
        result = ErrorMapper.map_exception(error)

        assert result["code"] == "not_found"
        assert result["message"] == "Receipt not found"

    def test_map_conflict_error(self):
        """Test mapping ConflictError to conflict."""
        error = ConflictError("Duplicate serial number")
        result = ErrorMapper.map_exception(error)

        assert result["code"] == "conflict"
        assert result["message"] == "Duplicate serial number"

    def test_map_storage_error(self):
        """Test mapping StorageError to internal_error."""
        error = StorageError("Database error")
        result = ErrorMapper.map_exception(error)

        assert result["code"] == "internal_error"
        assert "Storage error" in result["message"]
        assert "Database error" in result["message"]

    def test_map_generic_domain_error(self):
        """Test mapping generic DomainError to internal_error."""
        error = DomainError("Some domain issue")
        result = ErrorMapper.map_exception(error)

        assert result["code"] == "internal_error"
        assert "Domain error" in result["message"]

    def test_map_unexpected_error(self):
        """Test mapping unexpected exception to internal_error."""
        error = RuntimeError("Unexpected failure")
        result = ErrorMapper.map_exception(error)

        assert result["code"] == "internal_error"
        assert "Unexpected error" in result["message"]
        assert "Unexpected failure" in result["message"]
