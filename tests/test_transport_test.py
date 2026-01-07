"""Tests for test transport (swappability proof)."""
import pytest
from unittest.mock import Mock

from src.transport.test_transport import InMemoryTestTransport


@pytest.fixture
def mock_logger():
    """Create mock logger."""
    return Mock()


@pytest.fixture
def mock_handler():
    """Create mock request handler."""
    handler = Mock()
    handler.return_value = {"result": {"success": True}}
    return handler


@pytest.fixture
def test_transport(mock_logger, mock_handler):
    """Create test transport with handler."""
    transport = InMemoryTestTransport(mock_logger)
    transport.set_request_handler(mock_handler)
    return transport


class TestInMemoryTransport:
    """Tests for in-memory test transport."""

    def test_start_stop(self, test_transport):
        """Test starting and stopping transport."""
        assert not test_transport._running

        test_transport.start()
        assert test_transport._running

        test_transport.stop()
        assert not test_transport._running

    def test_send_request_success(self, test_transport, mock_handler):
        """Test sending request through transport."""
        test_transport.start()

        request = {"method": "tools/list", "params": {}}
        response = test_transport.send_request(request)

        assert response == {"result": {"success": True}}
        mock_handler.assert_called_once_with(request)

    def test_send_request_not_running(self, test_transport):
        """Test sending request when transport not running."""
        request = {"method": "tools/list", "params": {}}

        with pytest.raises(RuntimeError, match="Transport not running"):
            test_transport.send_request(request)

    def test_send_request_no_handler(self, mock_logger):
        """Test sending request without handler set."""
        transport = InMemoryTestTransport(mock_logger)
        # start() should raise if handler not set
        with pytest.raises(RuntimeError, match="Request handler not set"):
            transport.start()

    def test_get_requests(self, test_transport):
        """Test retrieving request history."""
        test_transport.start()

        requests = [
            {"method": "tools/list", "params": {}},
            {"method": "tools/call", "params": {"name": "receipt.create"}},
        ]

        for req in requests:
            test_transport.send_request(req)

        captured = test_transport.get_requests()
        assert len(captured) == 2
        assert captured[0]["method"] == "tools/list"
        assert captured[1]["method"] == "tools/call"

    def test_get_responses(self, test_transport, mock_handler):
        """Test retrieving response history."""
        test_transport.start()

        mock_handler.side_effect = [
            {"result": {"count": 1}},
            {"result": {"count": 2}},
        ]

        test_transport.send_request({"method": "test1", "params": {}})
        test_transport.send_request({"method": "test2", "params": {}})

        responses = test_transport.get_responses()
        assert len(responses) == 2
        assert responses[0]["result"]["count"] == 1
        assert responses[1]["result"]["count"] == 2

    def test_clear_history(self, test_transport):
        """Test clearing request/response history."""
        test_transport.start()

        test_transport.send_request({"method": "tools/list", "params": {}})
        test_transport.send_request({"method": "tools/list", "params": {}})

        assert len(test_transport.get_requests()) == 2
        assert len(test_transport.get_responses()) == 2

        test_transport.clear_history()

        assert len(test_transport.get_requests()) == 0
        assert len(test_transport.get_responses()) == 0

    def test_multiple_requests(self, test_transport, mock_handler):
        """Test handling multiple sequential requests."""
        test_transport.start()

        for i in range(10):
            request = {"method": f"test{i}", "params": {}}
            response = test_transport.send_request(request)
            assert response == {"result": {"success": True}}

        assert len(test_transport.get_requests()) == 10
        assert len(test_transport.get_responses()) == 10
        assert mock_handler.call_count == 10


class TestTransportSwappability:
    """Tests proving transport swappability without changing MCP core."""

    def test_different_transports_same_interface(self, mock_logger, mock_handler):
        """
        Test that different transport implementations work with same handler.

        This proves transport swappability - the MCP core dispatcher
        doesn't know or care about the transport implementation.
        """
        from src.transport.stdio_transport import StdioTransport

        # Create two different transports
        test_transport = InMemoryTestTransport(mock_logger)
        stdio_transport = StdioTransport(mock_logger)

        # Both accept the same handler
        test_transport.set_request_handler(mock_handler)
        stdio_transport.set_request_handler(mock_handler)

        # Both have the same interface
        assert hasattr(test_transport, "start")
        assert hasattr(test_transport, "stop")
        assert hasattr(test_transport, "set_request_handler")

        assert hasattr(stdio_transport, "start")
        assert hasattr(stdio_transport, "stop")
        assert hasattr(stdio_transport, "set_request_handler")

        # Test transport can be used directly
        test_transport.start()
        request = {"method": "tools/list", "params": {}}
        response = test_transport.send_request(request)

        assert response == {"result": {"success": True}}
        mock_handler.assert_called_once_with(request)

    def test_handler_independent_of_transport(self, mock_logger):
        """
        Test that handler logic is independent of transport.

        The same handler function works with any transport implementation.
        """

        def custom_handler(request):
            """Custom handler that doesn't know about transport."""
            if request["method"] == "tools/list":
                return {"tools": ["tool1", "tool2"]}
            return {"error": {"code": "unknown_method"}}

        # Use handler with test transport
        transport = InMemoryTestTransport(mock_logger)
        transport.set_request_handler(custom_handler)
        transport.start()

        response = transport.send_request({"method": "tools/list", "params": {}})
        assert response == {"tools": ["tool1", "tool2"]}

        response = transport.send_request({"method": "invalid", "params": {}})
        assert "error" in response
