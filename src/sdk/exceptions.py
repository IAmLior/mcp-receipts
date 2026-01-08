"""SDK exceptions for friendly error handling."""


class SDKError(Exception):
    """Base exception for SDK errors."""

    def __init__(self, message: str, error_code: str = "UNKNOWN") -> None:
        """
        Initialize SDK error.

        Args:
            message: Error message
            error_code: Error code from MCP server
        """
        super().__init__(message)
        self.error_code = error_code


class ConnectionError(SDKError):
    """Connection-related errors (network, timeout, etc.)."""

    def __init__(self, message: str, original_error: Exception = None) -> None:
        """
        Initialize connection error.

        Args:
            message: Error message
            original_error: Original exception that caused the error
        """
        super().__init__(message, "CONNECTION_ERROR")
        self.original_error = original_error


class NotFoundError(SDKError):
    """Resource not found errors."""

    def __init__(self, message: str) -> None:
        """
        Initialize not found error.

        Args:
            message: Error message
        """
        super().__init__(message, "NOT_FOUND")


class ValidationError(SDKError):
    """Validation errors for input data."""

    def __init__(self, message: str, field: str = None) -> None:
        """
        Initialize validation error.

        Args:
            message: Error message
            field: Field that failed validation
        """
        super().__init__(message, "VALIDATION_ERROR")
        self.field = field


class ServerError(SDKError):
    """Server-side errors."""

    def __init__(self, message: str, status_code: int = None) -> None:
        """
        Initialize server error.

        Args:
            message: Error message
            status_code: HTTP status code if applicable
        """
        super().__init__(message, "SERVER_ERROR")
        self.status_code = status_code
