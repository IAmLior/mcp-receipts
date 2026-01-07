"""Tests for MCP core dispatcher (transport-agnostic)."""
import pytest
from unittest.mock import Mock, MagicMock
from decimal import Decimal
from datetime import datetime
from uuid import uuid4

from src.mcp_core import MCPDispatcher
from src.mcp.handlers import ToolHandlers
from src.mcp.error_mapper import ErrorMapper
from src.mcp.resources import ResourceManager
from src.mcp.prompts import PromptManager
from src.domain import Receipt
from src.domain.exceptions import NotFoundError, ValidationError


@pytest.fixture
def mock_receipt_service():
    """Create mock receipt service."""
    service = Mock()
    return service


@pytest.fixture
def mock_logger():
    """Create mock logger."""
    return Mock()


@pytest.fixture
def dispatcher(mock_receipt_service, mock_logger):
    """Create MCP dispatcher with mocked dependencies."""
    tool_handlers = ToolHandlers(mock_receipt_service, mock_logger)
    resource_manager = ResourceManager(mock_receipt_service, mock_logger)
    prompt_manager = PromptManager(mock_logger)
    error_mapper = ErrorMapper()

    return MCPDispatcher(
        tool_handlers, resource_manager, prompt_manager, error_mapper, mock_logger
    )


class TestMCPDispatcher:
    """Tests for transport-agnostic MCP dispatcher."""

    def test_list_tools(self, dispatcher):
        """Test listing tools returns all registered tools."""
        response = dispatcher.list_tools()

        assert "tools" in response
        assert len(response["tools"]) == 6  # 6 tools registered

        tool_names = [tool["name"] for tool in response["tools"]]
        assert "receipt.create" in tool_names
        assert "receipt.get" in tool_names
        assert "receipt.search" in tool_names
        assert "receipt.get_by_serial" in tool_names
        assert "receipt.update_description" in tool_names
        assert "receipt.delete" in tool_names

    def test_call_tool_success(self, dispatcher, mock_receipt_service):
        """Test successful tool call."""
        # Setup mock
        receipt_id = uuid4()
        receipt = Receipt(
            id=receipt_id,
            serial_number="2024-000001",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("100.00"),
            currency="USD",
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
            description="Test",
            created_at=datetime(2024, 1, 1, 12, 0, 0),
        )
        mock_receipt_service.create_receipt.return_value = receipt

        # Call tool
        response = dispatcher.call_tool(
            "receipt.create",
            {
                "payer_name": "Alice",
                "payee_name": "Bob",
                "amount": "100.00",
                "currency": "USD",
            },
        )

        # Verify
        assert "result" in response
        assert "error" not in response
        assert response["result"]["id"] == str(receipt_id)
        assert response["result"]["serial_number"] == "2024-000001"

    def test_call_tool_not_found(self, dispatcher):
        """Test calling non-existent tool."""
        response = dispatcher.call_tool("invalid.tool", {})

        assert "error" in response
        assert response["error"]["code"] == "tool_not_found"

    def test_call_tool_with_error(self, dispatcher, mock_receipt_service):
        """Test tool call that raises an exception."""
        mock_receipt_service.get_by_id.side_effect = NotFoundError("Not found")

        response = dispatcher.call_tool(
            "receipt.get", {"receipt_id": str(uuid4())}
        )

        assert "error" in response
        assert response["error"]["code"] == "not_found"

    def test_handle_request_tools_list(self, dispatcher):
        """Test handling tools/list request."""
        request = {"method": "tools/list", "params": {}}
        response = dispatcher.handle_request(request)

        assert "tools" in response

    def test_handle_request_tools_call(self, dispatcher, mock_receipt_service):
        """Test handling tools/call request."""
        receipt_id = uuid4()
        receipt = Receipt(
            id=receipt_id,
            serial_number="2024-000001",
            payer_name="Alice",
            payee_name="Bob",
            amount=Decimal("100.00"),
            currency="USD",
            vat_amount=Decimal("17.00"),
            total_amount=Decimal("117.00"),
            description="Test",
            created_at=datetime.now(),
        )
        mock_receipt_service.create_receipt.return_value = receipt

        request = {
            "method": "tools/call",
            "params": {
                "name": "receipt.create",
                "arguments": {
                    "payer_name": "Alice",
                    "payee_name": "Bob",
                    "amount": "100.00",
                    "currency": "USD",
                },
            },
        }
        response = dispatcher.handle_request(request)

        assert "result" in response

    def test_handle_request_resources_list(self, dispatcher):
        """Test handling resources/list request."""
        request = {"method": "resources/list", "params": {}}
        response = dispatcher.handle_request(request)

        assert "resources" in response

    @pytest.mark.skip(reason="Requires detailed mock setup of service methods")
    def test_handle_request_resources_read(self, dispatcher, mock_receipt_service):
        """Test handling resources/read request."""
        mock_receipt_service.list_receipts.return_value = ([], 0)  # Returns tuple (receipts, total)

        request = {
            "method": "resources/read",
            "params": {"uri": "receipts://recent?limit=10"},
        }
        response = dispatcher.handle_request(request)

        assert "result" in response

    def test_handle_request_prompts_list(self, dispatcher):
        """Test handling prompts/list request."""
        request = {"method": "prompts/list", "params": {}}
        response = dispatcher.handle_request(request)

        assert "prompts" in response

    def test_handle_request_prompts_get(self, dispatcher):
        """Test handling prompts/get request."""
        request = {
            "method": "prompts/get",
            "params": {
                "name": "create_receipt_assistant",  # Actual prompt name from prompts.py
                "arguments": {
                    "user_request": "Create a receipt from Alice to Bob for $100 USD",
                },
            },
        }
        response = dispatcher.handle_request(request)

        assert "result" in response
        assert "messages" in response["result"]

    def test_handle_request_invalid_method(self, dispatcher):
        """Test handling request with invalid method."""
        request = {"method": "invalid/method", "params": {}}
        response = dispatcher.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == "method_not_found"

    def test_handle_request_missing_tool_name(self, dispatcher):
        """Test handling tools/call request without tool name."""
        request = {"method": "tools/call", "params": {"arguments": {}}}
        response = dispatcher.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == "invalid_request"

    def test_handle_request_missing_resource_uri(self, dispatcher):
        """Test handling resources/read request without URI."""
        request = {"method": "resources/read", "params": {}}
        response = dispatcher.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == "invalid_request"

    def test_handle_request_missing_prompt_name(self, dispatcher):
        """Test handling prompts/get request without prompt name."""
        request = {"method": "prompts/get", "params": {"arguments": {}}}
        response = dispatcher.handle_request(request)

        assert "error" in response
        assert response["error"]["code"] == "invalid_request"
