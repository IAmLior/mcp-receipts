"""Test transport implementation for testing transport swappability."""
import logging
from typing import Dict, Any, Optional, List

from src.transport.base import RequestHandler


class InMemoryTestTransport:
    """
    In-memory test transport for unit testing.

    This transport captures requests and allows manual response injection,
    proving that the MCP core is transport-agnostic.
    """

    def __init__(self, logger: logging.Logger) -> None:
        """
        Initialize test transport.

        Args:
            logger: Logger instance
        """
        self._logger = logger
        self._handler: Optional[RequestHandler] = None
        self._requests: List[Dict[str, Any]] = []
        self._responses: List[Dict[str, Any]] = []
        self._running = False

    def set_request_handler(self, handler: RequestHandler) -> None:
        """
        Set the callback function to handle incoming requests.

        Args:
            handler: Function that takes a request dict and returns a response dict
        """
        self._handler = handler
        self._logger.info("Test transport: Request handler configured")

    def start(self) -> None:
        """
        Start the test transport.

        For testing, this just sets the running flag.
        """
        if self._handler is None:
            raise RuntimeError("Request handler not set")

        self._logger.info("Test transport started")
        self._running = True

    def stop(self) -> None:
        """
        Stop the test transport.
        """
        self._logger.info("Test transport stopped")
        self._running = False

    def send_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send a request through the transport (for testing).

        Args:
            request: MCP request

        Returns:
            MCP response
        """
        if not self._running:
            raise RuntimeError("Transport not running")

        if self._handler is None:
            raise RuntimeError("Request handler not set")

        self._logger.debug(f"Test transport processing request: {request}")
        self._requests.append(request)

        response = self._handler(request)
        self._responses.append(response)

        self._logger.debug(f"Test transport returning response: {response}")
        return response

    def get_requests(self) -> List[Dict[str, Any]]:
        """
        Get all captured requests.

        Returns:
            List of request dictionaries
        """
        return self._requests.copy()

    def get_responses(self) -> List[Dict[str, Any]]:
        """
        Get all captured responses.

        Returns:
            List of response dictionaries
        """
        return self._responses.copy()

    def clear_history(self) -> None:
        """Clear request/response history."""
        self._requests.clear()
        self._responses.clear()
        self._logger.debug("Test transport history cleared")
