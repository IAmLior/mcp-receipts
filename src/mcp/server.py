"""MCP server for receipt management system."""
import json
import logging
from typing import Dict, Any, Callable, Optional

from .tools import TOOL_SCHEMAS
from .handlers import ToolHandlers
from .error_mapper import ErrorMapper
from .resources import ResourceManager
from .prompts import PromptManager


class MCPServer:
    """
    MCP Server that routes tool calls, resource requests, and prompt requests to handlers.

    This server supports all three MCP primitives:
    - Tools: Write operations (create, update, delete)
    - Resources: Read-only data access (static + dynamic)
    - Prompts: LLM guidance templates
    """

    def __init__(
        self,
        tool_handlers: ToolHandlers,
        resource_manager: ResourceManager,
        prompt_manager: PromptManager,
        error_mapper: ErrorMapper,
        logger: logging.Logger,
    ) -> None:
        """
        Initialize MCP server.

        Args:
            tool_handlers: Handler instance for tool operations
            resource_manager: Manager for resource operations
            prompt_manager: Manager for prompt operations
            error_mapper: Mapper for converting exceptions to MCP errors
            logger: Logger instance
        """
        self._handlers = tool_handlers
        self._resources = resource_manager
        self._prompts = prompt_manager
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
            "receipt.update_description": self._handlers.handle_update_description,
            "receipt.delete": self._handlers.handle_delete,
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

        # Tool operations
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

        # Resource operations
        elif method == "resources/list":
            return self.list_resources()

        elif method == "resources/read":
            uri = request.get("params", {}).get("uri")
            if not uri:
                return {
                    "error": {
                        "code": "invalid_request",
                        "message": "Missing resource URI",
                    }
                }
            return self.get_resource(uri)

        # Prompt operations
        elif method == "prompts/list":
            return self.list_prompts()

        elif method == "prompts/get":
            prompt_name = request.get("params", {}).get("name")
            prompt_args = request.get("params", {}).get("arguments", {})
            if not prompt_name:
                return {
                    "error": {
                        "code": "invalid_request",
                        "message": "Missing prompt name",
                    }
                }
            return self.get_prompt(prompt_name, prompt_args)

        else:
            return {
                "error": {
                    "code": "method_not_found",
                    "message": f"Method '{method}' not supported",
                }
            }

    def list_resources(self) -> Dict[str, Any]:
        """
        List all available resources.

        Returns:
            Dictionary containing resources list
        """
        try:
            return self._resources.list_resources()
        except Exception as e:
            self._logger.error(f"Failed to list resources: {e}", exc_info=True)
            error_response = self._error_mapper.map_exception(e)
            return {"error": error_response}

    def get_resource(self, uri: str) -> Dict[str, Any]:
        """
        Get a resource by URI.

        Args:
            uri: Resource URI

        Returns:
            Resource content or error response
        """
        self._logger.info(f"Resource read: {uri}")
        try:
            result = self._resources.get_resource(uri)
            self._logger.info(f"Resource {uri} retrieved successfully")
            return {"result": result}
        except Exception as e:
            self._logger.error(f"Resource {uri} failed: {e}", exc_info=True)
            error_response = self._error_mapper.map_exception(e)
            return {"error": error_response}

    def list_prompts(self) -> Dict[str, Any]:
        """
        List all available prompts.

        Returns:
            Dictionary containing prompts list
        """
        try:
            return self._prompts.list_prompts()
        except Exception as e:
            self._logger.error(f"Failed to list prompts: {e}", exc_info=True)
            error_response = self._error_mapper.map_exception(e)
            return {"error": error_response}

    def get_prompt(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get a prompt with filled arguments.

        Args:
            name: Prompt name
            arguments: Arguments to fill into prompt

        Returns:
            Prompt with messages or error response
        """
        self._logger.info(f"Prompt get: {name}")
        try:
            result = self._prompts.get_prompt(name, arguments)
            self._logger.info(f"Prompt {name} retrieved successfully")
            return {"result": result}
        except Exception as e:
            self._logger.error(f"Prompt {name} failed: {e}", exc_info=True)
            error_response = self._error_mapper.map_exception(e)
            return {"error": error_response}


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
