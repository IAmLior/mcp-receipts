"""Tests for SQLite receipt repository."""
import tempfile
import os
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from uuid import uuid4
import pytest

from src.domain import Receipt, NotFoundError, ConflictError
from src.repositories import SQLiteReceiptRepository
from src.db import init_database
from src.logging import setup_logger


class TestSQLiteReceiptRepository:
    """Test SQLite repository implementation."""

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

    @pytest.fixture
    def repository(self, temp_db):
        """Create repository instance."""
        logger = setup_logger(__name__, "ERROR")
        return SQLiteReceiptRepository(temp_db, logger)

    def test_save_and_get_by_id(self, repository):
        """Test saving and retrieving receipt by ID."""
        receipt = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description="Test payment",
            created_at=datetime(2026, 1, 3, 12, 0, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        repository.save(receipt)
        retrieved = repository.get_by_id(receipt.id)

        assert retrieved.id == receipt.id
        assert retrieved.serial_number == receipt.serial_number
        assert retrieved.payer_name == receipt.payer_name
        assert retrieved.amount == receipt.amount

    def test_save_duplicate_id_raises_conflict(self, repository):
        """Test saving receipt with duplicate ID raises ConflictError."""
        receipt_id = uuid4()

        receipt1 = Receipt(
            id=receipt_id,
            serial_number="RCP-20260103-000001",
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        receipt2 = Receipt(
            id=receipt_id,
            serial_number="RCP-20260103-000002",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("50.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("8.50"),
            total_amount=Decimal("58.50"),
        )

        repository.save(receipt1)

        with pytest.raises(ConflictError):
            repository.save(receipt2)

    def test_save_duplicate_serial_raises_conflict(self, repository):
        """Test saving receipt with duplicate serial raises ConflictError."""
        serial = "RCP-20260103-000001"

        receipt1 = Receipt(
            id=uuid4(),
            serial_number=serial,
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        receipt2 = Receipt(
            id=uuid4(),
            serial_number=serial,
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("50.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("8.50"),
            total_amount=Decimal("58.50"),
        )

        repository.save(receipt1)

        with pytest.raises(ConflictError):
            repository.save(receipt2)

    def test_get_by_id_not_found(self, repository):
        """Test get_by_id raises NotFoundError for non-existent ID."""
        non_existent_id = uuid4()

        with pytest.raises(NotFoundError):
            repository.get_by_id(non_existent_id)

    def test_get_by_serial(self, repository):
        """Test retrieving receipt by serial number."""
        receipt = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        repository.save(receipt)
        retrieved = repository.get_by_serial("RCP-20260103-000001")

        assert retrieved.id == receipt.id
        assert retrieved.serial_number == receipt.serial_number

    def test_get_by_serial_not_found(self, repository):
        """Test get_by_serial raises NotFoundError."""
        with pytest.raises(NotFoundError):
            repository.get_by_serial("RCP-20260103-999999")

    def test_list_all(self, repository):
        """Test listing all receipts."""
        receipt1 = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John",
            payee_name="Jane",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3, 10, 0, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        receipt2 = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000002",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("50.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3, 11, 0, 0),
            vat_amount=Decimal("8.50"),
            total_amount=Decimal("58.50"),
        )

        repository.save(receipt1)
        repository.save(receipt2)

        receipts = repository.list()

        assert len(receipts) == 2
        # Should be ordered by created_at DESC
        assert receipts[0].serial_number == "RCP-20260103-000002"
        assert receipts[1].serial_number == "RCP-20260103-000001"

    def test_list_by_payer(self, repository):
        """Test filtering receipts by payer name."""
        receipt1 = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John",
            payee_name="Jane",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        receipt2 = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000002",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("50.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3),
            vat_amount=Decimal("8.50"),
            total_amount=Decimal("58.50"),
        )

        repository.save(receipt1)
        repository.save(receipt2)

        receipts = repository.list(payer_name="John")

        assert len(receipts) == 1
        assert receipts[0].payer_name == "John"

    def test_list_by_date_range(self, repository):
        """Test filtering receipts by date range."""
        receipt1 = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000001",
            payer_name="John",
            payee_name="Jane",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 1, 12, 0, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        receipt2 = Receipt(
            id=uuid4(),
            serial_number="RCP-20260103-000002",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("50.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 5, 12, 0, 0),
            vat_amount=Decimal("8.50"),
            total_amount=Decimal("58.50"),
        )

        repository.save(receipt1)
        repository.save(receipt2)

        receipts = repository.list(
            start_date=datetime(2026, 1, 2),
            end_date=datetime(2026, 1, 6),
        )

        assert len(receipts) == 1
        assert receipts[0].serial_number == "RCP-20260103-000002"

    def test_list_empty(self, repository):
        """Test listing returns empty list when no receipts."""
        receipts = repository.list()
        assert receipts == []
