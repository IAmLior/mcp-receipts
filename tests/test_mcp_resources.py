"""Tests for MCP resources."""
import json
import pytest
from datetime import datetime
from decimal import Decimal
from uuid import uuid4

from src.mcp.resources import ResourceManager
from src.domain import Receipt
from src.domain.exceptions import ValidationError, NotFoundError


class TestResourceManager:
    """Test ResourceManager functionality."""

    @pytest.fixture
    def mock_service(self, mocker):
        """Create a mock receipt service."""
        return mocker.Mock()

    @pytest.fixture
    def mock_logger(self, mocker):
        """Create a mock logger."""
        return mocker.Mock()

    @pytest.fixture
    def resource_manager(self, mock_service, mock_logger):
        """Create a ResourceManager instance."""
        return ResourceManager(mock_service, mock_logger)

    @pytest.fixture
    def sample_receipt(self):
        """Create a sample receipt for testing."""
        return Receipt(
            id=uuid4(),
            serial_number="2026-000001",
            payer_name="John Doe",
            payee_name="Jane Smith",
            amount=Decimal("100.00"),
            currency="USD",
            description="Test payment",
            created_at=datetime(2026, 1, 7, 10, 30, 0),
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
        )

    def test_list_resources(self, resource_manager):
        """Test listing available resources."""
        result = resource_manager.list_resources()

        assert "resources" in result
        resources = result["resources"]
        assert len(resources) == 3

        # Check static resource
        schema_resource = next(r for r in resources if r["uri"] == "receipts://schema")
        assert schema_resource["name"] == "Receipt Schema"
        assert schema_resource["mimeType"] == "application/json"

        # Check dynamic resources
        recent_resource = next(
            r for r in resources if "recent" in r["uri"]
        )
        assert recent_resource["name"] == "Recent Receipts"

        by_id_resource = next(r for r in resources if "by-id" in r["uri"])
        assert by_id_resource["name"] == "Receipt By ID"

    def test_get_schema_resource(self, resource_manager):
        """Test retrieving the schema static resource."""
        result = resource_manager.get_resource("receipts://schema")

        assert result["uri"] == "receipts://schema"
        assert result["mimeType"] == "application/json"
        assert "contents" in result

        # Parse and validate schema
        schema = json.loads(result["contents"])
        assert schema["type"] == "object"
        assert schema["title"] == "Receipt"
        assert "properties" in schema
        assert "id" in schema["properties"]
        assert "serial_number" in schema["properties"]
        assert "amount" in schema["properties"]

    def test_get_recent_resource_default(
        self, resource_manager, mock_service, sample_receipt
    ):
        """Test retrieving recent receipts with default limit."""
        # Setup mock
        mock_service.search.return_value = [sample_receipt]

        result = resource_manager.get_resource("receipts://recent")

        # Verify service was called
        mock_service.search.assert_called_once_with(
            payer_name=None, payee_name=None, start_date=None, end_date=None
        )

        assert result["uri"] == "receipts://recent"
        assert result["mimeType"] == "application/json"

        # Parse and validate content
        content = json.loads(result["contents"])
        assert "receipts" in content
        assert "count" in content
        assert content["count"] == 1
        assert content["receipts"][0]["serial_number"] == "2026-000001"

    def test_get_recent_resource_with_limit(
        self, resource_manager, mock_service, sample_receipt
    ):
        """Test retrieving recent receipts with custom limit."""
        # Create multiple receipts
        receipts = [
            Receipt(
                id=uuid4(),
                serial_number=f"2026-{i:06d}",
                payer_name="John",
                payee_name="Jane",
                amount=Decimal("100.00"),
                currency="USD",
                description=None,
                created_at=datetime(2026, 1, i + 1, 10, 0, 0),
                vat_amount=Decimal("17.00"),
                total_amount=Decimal("117.00"),
            )
            for i in range(20)
        ]
        mock_service.search.return_value = receipts

        result = resource_manager.get_resource("receipts://recent?limit=5")

        # Parse content
        content = json.loads(result["contents"])
        assert content["count"] == 5

        # Verify it returns most recent (sorted by created_at desc)
        serials = [r["serial_number"] for r in content["receipts"]]
        assert serials[0] == "2026-000019"  # Most recent

    def test_get_recent_resource_invalid_limit(self, resource_manager):
        """Test invalid limit parameter."""
        with pytest.raises(ValidationError, match="Invalid limit parameter"):
            resource_manager.get_resource("receipts://recent?limit=invalid")

    def test_get_recent_resource_limit_out_of_range(self, resource_manager):
        """Test limit parameter out of range."""
        with pytest.raises(ValidationError, match="Limit must be between 1 and 100"):
            resource_manager.get_resource("receipts://recent?limit=0")

        with pytest.raises(ValidationError, match="Limit must be between 1 and 100"):
            resource_manager.get_resource("receipts://recent?limit=101")

    def test_get_by_id_resource(
        self, resource_manager, mock_service, sample_receipt
    ):
        """Test retrieving receipt by ID resource."""
        receipt_id = sample_receipt.id
        mock_service.get_by_id.return_value = sample_receipt

        result = resource_manager.get_resource(f"receipts://by-id/{receipt_id}")

        # Verify service was called
        mock_service.get_by_id.assert_called_once_with(receipt_id)

        assert result["uri"] == f"receipts://by-id/{receipt_id}"
        assert result["mimeType"] == "application/json"

        # Parse and validate content
        content = json.loads(result["contents"])
        assert content["id"] == str(receipt_id)
        assert content["serial_number"] == "2026-000001"
        assert content["amount"] == "100.00"

    def test_get_by_id_resource_invalid_uuid(self, resource_manager):
        """Test by-id resource with invalid UUID."""
        with pytest.raises(ValidationError, match="Invalid by-id resource URI"):
            resource_manager.get_resource("receipts://by-id/not-a-uuid")

    def test_get_by_id_resource_not_found(self, resource_manager, mock_service):
        """Test by-id resource when receipt not found."""
        receipt_id = uuid4()
        mock_service.get_by_id.side_effect = NotFoundError(f"Receipt {receipt_id} not found")

        with pytest.raises(NotFoundError):
            resource_manager.get_resource(f"receipts://by-id/{receipt_id}")

    def test_get_resource_invalid_scheme(self, resource_manager):
        """Test invalid resource URI scheme."""
        with pytest.raises(ValidationError, match="Invalid resource URI scheme"):
            resource_manager.get_resource("http://invalid")

    def test_get_resource_not_found(self, resource_manager):
        """Test unknown resource URI."""
        with pytest.raises(NotFoundError, match="Resource not found"):
            resource_manager.get_resource("receipts://unknown")
