"""Error mapping for converting domain exceptions to MCP error responses."""
from typing import Dict, Any

from src.domain.exceptions import (
    ValidationError,
    NotFoundError,
    ConflictError,
    StorageError,
    DomainError,
)


class ErrorMapper:
    """Maps domain exceptions to MCP error codes and messages."""

    @staticmethod
    def map_exception(error: Exception) -> Dict[str, Any]:
        """
        Convert a domain exception to an MCP error response.

        Args:
            error: Exception to map

        Returns:
            Dictionary with 'code' and 'message' keys
        """
        if isinstance(error, ValidationError):
            return {
                "code": "invalid_request",
                "message": str(error),
            }
        elif isinstance(error, NotFoundError):
            return {
                "code": "not_found",
                "message": str(error),
            }
        elif isinstance(error, ConflictError):
            return {
                "code": "conflict",
                "message": str(error),
            }
        elif isinstance(error, StorageError):
            return {
                "code": "internal_error",
                "message": f"Storage error: {str(error)}",
            }
        elif isinstance(error, DomainError):
            return {
                "code": "internal_error",
                "message": f"Domain error: {str(error)}",
            }
        else:
            return {
                "code": "internal_error",
                "message": f"Unexpected error: {str(error)}",
            }
