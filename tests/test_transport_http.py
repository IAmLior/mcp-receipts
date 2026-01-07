"""Tests for HTTP transport with FastAPI."""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import Mock

from src.transport.http_fastapi import HTTPTransport


@pytest.fixture
def mock_logger():
    """Create mock logger."""
    return Mock()


@pytest.fixture
def mock_handler():
    """Create mock request handler."""
    return Mock()


@pytest.fixture
def http_transport(mock_logger):
    """Create HTTP transport instance."""
    return HTTPTransport(host="127.0.0.1", port=8000, logger=mock_logger)


@pytest.fixture
def client(http_transport, mock_handler):
    """Create FastAPI test client with configured handler."""
    http_transport.set_request_handler(mock_handler)
    return TestClient(http_transport._app)


class TestHTTPTransport:
    """Tests for HTTP transport."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_tools_list(self, client, mock_handler):
        """Test POST /tools/list endpoint."""
        mock_handler.return_value = {
            "tools": [
                {"name": "receipt.create", "description": "Create a receipt"}
            ]
        }

        response = client.post("/tools/list")

        assert response.status_code == 200
        data = response.json()
        # Response is wrapped in MCPResponse model with result/error fields
        # The tools list is at top level since it's not wrapped in {"result": ...}
        assert "result" in data or "tools" in data

        # Verify handler was called with correct request
        mock_handler.assert_called_once()
        call_args = mock_handler.call_args[0][0]
        assert call_args["method"] == "tools/list"

    def test_tools_call(self, client, mock_handler):
        """Test POST /tools/call endpoint."""
        mock_handler.return_value = {
            "result": {"id": "123", "serial_number": "2024-000001"}
        }

        response = client.post(
            "/tools/call",
            json={
                "name": "receipt.create",
                "arguments": {
                    "payer_name": "Alice",
                    "payee_name": "Bob",
                    "amount": "100.00",
                    "currency": "USD",
                },
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert data["result"]["id"] == "123"

        # Verify handler was called
        mock_handler.assert_called_once()
        call_args = mock_handler.call_args[0][0]
        assert call_args["method"] == "tools/call"
        assert call_args["params"]["name"] == "receipt.create"
        assert call_args["params"]["arguments"]["payer_name"] == "Alice"

    def test_tools_call_with_error(self, client, mock_handler):
        """Test POST /tools/call with error response."""
        mock_handler.return_value = {
            "error": {"code": "not_found", "message": "Receipt not found"}
        }

        response = client.post(
            "/tools/call",
            json={"name": "receipt.get", "arguments": {"receipt_id": "invalid"}},
        )

        assert response.status_code == 200
        data = response.json()
        assert "error" in data
        assert data["error"]["code"] == "not_found"

    def test_resources_list(self, client, mock_handler):
        """Test POST /resources/list endpoint."""
        mock_handler.return_value = {
            "resources": [
                {"uri": "receipts://schema", "name": "Receipt Schema"}
            ]
        }

        response = client.post("/resources/list")

        assert response.status_code == 200
        data = response.json()
        assert "result" in data or "resources" in data

        mock_handler.assert_called_once()
        call_args = mock_handler.call_args[0][0]
        assert call_args["method"] == "resources/list"

    def test_resources_read(self, client, mock_handler):
        """Test POST /resources/read endpoint."""
        mock_handler.return_value = {
            "result": {
                "uri": "receipts://recent?limit=10",
                "contents": [{"text": "[]"}],
            }
        }

        response = client.post(
            "/resources/read", json={"uri": "receipts://recent?limit=10"}
        )

        assert response.status_code == 200
        data = response.json()
        assert "result" in data

        mock_handler.assert_called_once()
        call_args = mock_handler.call_args[0][0]
        assert call_args["method"] == "resources/read"
        assert call_args["params"]["uri"] == "receipts://recent?limit=10"

    def test_prompts_list(self, client, mock_handler):
        """Test POST /prompts/list endpoint."""
        mock_handler.return_value = {
            "prompts": [
                {"name": "create_receipt", "description": "Create receipt prompt"}
            ]
        }

        response = client.post("/prompts/list")

        assert response.status_code == 200
        data = response.json()
        assert "result" in data or "prompts" in data

        mock_handler.assert_called_once()
        call_args = mock_handler.call_args[0][0]
        assert call_args["method"] == "prompts/list"

    def test_prompts_get(self, client, mock_handler):
        """Test POST /prompts/get endpoint."""
        mock_handler.return_value = {
            "result": {
                "messages": [
                    {
                        "role": "user",
                        "content": {"type": "text", "text": "Create receipt"},
                    }
                ]
            }
        }

        response = client.post(
            "/prompts/get",
            json={
                "name": "create_receipt",
                "arguments": {
                    "payer": "Alice",
                    "payee": "Bob",
                    "amount": "100.00",
                    "currency": "USD",
                },
            },
        )

        assert response.status_code == 200
        data = response.json()
        assert "result" in data
        assert "messages" in data["result"]

        mock_handler.assert_called_once()
        call_args = mock_handler.call_args[0][0]
        assert call_args["method"] == "prompts/get"
        assert call_args["params"]["name"] == "create_receipt"

    def test_handler_not_set_error(self, http_transport):
        """Test that transport raises error if handler not set."""
        client = TestClient(http_transport._app)

        response = client.post("/tools/list")
        # FastAPI catches the HTTPException and returns it as a response
        assert response.status_code == 500

    def test_set_request_handler(self, http_transport, mock_handler):
        """Test setting request handler."""
        http_transport.set_request_handler(mock_handler)

        # Should not raise
        client = TestClient(http_transport._app)
        mock_handler.return_value = {"tools": []}
        response = client.post("/tools/list")
        assert response.status_code == 200
