"""Tests for Web UI."""
import pytest
from decimal import Decimal
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient

from src.web.app import app


@pytest.fixture
def client():
    """Create test client."""
    return TestClient(app)


@pytest.fixture
def mock_receipt_client():
    """Mock SDK ReceiptClient."""
    with patch("src.web.routes.home.ReceiptClient") as mock:
        yield mock


def test_home_page_loads(client, mock_receipt_client):
    """Test home page loads successfully."""
    # Mock receipts
    mock_client_instance = Mock()
    mock_client_instance.get_recent.return_value = [
        {
            "id": "test-id-1",
            "serial_number": "RCP-2026-001",
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "100.00",
            "currency": "ILS",
            "total_amount": "117.00",
            "created_at": "2026-01-08T10:00:00Z",
        }
    ]
    mock_receipt_client.return_value.__enter__.return_value = mock_client_instance
    
    response = client.get("/")
    
    assert response.status_code == 200
    assert b"Recent Receipts" in response.content
    assert b"RCP-2026-001" in response.content


def test_create_form_loads(client):
    """Test create receipt form loads."""
    response = client.get("/create")
    
    assert response.status_code == 200
    assert b"Create New Receipt" in response.content
    assert b"payer_name" in response.content


def test_create_receipt_success(client):
    """Test successful receipt creation."""
    with patch("src.web.routes.create.ReceiptClient") as mock_client:
        mock_instance = Mock()
        mock_instance.create_receipt.return_value = {
            "id": "new-receipt-id",
            "serial_number": "RCP-2026-002",
            "payer_name": "Charlie",
            "payee_name": "Diana",
            "amount": "200.00",
            "currency": "USD",
            "vat_amount": "34.00",
            "total_amount": "234.00",
            "created_at": "2026-01-08T11:00:00Z",
        }
        mock_client.return_value.__enter__.return_value = mock_instance
        
        response = client.post(
            "/create",
            data={
                "payer_name": "Charlie",
                "payee_name": "Diana",
                "amount": "200.00",
                "currency": "USD",
            },
            follow_redirects=False,
        )
        
        assert response.status_code == 303
        assert "/receipt/new-receipt-id" in response.headers["location"]


def test_create_receipt_validation_error(client):
    """Test receipt creation with invalid amount."""
    response = client.post(
        "/create",
        data={
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "invalid",
            "currency": "ILS",
        },
    )
    
    assert response.status_code == 400
    assert b"Invalid amount" in response.content


def test_search_page_loads(client):
    """Test search page loads."""
    response = client.get("/search")
    
    assert response.status_code == 200
    assert b"Search Receipts" in response.content


def test_search_with_filters(client):
    """Test search with filters."""
    with patch("src.web.routes.search.ReceiptClient") as mock_client:
        mock_instance = Mock()
        mock_instance.search_receipts.return_value = [
            {
                "id": "found-id",
                "serial_number": "RCP-2026-003",
                "payer_name": "Alice",
                "payee_name": "Bob",
                "amount": "50.00",
                "currency": "EUR",
                "total_amount": "58.50",
                "created_at": "2026-01-08T12:00:00Z",
            }
        ]
        mock_client.return_value.__enter__.return_value = mock_instance
        
        response = client.get("/search?payer_name=Alice")
        
        assert response.status_code == 200
        assert b"RCP-2026-003" in response.content
        assert b"Found 1 receipt" in response.content


def test_receipt_details_page(client):
    """Test receipt details page."""
    with patch("src.web.routes.details.ReceiptClient") as mock_client:
        mock_instance = Mock()
        mock_instance.get_receipt.return_value = {
            "id": "detail-id",
            "serial_number": "RCP-2026-004",
            "payer_name": "Eve",
            "payee_name": "Frank",
            "amount": "150.00",
            "currency": "GBP",
            "description": "Test transaction",
            "vat_amount": "25.50",
            "total_amount": "175.50",
            "created_at": "2026-01-08T13:00:00Z",
        }
        mock_client.return_value.__enter__.return_value = mock_instance
        
        response = client.get("/receipt/detail-id")
        
        assert response.status_code == 200
        assert b"RCP-2026-004" in response.content
        assert b"Eve" in response.content
        assert b"Frank" in response.content


def test_receipt_not_found(client):
    """Test receipt not found error."""
    from src.sdk.exceptions import NotFoundError
    
    with patch("src.web.routes.details.ReceiptClient") as mock_client:
        mock_instance = Mock()
        mock_instance.get_receipt.side_effect = NotFoundError("Receipt not found")
        mock_client.return_value.__enter__.return_value = mock_instance
        
        response = client.get("/receipt/nonexistent-id")
        
        assert response.status_code == 404
        assert b"Receipt Not Found" in response.content


def test_404_handler(client):
    """Test 404 error handler."""
    response = client.get("/nonexistent-page")
    
    assert response.status_code == 404
    assert b"Page Not Found" in response.content
