"""Tests for configuration module."""
import os
from decimal import Decimal
import pytest

from src.config import Config


class TestConfig:
    """Test configuration loading from environment variables."""

    def test_default_values(self, monkeypatch):
        """Test configuration with default values."""
        # Clear any existing env vars
        monkeypatch.delenv("DB_URL", raising=False)
        monkeypatch.delenv("VAT_RATE", raising=False)
        monkeypatch.delenv("LOG_LEVEL", raising=False)

        config = Config()

        assert config.db_url == "sqlite:///receipts.db"
        assert config.vat_rate == Decimal("0.17")
        assert config.log_level == "INFO"

    def test_custom_values(self, monkeypatch):
        """Test configuration with custom environment variables."""
        monkeypatch.setenv("DB_URL", "sqlite:///custom.db")
        monkeypatch.setenv("VAT_RATE", "0.20")
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")

        config = Config()

        assert config.db_url == "sqlite:///custom.db"
        assert config.vat_rate == Decimal("0.20")
        assert config.log_level == "DEBUG"

    def test_invalid_vat_rate(self, monkeypatch):
        """Test configuration with invalid VAT rate."""
        monkeypatch.setenv("VAT_RATE", "invalid")

        with pytest.raises(ValueError, match="Invalid VAT_RATE"):
            Config()

    def test_negative_vat_rate(self, monkeypatch):
        """Test configuration with negative VAT rate."""
        monkeypatch.setenv("VAT_RATE", "-0.1")

        with pytest.raises(ValueError, match="VAT_RATE must be non-negative"):
            Config()

    def test_invalid_log_level(self, monkeypatch):
        """Test configuration with invalid log level."""
        monkeypatch.setenv("LOG_LEVEL", "INVALID")

        with pytest.raises(ValueError, match="Invalid LOG_LEVEL"):
            Config()

    def test_get_sqlite_path(self, monkeypatch):
        """Test extracting SQLite path from DB_URL."""
        monkeypatch.setenv("DB_URL", "sqlite:///test.db")
        config = Config()
        assert config.get_sqlite_path() == "test.db"

    def test_get_sqlite_path_non_sqlite(self, monkeypatch):
        """Test get_sqlite_path returns None for non-SQLite URLs."""
        monkeypatch.setenv("DB_URL", "postgresql://localhost/testdb")
        config = Config()
        assert config.get_sqlite_path() is None
