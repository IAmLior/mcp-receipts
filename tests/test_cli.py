"""Unit tests for CLI."""
import pytest
from unittest.mock import Mock, patch, MagicMock
from io import StringIO
from decimal import Decimal

from src.cli.main import (
    create_receipt_command,
    get_receipt_command,
    search_receipts_command,
    recent_receipts_command,
    update_receipt_command,
    delete_receipt_command,
    create_parser,
    main,
)
from src.sdk.exceptions import NotFoundError, ValidationError as SDKValidationError


@pytest.fixture
def mock_client():
    """Create a mock SDK client."""
    return Mock()


def test_create_receipt_command_success(mock_client):
    """Test successful receipt creation command."""
    mock_client.create_receipt.return_value = {
        "id": "abc-123",
        "serial_number": "RCP-2026-001",
        "payer_name": "John",
        "payee_name": "Acme",
        "amount": "100.00",
        "currency": "ILS",
        "description": "Test",
        "created_at": "2026-01-07T10:00:00Z",
        "vat_amount": "17.00",
        "total_amount": "117.00",
    }

    args = Mock(
        payer="John",
        payee="Acme",
        amount="100.00",
        currency="ILS",
        description="Test",
        date=None,
    )

    result = create_receipt_command(args, mock_client)

    assert result == 0
    mock_client.create_receipt.assert_called_once()


def test_create_receipt_command_invalid_amount(mock_client):
    """Test receipt creation with invalid amount."""
    args = Mock(
        payer="John",
        payee="Acme",
        amount="invalid",
        currency="ILS",
        description=None,
        date=None,
    )

    result = create_receipt_command(args, mock_client)

    assert result == 1
    mock_client.create_receipt.assert_not_called()


def test_create_receipt_command_validation_error(mock_client):
    """Test receipt creation with validation error."""
    mock_client.create_receipt.side_effect = SDKValidationError(
        "Amount must be positive"
    )

    args = Mock(
        payer="John",
        payee="Acme",
        amount="-100",
        currency="ILS",
        description=None,
        date=None,
    )

    result = create_receipt_command(args, mock_client)

    assert result == 1


def test_get_receipt_command_by_id(mock_client):
    """Test getting receipt by ID."""
    mock_client.get_receipt.return_value = {
        "id": "test-id",
        "serial_number": "RCP-2026-002",
        "payer_name": "Alice",
        "payee_name": "Bob",
        "amount": "50.00",
        "currency": "USD",
        "description": None,
        "created_at": "2026-01-07T11:00:00Z",
        "vat_amount": "8.50",
        "total_amount": "58.50",
    }

    args = Mock(id="test-id", serial=None)

    result = get_receipt_command(args, mock_client)

    assert result == 0
    mock_client.get_receipt.assert_called_once_with("test-id")


def test_get_receipt_command_by_serial(mock_client):
    """Test getting receipt by serial number."""
    mock_client.get_by_serial.return_value = {
        "id": "test-id",
        "serial_number": "RCP-2026-002",
    }

    args = Mock(id=None, serial="RCP-2026-002")

    result = get_receipt_command(args, mock_client)

    assert result == 0
    mock_client.get_by_serial.assert_called_once_with("RCP-2026-002")


def test_get_receipt_command_not_found(mock_client):
    """Test getting non-existent receipt."""
    mock_client.get_receipt.side_effect = NotFoundError("Receipt not found")

    args = Mock(id="nonexistent", serial=None)

    result = get_receipt_command(args, mock_client)

    assert result == 1


def test_get_receipt_command_missing_args(mock_client):
    """Test get command without ID or serial."""
    args = Mock(id=None, serial=None)

    result = get_receipt_command(args, mock_client)

    assert result == 1


def test_search_receipts_command(mock_client):
    """Test search receipts command."""
    mock_client.search_receipts.return_value = [
        {"id": "id1", "payer_name": "Alice"},
        {"id": "id2", "payer_name": "Bob"},
    ]

    args = Mock(
        payer="Alice",
        payee=None,
        from_date=None,
        to_date=None,
    )

    result = search_receipts_command(args, mock_client)

    assert result == 0
    mock_client.search_receipts.assert_called_once()


def test_search_receipts_command_with_dates(mock_client):
    """Test search receipts with date filters."""
    mock_client.search_receipts.return_value = []

    args = Mock(
        payer=None,
        payee=None,
        from_date="2026-01-01T00:00:00",
        to_date="2026-01-31T23:59:59",
    )

    result = search_receipts_command(args, mock_client)

    assert result == 0


def test_search_receipts_command_invalid_date(mock_client):
    """Test search with invalid date format."""
    args = Mock(
        payer=None,
        payee=None,
        from_date="invalid-date",
        to_date=None,
    )

    result = search_receipts_command(args, mock_client)

    assert result == 1


def test_recent_receipts_command(mock_client):
    """Test recent receipts command."""
    mock_client.get_recent.return_value = [
        {"id": "id1"},
        {"id": "id2"},
    ]

    args = Mock(limit=10)

    result = recent_receipts_command(args, mock_client)

    assert result == 0
    mock_client.get_recent.assert_called_once_with(limit=10)


def test_update_receipt_command_success(mock_client):
    """Test successful receipt update."""
    mock_client.update_description.return_value = {
        "id": "test-id",
        "description": "Updated",
    }

    args = Mock(id="test-id", description="Updated")

    result = update_receipt_command(args, mock_client)

    assert result == 0
    mock_client.update_description.assert_called_once_with(
        receipt_id="test-id", description="Updated"
    )


def test_update_receipt_command_not_found(mock_client):
    """Test updating non-existent receipt."""
    mock_client.update_description.side_effect = NotFoundError("Not found")

    args = Mock(id="nonexistent", description="Updated")

    result = update_receipt_command(args, mock_client)

    assert result == 1


def test_delete_receipt_command_with_force(mock_client):
    """Test deleting receipt with force flag."""
    mock_client.delete_receipt.return_value = True

    args = Mock(id="test-id", force=True)

    result = delete_receipt_command(args, mock_client)

    assert result == 0
    mock_client.delete_receipt.assert_called_once_with("test-id")


def test_delete_receipt_command_with_confirmation(mock_client, monkeypatch):
    """Test deleting receipt with user confirmation."""
    mock_client.delete_receipt.return_value = True
    monkeypatch.setattr("builtins.input", lambda _: "y")

    args = Mock(id="test-id", force=False)

    result = delete_receipt_command(args, mock_client)

    assert result == 0
    mock_client.delete_receipt.assert_called_once()


def test_delete_receipt_command_cancelled(mock_client, monkeypatch):
    """Test cancelling receipt deletion."""
    monkeypatch.setattr("builtins.input", lambda _: "n")

    args = Mock(id="test-id", force=False)

    result = delete_receipt_command(args, mock_client)

    assert result == 0
    mock_client.delete_receipt.assert_not_called()


def test_delete_receipt_command_not_found(mock_client):
    """Test deleting non-existent receipt."""
    mock_client.delete_receipt.side_effect = NotFoundError("Not found")

    args = Mock(id="nonexistent", force=True)

    result = delete_receipt_command(args, mock_client)

    assert result == 1


def test_parser_create_subcommand():
    """Test parser for create subcommand."""
    parser = create_parser()
    args = parser.parse_args(
        [
            "create",
            "--payer",
            "John",
            "--payee",
            "Acme",
            "--amount",
            "100",
            "--currency",
            "ILS",
        ]
    )

    assert args.command == "create"
    assert args.payer == "John"
    assert args.payee == "Acme"
    assert args.amount == "100"
    assert args.currency == "ILS"


def test_parser_get_subcommand_with_id():
    """Test parser for get subcommand with ID."""
    parser = create_parser()
    args = parser.parse_args(["get", "--id", "test-id"])

    assert args.command == "get"
    assert args.id == "test-id"
    assert args.serial is None


def test_parser_get_subcommand_with_serial():
    """Test parser for get subcommand with serial."""
    parser = create_parser()
    args = parser.parse_args(["get", "--serial", "RCP-2026-001"])

    assert args.command == "get"
    assert args.id is None
    assert args.serial == "RCP-2026-001"


def test_parser_search_subcommand():
    """Test parser for search subcommand."""
    parser = create_parser()
    args = parser.parse_args(
        [
            "search",
            "--payer",
            "Alice",
            "--from",
            "2026-01-01",
        ]
    )

    assert args.command == "search"
    assert args.payer == "Alice"
    assert args.from_date == "2026-01-01"


def test_parser_recent_subcommand():
    """Test parser for recent subcommand."""
    parser = create_parser()
    args = parser.parse_args(["recent", "--limit", "20"])

    assert args.command == "recent"
    assert args.limit == 20


def test_parser_update_subcommand():
    """Test parser for update subcommand."""
    parser = create_parser()
    args = parser.parse_args(
        ["update", "--id", "test-id", "--description", "New desc"]
    )

    assert args.command == "update"
    assert args.id == "test-id"
    assert args.description == "New desc"


def test_parser_delete_subcommand():
    """Test parser for delete subcommand."""
    parser = create_parser()
    args = parser.parse_args(["delete", "--id", "test-id", "--force"])

    assert args.command == "delete"
    assert args.id == "test-id"
    assert args.force is True


def test_main_no_command():
    """Test main with no command."""
    with patch("sys.argv", ["receipts"]):
        result = main()
        assert result == 1
