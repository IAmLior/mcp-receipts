"""Domain exceptions for the Receipt Management System."""


class DomainError(Exception):
    """Base exception for all domain-level errors."""

    pass


class ValidationError(DomainError):
    """Raised when entity validation fails."""

    pass


class NotFoundError(DomainError):
    """Raised when a requested entity is not found."""

    pass


class StorageError(DomainError):
    """Raised when a storage operation fails."""

    pass


class ConflictError(DomainError):
    """Raised when a resource conflict occurs (e.g., duplicate serial number)."""

    pass
