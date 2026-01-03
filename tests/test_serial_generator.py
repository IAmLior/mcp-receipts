"""Tests for serial number generator."""
import tempfile
import os
from datetime import datetime
from pathlib import Path
import pytest

from src.db import SerialNumberGenerator, init_database
from src.logging import setup_logger


class TestSerialNumberGenerator:
    """Test serial number generation with concurrency safety."""

    @pytest.fixture
    def temp_db(self):
        """Create a temporary database for testing."""
        fd, path = tempfile.mkstemp(suffix=".db")
        os.close(fd)

        logger = setup_logger(__name__, "ERROR")
        init_database(path, logger)

        yield path

        # Cleanup
        Path(path).unlink(missing_ok=True)

    def test_generate_serial_format(self, temp_db):
        """Test serial number format."""
        logger = setup_logger(__name__, "ERROR")
        generator = SerialNumberGenerator(temp_db, logger)

        timestamp = datetime(2026, 1, 3, 12, 0, 0)
        serial = generator.generate(timestamp)

        assert serial.startswith("RCP-20260103-")
        # Format: RCP-YYYYMMDD-NNNNNN (19 characters total)
        assert len(serial) == 19
        assert serial == "RCP-20260103-000001"

    def test_generate_sequential_serials(self, temp_db):
        """Test that serial numbers are sequential."""
        logger = setup_logger(__name__, "ERROR")
        generator = SerialNumberGenerator(temp_db, logger)

        timestamp = datetime(2026, 1, 3, 12, 0, 0)

        serial1 = generator.generate(timestamp)
        serial2 = generator.generate(timestamp)
        serial3 = generator.generate(timestamp)

        assert serial1 == "RCP-20260103-000001"
        assert serial2 == "RCP-20260103-000002"
        assert serial3 == "RCP-20260103-000003"

    def test_generate_unique_serials(self, temp_db):
        """Test that generated serials are unique."""
        logger = setup_logger(__name__, "ERROR")
        generator = SerialNumberGenerator(temp_db, logger)

        timestamp = datetime(2026, 1, 3, 12, 0, 0)
        serials = set()

        for _ in range(10):
            serial = generator.generate(timestamp)
            assert serial not in serials
            serials.add(serial)

        assert len(serials) == 10

    def test_generate_with_different_dates(self, temp_db):
        """Test serial generation with different dates."""
        logger = setup_logger(__name__, "ERROR")
        generator = SerialNumberGenerator(temp_db, logger)

        serial1 = generator.generate(datetime(2026, 1, 3))
        serial2 = generator.generate(datetime(2026, 2, 15))

        assert "20260103" in serial1
        assert "20260215" in serial2
        # Counter continues across dates
        assert serial2.endswith("000002")

    def test_generate_padding(self, temp_db):
        """Test serial number padding."""
        logger = setup_logger(__name__, "ERROR")
        generator = SerialNumberGenerator(temp_db, logger)

        timestamp = datetime(2026, 1, 3)

        # Generate 99 serials to test padding
        for _ in range(99):
            generator.generate(timestamp)

        serial = generator.generate(timestamp)
        assert serial == "RCP-20260103-000100"
