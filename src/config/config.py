"""Configuration loader for the Receipt Management System.

Loads configuration from environment variables without hard-coded defaults
in business logic.
"""
import os
from decimal import Decimal
from typing import Optional
from dotenv import load_dotenv


class Config:
    """Application configuration loaded from environment variables."""

    def __init__(self) -> None:
        """Initialize configuration from environment variables."""
        load_dotenv()

        # Database URL - defaults to local SQLite
        self._db_url = os.getenv("DB_URL", "sqlite:///receipts.db")

        # VAT rate as decimal (e.g., 0.17 for 17%)
        # Default: 0.17 (Israel standard VAT rate)
        vat_rate_str = os.getenv("VAT_RATE", "0.17")
        try:
            self._vat_rate = Decimal(vat_rate_str)
        except Exception as e:
            raise ValueError(f"Invalid VAT_RATE: {vat_rate_str}") from e
        
        if self._vat_rate < 0:
            raise ValueError("VAT_RATE must be non-negative")

        # Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        # Default: INFO
        self._log_level = os.getenv("LOG_LEVEL", "INFO").upper()
        valid_levels = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
        if self._log_level not in valid_levels:
            raise ValueError(
                f"Invalid LOG_LEVEL: {self._log_level}. "
                f"Must be one of {valid_levels}"
            )

    @property
    def db_url(self) -> str:
        """Get database URL."""
        return self._db_url

    @property
    def vat_rate(self) -> Decimal:
        """Get VAT rate as decimal."""
        return self._vat_rate

    @property
    def log_level(self) -> str:
        """Get logging level."""
        return self._log_level

    def get_sqlite_path(self) -> Optional[str]:
        """Extract SQLite database path from DB_URL if applicable."""
        if self._db_url.startswith("sqlite:///"):
            return self._db_url.replace("sqlite:///", "")
        return None
