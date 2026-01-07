"""Integration tests for MCP server."""
import pytest
from decimal import Decimal
from datetime import datetime
from uuid import uuid4
from unittest.mock import Mock

from src.domain import Receipt
from src.domain.exceptions import NotFoundError, ValidationError
from src.mcp import MCPServer, ToolHandlers, ErrorMapper


class TestMCPServer:
    """Integration test suite for MCPServer."""

    @pytest.fixture
    def mock_service(self):
        """Create a mock ReceiptService."""
        return Mock()

    @pytest.fixture
    def mock_logger(self):
        """Create a mock logger."""
        return Mock()

    @pytest.fixture
    def server(self, mock_service, mock_logger, mocker):
        """Create MCPServer instance."""
        handlers = ToolHandlers(mock_service, mock_logger)
        resource_manager = mocker.Mock()
        prompt_manager = mocker.Mock()
        error_mapper = ErrorMapper()
        return MCPServer(handlers, resource_manager, prompt_manager, error_mapper, mock_logger)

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

    def test_list_tools(self, server):
        """Test listing available tools."""
        result = server.list_tools()

        assert "tools" in result
        tools = result["tools"]
        assert len(tools) == 6

        tool_names = [t["name"] for t in tools]
        assert "receipt.create" in tool_names
        assert "receipt.get" in tool_names
        assert "receipt.search" in tool_names
        assert "receipt.get_by_serial" in tool_names

        # Check schema structure
        for tool in tools:
            assert "name" in tool
            assert "description" in tool
            assert "inputSchema" in tool

    def test_call_tool_create_success(self, server, mock_service, sample_receipt):
        """Test successful tool call for receipt.create."""
        mock_service.create_receipt.return_value = sample_receipt

        params = {
            "payer_name": "Alice",
            "payee_name": "Bob",
            "amount": "100.00",
            "currency": "USD",
        }

        result = server.call_tool("receipt.create", params)

        assert "result" in result
        assert "error" not in result
        assert result["result"]["serial_number"] == "RCP-2026-0001"

    def test_call_tool_not_found(self, server):
        """Test calling non-existent tool."""
        result = server.call_tool("receipt.invalid", {})

        assert "error" in result
        assert result["error"]["code"] == "tool_not_found"

    def test_call_tool_with_validation_error(self, server, mock_service):
        """Test tool call that raises ValidationError."""
        mock_service.get_by_id.side_effect = ValidationError("Invalid UUID")

        params = {"receipt_id": "invalid-uuid"}

        result = server.call_tool("receipt.get", params)

        assert "error" in result
        assert result["error"]["code"] == "invalid_request"
        assert "Invalid UUID" in result["error"]["message"]

    def test_call_tool_with_not_found_error(self, server, mock_service):
        """Test tool call that raises NotFoundError."""
        mock_service.get_by_serial.side_effect = NotFoundError("Receipt not found")

        params = {"serial_number": "RCP-2026-9999"}

        result = server.call_tool("receipt.get_by_serial", params)

        assert "error" in result
        assert result["error"]["code"] == "not_found"

    def test_handle_request_list_tools(self, server):
        """Test handling tools/list request."""
        request = {"method": "tools/list"}

        result = server.handle_request(request)

        assert "tools" in result
        assert len(result["tools"]) == 6

    def test_handle_request_call_tool(self, server, mock_service, sample_receipt):
        """Test handling tools/call request."""
        mock_service.get_by_serial.return_value = sample_receipt

        request = {
            "method": "tools/call",
            "params": {
                "name": "receipt.get_by_serial",
                "arguments": {"serial_number": "RCP-2026-0001"},
            },
        }

        result = server.handle_request(request)

        assert "result" in result
        assert result["result"]["serial_number"] == "RCP-2026-0001"

    def test_handle_request_missing_tool_name(self, server):
        """Test handling tools/call without tool name."""
        request = {
            "method": "tools/call",
            "params": {"arguments": {}},
        }

        result = server.handle_request(request)

        assert "error" in result
        assert result["error"]["code"] == "invalid_request"
        assert "Missing tool name" in result["error"]["message"]

    def test_handle_request_unknown_method(self, server):
        """Test handling unknown method."""
        request = {"method": "unknown/method"}

        result = server.handle_request(request)

        assert "error" in result
        assert result["error"]["code"] == "method_not_found"

    def test_call_tool_search_multiple_results(self, server, mock_service):
        """Test search returning multiple receipts."""
        receipts = [
            Receipt(
                id=uuid4(),
                serial_number=f"RCP-2026-000{i}",
                payer_name="Alice",
                payee_name="Bob",
                amount=Decimal("100.00"),
                currency="USD",
                description=None,
                created_at=datetime(2026, 1, 3, 10, 0, 0),
                vat_amount=Decimal("17.00"),
                total_amount=Decimal("117.00"),
            )
            for i in range(1, 4)
        ]
        mock_service.search.return_value = receipts

        params = {"payer_name": "Alice"}

        result = server.call_tool("receipt.search", params)

        assert "result" in result
        assert result["result"]["count"] == 3
        assert len(result["result"]["receipts"]) == 3

    def test_server_initialization(self, server, mock_logger):
        """Test server initializes with tools registered."""
        # Check that registration was logged
        mock_logger.info.assert_called()

        # Verify tools are registered
        tools_list = server.list_tools()
        assert len(tools_list["tools"]) == 6
