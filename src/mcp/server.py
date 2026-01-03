"""MCP server for receipt management system."""
import json
import logging
from typing import Dict, Any, Callable, Optional

from .tools import TOOL_SCHEMAS
from .handlers import ToolHandlers
from .error_mapper import ErrorMapper


class MCPServer:
    """
    MCP Server that routes tool calls to handlers.

    This server maintains tool registry and dispatches incoming tool calls
    to the appropriate handlers, with error mapping.
    """

    def __init__(
        self,
        tool_handlers: ToolHandlers,
        error_mapper: ErrorMapper,
        logger: logging.Logger,
    ) -> None:
        """
        Initialize MCP server.

        Args:
            tool_handlers: Handler instance for tool operations
            error_mapper: Mapper for converting exceptions to MCP errors
            logger: Logger instance
        """
        self._handlers = tool_handlers
        self._error_mapper = error_mapper
        self._logger = logger
        self._tools: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {}
        self._register_tools()

    def _register_tools(self) -> None:
        """Register all available tools with their handlers."""
        self._tools = {
            "receipt.create": self._handlers.handle_create,
            "receipt.get": self._handlers.handle_get,
            "receipt.search": self._handlers.handle_search,
            "receipt.get_by_serial": self._handlers.handle_get_by_serial,
        }
        self._logger.info(f"Registered {len(self._tools)} tools")

    def list_tools(self) -> Dict[str, Any]:
        """
        List all available tools with their schemas.

        Returns:
            Dictionary containing tools list
        """
        return {
            "tools": [
                {
                    "name": name,
                    "description": schema["description"],
                    "inputSchema": schema["inputSchema"],
                }
                for name, schema in TOOL_SCHEMAS.items()
            ]
        }

    def call_tool(self, tool_name: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call a tool with given parameters.

        Args:
            tool_name: Name of the tool to call
            params: Parameters for the tool

        Returns:
            Tool result or error response in MCP format
        """
        self._logger.info(f"Tool call: {tool_name}")
        self._logger.debug(f"Parameters: {params}")

        # Check if tool exists
        if tool_name not in self._tools:
            return {
                "error": {
                    "code": "tool_not_found",
                    "message": f"Tool '{tool_name}' not found",
                }
            }

        # Call handler with error handling
        try:
            result = self._tools[tool_name](params)
            self._logger.info(f"Tool {tool_name} succeeded")
            return {"result": result}

        except Exception as e:
            self._logger.error(f"Tool {tool_name} failed: {e}", exc_info=True)
            error_response = self._error_mapper.map_exception(e)
            return {"error": error_response}

    def handle_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle a complete MCP request.

        Args:
            request: MCP request with 'method' and 'params'

        Returns:
            MCP response
        """
        method = request.get("method")

        if method == "tools/list":
            return self.list_tools()

        elif method == "tools/call":
            tool_name = request.get("params", {}).get("name")
            tool_params = request.get("params", {}).get("arguments", {})
            if not tool_name:
                return {
                    "error": {
                        "code": "invalid_request",
                        "message": "Missing tool name",
                    }
                }
            return self.call_tool(tool_name, tool_params)

        else:
            return {
                "error": {
                    "code": "method_not_found",
                    "message": f"Method '{method}' not supported",
                }
            }

    def start(self) -> None:
        """
        Start the MCP server (stdio mode).

        Reads JSON-RPC requests from stdin and writes responses to stdout.
        """
        import sys

        self._logger.info("MCP Server starting in stdio mode")

        try:
            for line in sys.stdin:
                line = line.strip()
                if not line:
                    continue

                try:
                    request = json.loads(line)
                    response = self.handle_request(request)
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
            self._logger.info("MCP Server stopped by user")
        except Exception as e:
            self._logger.error(f"Server error: {e}", exc_info=True)
            raise
