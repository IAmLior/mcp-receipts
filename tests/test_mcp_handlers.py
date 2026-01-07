"""Unit tests for MCP tool handlers."""
import pytest
from decimal import Decimal
from datetime import datetime
from uuid import uuid4
from unittest.mock import Mock, MagicMock

from src.domain import Receipt
from src.domain.exceptions import ValidationError, NotFoundError
from src.mcp.handlers import ToolHandlers


class TestToolHandlers:
    """Test suite for ToolHandlers."""

    @pytest.fixture
    def mock_service(self):
        """Create a mock ReceiptService."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    @pytest.fixture
    def handlers(self, mock_service, mock_logger):
        """Create ToolHandlers instance."""
        return ToolHandlers(mock_service, mock_logger)

    @pytest.fixture
    def sample_receipt(self):
        """Create a sample receipt."""
        return Receipt(
            id=uuid4(),
            serial_number="RCP-2026-0001",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("100.00"),
            currency="USD",
            description="Test payment",
            created_at=datetime(2026, 1, 3, 10, 0, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

    def test_handle_create_success(self, handlers, mock_service, sample_receipt):
        """Test successful receipt creation."""
        mock_service.create_receipt.return_value = sample_receipt

        params = {
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "100.00",
            "currency": "USD",
            "description": "Test payment",
        }

        result = handlers.handle_create(params)

        assert result["id"] == str(sample_receipt.id)
        assert result["serial_number"] == "RCP-2026-0001"
        assert result["payer_name"] == "Alice"
        assert result["amount"] == "100.00"
        assert result["vat_amount"] == "17.00"
        assert result["total_amount"] == "117.00"

        mock_service.create_receipt.assert_called_once_with(
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("100.00"),
            currency="USD",
            description="Test payment",
            created_at=None,
        )

    def test_handle_create_with_date(self, handlers, mock_service, sample_receipt):
        """Test receipt creation with custom date."""
        mock_service.create_receipt.return_value = sample_receipt

        params = {
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "100.00",
            "currency": "USD",
            "date": "2026-01-03T10:00:00Z",
        }

        result = handlers.handle_create(params)

        assert result["serial_number"] == "RCP-2026-0001"

        # Verify date was parsed and passed
        call_args = mock_service.create_receipt.call_args
        assert call_args[1]["created_at"] is not None
        assert isinstance(call_args[1]["created_at"], datetime)

    def test_handle_create_invalid_amount(self, handlers, mock_service):
        """Test creation with invalid amount format."""
        params = {
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "not-a-number",
            "currency": "USD",
        }

        with pytest.raises(ValidationError, match="Invalid amount format"):
            handlers.handle_create(params)

        mock_service.create_receipt.assert_not_called()

    def test_handle_create_invalid_date(self, handlers, mock_service):
        """Test creation with invalid date format."""
        params = {
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "100.00",
            "currency": "USD",
            "date": "invalid-date",
        }

        with pytest.raises(ValidationError, match="Invalid date format"):
            handlers.handle_create(params)

        mock_service.create_receipt.assert_not_called()

    def test_handle_get_success(self, handlers, mock_service, sample_receipt):
        """Test successful receipt retrieval by ID."""
        mock_service.get_by_id.return_value = sample_receipt

        params = {"receipt_id": str(sample_receipt.id)}

        result = handlers.handle_get(params)

        assert result["id"] == str(sample_receipt.id)
        assert result["serial_number"] == "RCP-2026-0001"

        mock_service.get_by_id.assert_called_once_with(sample_receipt.id)

    def test_handle_get_invalid_uuid(self, handlers, mock_service):
        """Test get with invalid UUID format."""
        params = {"receipt_id": "not-a-uuid"}

        with pytest.raises(ValidationError, match="Invalid UUID format"):
            handlers.handle_get(params)

        mock_service.get_by_id.assert_not_called()

    def test_handle_get_not_found(self, handlers, mock_service):
        """Test get when receipt not found."""
        receipt_id = uuid4()
        mock_service.get_by_id.side_effect = NotFoundError("Receipt not found")

        params = {"receipt_id": str(receipt_id)}

        with pytest.raises(NotFoundError):
            handlers.handle_get(params)

    def test_handle_search_no_filters(self, handlers, mock_service, sample_receipt):
        """Test search with no filters."""
        mock_service.search.return_value = [sample_receipt]

        params = {}

        result = handlers.handle_search(params)

        assert result["count"] == 1
        assert len(result["receipts"]) == 1
        assert result["receipts"][0]["serial_number"] == "RCP-2026-0001"

        mock_service.search.assert_called_once_with(
            payer_name=None,
            payee_name=None,
            start_date=None,
            end_date=None,
        )

    def test_handle_search_with_filters(self, handlers, mock_service, sample_receipt):
        """Test search with filters."""
        mock_service.search.return_value = [sample_receipt]

        params = {
            "payer_name": "Alice",
            "payee_name": "Bob",
            "start_date": "2026-01-01T00:00:00Z",
            "end_date": "2026-01-31T23:59:59Z",
        }

        result = handlers.handle_search(params)

        assert result["count"] == 1

        # Verify dates were parsed
        call_args = mock_service.search.call_args
        assert call_args[1]["payer_name"] == "Alice"
        assert call_args[1]["payee_name"] == "Bob"
        assert isinstance(call_args[1]["start_date"], datetime)
        assert isinstance(call_args[1]["end_date"], datetime)

    def test_handle_search_empty_results(self, handlers, mock_service):
        """Test search with no results."""
        mock_service.search.return_value = []

        params = {"payer_name": "NonExistent"}

        result = handlers.handle_search(params)

        assert result["count"] == 0
        assert result["receipts"] == []

    def test_handle_search_invalid_date(self, handlers, mock_service):
        """Test search with invalid date format."""
        params = {"start_date": "invalid-date"}

        with pytest.raises(ValidationError, match="Invalid start_date format"):
            handlers.handle_search(params)

        mock_service.search.assert_not_called()

    def test_handle_get_by_serial_success(self, handlers, mock_service, sample_receipt):
        """Test successful retrieval by serial number."""
        mock_service.get_by_serial.return_value = sample_receipt

        params = {"serial_number": "RCP-2026-0001"}

        result = handlers.handle_get_by_serial(params)

        assert result["serial_number"] == "RCP-2026-0001"
        assert result["id"] == str(sample_receipt.id)

        mock_service.get_by_serial.assert_called_once_with("RCP-2026-0001")

    def test_handle_get_by_serial_not_found(self, handlers, mock_service):
        """Test get_by_serial when not found."""
        mock_service.get_by_serial.side_effect = NotFoundError("Receipt not found")

        params = {"serial_number": "RCP-2026-9999"}

        with pytest.raises(NotFoundError):
            handlers.handle_get_by_serial(params)

    def test_receipt_to_dict_conversion(self, handlers, sample_receipt):
        """Test receipt entity to dict conversion."""
        result = handlers._receipt_to_dict(sample_receipt)

        assert isinstance(result["id"], str)
        assert result["serial_number"] == "RCP-2026-0001"
        assert result["amount"] == "100.00"
        assert result["vat_amount"] == "17.00"
        assert result["total_amount"] == "117.00"
        assert isinstance(result["created_at"], str)
        assert "2026-01-03" in result["created_at"]

    def test_receipt_to_dict_with_null_description(self, handlers):
        """Test conversion with null description."""
        receipt = Receipt(
            id=uuid4(),
            serial_number="RCP-2026-0001",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("100.00"),
            currency="USD",
            description=None,
            created_at=datetime(2026, 1, 3, 10, 0, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

        result = handlers._receipt_to_dict(receipt)

        assert result["description"] is None

    def test_handle_update_description_success(
        self, handlers, mock_service, sample_receipt
    ):
        """Test successful description update."""
        receipt_id = sample_receipt.id
        updated_receipt = Receipt(
            id=receipt_id,
            serial_number=sample_receipt.serial_number,
            payer_name=sample_receipt.payer_name,
            payee_name=sample_receipt.payee_name,
            amount=sample_receipt.amount,
            currency=sample_receipt.currency,
            description="Updated description",
            created_at=sample_receipt.created_at,
            vat_amount=sample_receipt.vat_amount,
            total_amount=sample_receipt.total_amount,
        )
        mock_service.update_description.return_value = updated_receipt

        params = {"receipt_id": str(receipt_id), "description": "Updated description"}

        result = handlers.handle_update_description(params)

        assert result["id"] == str(receipt_id)
        assert result["description"] == "Updated description"
        mock_service.update_description.assert_called_once_with(
            receipt_id, "Updated description"
        )

    def test_handle_update_description_clear(
        self, handlers, mock_service, sample_receipt
    ):
        """Test clearing description with null."""
        receipt_id = sample_receipt.id
        updated_receipt = Receipt(
            id=receipt_id,
            serial_number=sample_receipt.serial_number,
            payer_name=sample_receipt.payer_name,
            payee_name=sample_receipt.payee_name,
            amount=sample_receipt.amount,
            currency=sample_receipt.currency,
            description=None,
            created_at=sample_receipt.created_at,
            vat_amount=sample_receipt.vat_amount,
            total_amount=sample_receipt.total_amount,
        )
        mock_service.update_description.return_value = updated_receipt

        params = {"receipt_id": str(receipt_id), "description": None}

        result = handlers.handle_update_description(params)

        assert result["description"] is None
        mock_service.update_description.assert_called_once_with(receipt_id, None)

    def test_handle_update_description_invalid_uuid(self, handlers, mock_service):
        """Test update description with invalid UUID."""
        params = {"receipt_id": "not-a-uuid", "description": "Test"}

        with pytest.raises(ValidationError, match="Invalid UUID format"):
            handlers.handle_update_description(params)

    def test_handle_update_description_not_found(self, handlers, mock_service):
        """Test update description for non-existent receipt."""
        receipt_id = uuid4()
        mock_service.update_description.side_effect = NotFoundError(
            f"Receipt {receipt_id} not found"
        )

        params = {"receipt_id": str(receipt_id), "description": "Test"}

        with pytest.raises(NotFoundError):
            handlers.handle_update_description(params)

    def test_handle_delete_success(self, handlers, mock_service):
        """Test successful receipt deletion."""
        receipt_id = uuid4()
        mock_service.delete.return_value = None

        params = {"receipt_id": str(receipt_id)}

        result = handlers.handle_delete(params)

        assert result["success"] is True
        assert "deleted successfully" in result["message"].lower()
        mock_service.delete.assert_called_once_with(receipt_id)

    def test_handle_delete_invalid_uuid(self, handlers, mock_service):
        """Test delete with invalid UUID."""
        params = {"receipt_id": "not-a-uuid"}

        with pytest.raises(ValidationError, match="Invalid UUID format"):
            handlers.handle_delete(params)

    def test_handle_delete_not_found(self, handlers, mock_service):
        """Test delete for non-existent receipt."""
        receipt_id = uuid4()
        mock_service.delete.side_effect = NotFoundError(
            f"Receipt {receipt_id} not found"
        )

        params = {"receipt_id": str(receipt_id)}

        with pytest.raises(NotFoundError):
            handlers.handle_delete(params)

