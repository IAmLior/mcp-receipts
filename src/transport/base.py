"""Transport abstraction layer for MCP communication."""
from typing import Protocol, Dict, Any, Callable
import logging


# Type alias for request handler function
RequestHandler = Callable[[Dict[str, Any]], Dict[str, Any]]


class Transport(Protocol):
    """
    Abstract transport interface for MCP server communication.

    This protocol defines the contract for any transport implementation
    (HTTP, STDIO, SSE, etc.). The MCP core is transport-agnostic and
    only interacts through this interface.
    """

    def start(self) -> None:
        """
        Start the transport and begin accepting requests.

        This method should block until the transport is stopped.
        """
        ...

    def stop(self) -> None:
        """
        Stop the transport gracefully.

        Should cleanup resources and ensure all pending requests are handled.
        """
        ...

    def set_request_handler(self, handler: RequestHandler) -> None:
        """
        Set the callback function to handle incoming requests.

        Args:
            handler: Function that takes a request dict and returns a response dict
        """
        ...
