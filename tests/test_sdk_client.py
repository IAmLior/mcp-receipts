"""Unit tests for SDK client."""
import pytest
from unittest.mock import Mock, patch, MagicMock
from datetime import datetime
from decimal import Decimal

from src.sdk import ReceiptClient
from src.sdk.exceptions import (
    SDKError,
    ConnectionError as SDKConnectionError,
    NotFoundError,
    ValidationError as SDKValidationError,
    ServerError,
)


@pytest.fixture
def mock_session():
    """Create a mock requests session."""
    with patch("src.sdk.client.requests.Session") as MockSession:
        mock_session = MagicMock()
        MockSession.return_value = mock_session
        yield mock_session


@pytest.fixture
def client(mock_session):
    """Create a client with mocked session."""
    return ReceiptClient(base_url="http://test-server:8000", timeout=10)


def test_client_initialization():
    """Test client initialization with custom parameters."""
    client = ReceiptClient(base_url="http://custom:9000", timeout=60)
    assert client._base_url == "http://custom:9000"
    assert client._timeout == 60


def test_client_initialization_from_env():
    """Test client initialization from environment variable."""
    with patch.dict("os.environ", {"MCP_SERVER_URL": "http://env-server:7000"}):
        client = ReceiptClient()
        assert client._base_url == "http://env-server:7000"


def test_create_receipt_success(client, mock_session):
    """Test successful receipt creation."""
    # Mock successful response
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {
            "id": "abc-123",
            "serial_number": "RCP-2026-001",
            "payer_name": "John Doe",
            "payee_name": "Acme Corp",
            "amount": "100.00",
            "currency": "ILS",
            "description": "Test",
            "created_at": "2026-01-07T10:00:00Z",
            "vat_amount": "17.00",
            "total_amount": "117.00",
        }
    }
    mock_session.post.return_value = mock_response

    result = client.create_receipt(
        payer_name="John Doe",
        payee_name="Acme Corp",
        amount=Decimal("100.00"),
        currency="ILS",
        description="Test",
    )

    assert result["id"] == "abc-123"
    assert result["serial_number"] == "RCP-2026-001"
    assert result["vat_amount"] == "17.00"

    # Verify request was made correctly
    mock_session.post.assert_called_once()
    call_args = mock_session.post.call_args
    assert call_args[0][0] == "http://test-server:8000/tools/call"
    assert call_args[1]["json"]["name"] == "receipt.create"
    assert call_args[1]["json"]["arguments"]["payer_name"] == "John Doe"


def test_create_receipt_with_date(client, mock_session):
    """Test receipt creation with custom date."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {"result": {"id": "test-id"}}
    mock_session.post.return_value = mock_response

    custom_date = datetime(2026, 1, 1, 12, 0, 0)
    client.create_receipt(
        payer_name="Payer",
        payee_name="Payee",
        amount=Decimal("50"),
        currency="USD",
        date=custom_date,
    )

    call_args = mock_session.post.call_args
    assert "date" in call_args[1]["json"]["arguments"]
    assert call_args[1]["json"]["arguments"]["date"] == "2026-01-01T12:00:00"


def test_get_receipt_success(client, mock_session):
    """Test successful receipt retrieval."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {
            "id": "test-id",
            "serial_number": "RCP-2026-002",
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "200.00",
            "currency": "USD",
            "description": None,
            "created_at": "2026-01-07T11:00:00Z",
            "vat_amount": "34.00",
            "total_amount": "234.00",
        }
    }
    mock_session.post.return_value = mock_response

    result = client.get_receipt("test-id")

    assert result["id"] == "test-id"
    assert result["payer_name"] == "Alice"

    call_args = mock_session.post.call_args
    assert call_args[1]["json"]["name"] == "receipt.get"
    assert call_args[1]["json"]["arguments"]["receipt_id"] == "test-id"


def test_get_receipt_not_found(client, mock_session):
    """Test receipt not found error."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "error": {
            "code": "NOT_FOUND",
            "message": "Receipt not found",
        }
    }
    mock_session.post.return_value = mock_response

    with pytest.raises(NotFoundError) as exc_info:
        client.get_receipt("nonexistent-id")

    assert "not found" in str(exc_info.value).lower()


def test_get_by_serial_success(client, mock_session):
    """Test getting receipt by serial number."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {"id": "test-id", "serial_number": "RCP-2026-003"}
    }
    mock_session.post.return_value = mock_response

    result = client.get_by_serial("RCP-2026-003")

    assert result["serial_number"] == "RCP-2026-003"

    call_args = mock_session.post.call_args
    assert call_args[1]["json"]["name"] == "receipt.get_by_serial"


def test_search_receipts_no_filters(client, mock_session):
    """Test searching receipts without filters."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {
            "receipts": [
                {"id": "id1", "payer_name": "Alice"},
                {"id": "id2", "payer_name": "Bob"},
            ],
            "count": 2,
        }
    }
    mock_session.post.return_value = mock_response

    results = client.search_receipts()

    assert len(results) == 2
    assert results[0]["id"] == "id1"

    call_args = mock_session.post.call_args
    assert call_args[1]["json"]["name"] == "receipt.search"
    assert call_args[1]["json"]["arguments"] == {}


def test_search_receipts_with_filters(client, mock_session):
    """Test searching receipts with filters."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {"receipts": [{"id": "filtered"}], "count": 1}
    }
    mock_session.post.return_value = mock_response

    start = datetime(2026, 1, 1)
    end = datetime(2026, 1, 31)

    results = client.search_receipts(
        payer_name="Alice",
        payee_name="Bob",
        start_date=start,
        end_date=end,
    )

    assert len(results) == 1

    call_args = mock_session.post.call_args
    args = call_args[1]["json"]["arguments"]
    assert args["payer_name"] == "Alice"
    assert args["payee_name"] == "Bob"
    assert "2026-01-01" in args["start_date"]
    assert "2026-01-31" in args["end_date"]


def test_get_recent(client, mock_session):
    """Test getting recent receipts."""
    mock_response = Mock()
    mock_response.status_code = 200
    # Create 15 receipts
    receipts = [{"id": f"id{i}"} for i in range(15)]
    mock_response.json.return_value = {
        "result": {"receipts": receipts, "count": 15}
    }
    mock_session.post.return_value = mock_response

    results = client.get_recent(limit=10)

    # Should return last 10
    assert len(results) == 10
    assert results[0]["id"] == "id5"  # Last 10 out of 15


def test_update_description(client, mock_session):
    """Test updating receipt description."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {"id": "test-id", "description": "Updated"}
    }
    mock_session.post.return_value = mock_response

    result = client.update_description("test-id", "Updated")

    assert result["description"] == "Updated"

    call_args = mock_session.post.call_args
    assert call_args[1]["json"]["name"] == "receipt.update_description"
    assert call_args[1]["json"]["arguments"]["receipt_id"] == "test-id"
    assert call_args[1]["json"]["arguments"]["description"] == "Updated"


def test_delete_receipt_success(client, mock_session):
    """Test successful receipt deletion."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "result": {"success": True, "message": "Deleted"}
    }
    mock_session.post.return_value = mock_response

    result = client.delete_receipt("test-id")

    assert result is True

    call_args = mock_session.post.call_args
    assert call_args[1]["json"]["name"] == "receipt.delete"


def test_connection_timeout(client, mock_session):
    """Test connection timeout handling."""
    import requests

    mock_session.post.side_effect = requests.exceptions.Timeout()

    with pytest.raises(SDKConnectionError) as exc_info:
        client.create_receipt(
            payer_name="Test",
            payee_name="Test",
            amount=Decimal("100"),
            currency="USD",
        )

    assert "timeout" in str(exc_info.value).lower()


def test_connection_error(client, mock_session):
    """Test connection error handling."""
    import requests

    mock_session.post.side_effect = requests.exceptions.ConnectionError()

    with pytest.raises(SDKConnectionError) as exc_info:
        client.get_receipt("test-id")

    assert "connect" in str(exc_info.value).lower()


def test_http_error(client, mock_session):
    """Test HTTP error handling."""
    import requests

    mock_response = Mock()
    mock_response.status_code = 500
    mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError(
        response=mock_response
    )
    mock_session.post.return_value = mock_response

    with pytest.raises(ServerError) as exc_info:
        client.get_receipt("test-id")

    assert exc_info.value.status_code == 500


def test_validation_error(client, mock_session):
    """Test validation error mapping."""
    mock_response = Mock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "error": {
            "code": "VALIDATION_ERROR",
            "message": "Invalid amount",
        }
    }
    mock_session.post.return_value = mock_response

    with pytest.raises(SDKValidationError) as exc_info:
        client.create_receipt(
            payer_name="Test",
            payee_name="Test",
            amount=Decimal("-100"),
            currency="USD",
        )

    assert "invalid" in str(exc_info.value).lower()


def test_context_manager(mock_session):
    """Test client as context manager."""
    with ReceiptClient() as client:
        assert client is not None

    mock_session.close.assert_called_once()


def test_close(client, mock_session):
    """Test explicit close."""
    client.close()
    mock_session.close.assert_called_once()
