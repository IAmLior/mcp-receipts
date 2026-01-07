"""STDIO transport implementation for MCP server."""
import json
import logging
import sys
from typing import Optional

from src.transport.base import RequestHandler


class StdioTransport:
    """
    STDIO transport implementation.

    Reads JSON-RPC requests from stdin and writes responses to stdout.
    This is the original MCP transport mode.
    """

    def __init__(self, logger: logging.Logger) -> None:
        """
        Initialize STDIO transport.

        Args:
            logger: Logger instance
        """
        self._logger = logger
        self._handler: Optional[RequestHandler] = None
        self._running = False

    def set_request_handler(self, handler: RequestHandler) -> None:
        """
        Set the callback function to handle incoming requests.

        Args:
            handler: Function that takes a request dict and returns a response dict
        """
        self._handler = handler
        self._logger.info("Request handler configured")

    def start(self) -> None:
        """
        Start the STDIO transport.

        Reads JSON requests from stdin and writes JSON responses to stdout.
        This method blocks until stopped.
        """
        if self._handler is None:
            raise RuntimeError("Request handler not set")

        self._logger.info("STDIO transport starting")
        self._running = True

        try:
            for line in sys.stdin:
                if not self._running:
                    break

                line = line.strip()
                if not line:
                    continue

                try:
                    request = json.loads(line)
                    self._logger.debug(f"Received request: {request}")

                    response = self._handler(request)
                    self._logger.debug(f"Sending response: {response}")

                    print(json.dumps(response), flush=True)

                except json.JSONDecodeError as e:
                    self._logger.error(f"Invalid JSON: {e}")
                    error_response = {
                        "error": {
                            "code": "parse_error",
                            "message": f"Invalid JSON: {str(e)}",
                        }
                    }
                    print(json.dumps(error_response), flush=True)

        except KeyboardInterrupt:
            self._logger.info("STDIO transport stopped by user")
        except Exception as e:
            self._logger.error(f"STDIO transport error: {e}", exc_info=True)
            raise
        finally:
            self._running = False

    def stop(self) -> None:
        """
        Stop the STDIO transport gracefully.
        """
        self._logger.info("STDIO transport stop requested")
        self._running = False
