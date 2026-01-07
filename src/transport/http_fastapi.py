"""HTTP transport implementation using FastAPI."""
import logging
from typing import Dict, Any, Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import uvicorn

from src.transport.base import RequestHandler


class MCPRequest(BaseModel):
    """MCP request model for FastAPI validation."""

    method: str = Field(..., description="MCP method name")
    params: Dict[str, Any] = Field(default_factory=dict, description="Method parameters")


class MCPResponse(BaseModel):
    """MCP response model."""

    result: Optional[Dict[str, Any]] = Field(None, description="Success result")
    error: Optional[Dict[str, Any]] = Field(None, description="Error details")


class HTTPTransport:
    """
    HTTP transport implementation using FastAPI.

    Provides REST-like endpoints for MCP operations:
    - POST /tools/list
    - POST /tools/call
    - POST /resources/list
    - POST /resources/read
    - POST /prompts/list
    - POST /prompts/get
    """

    def __init__(
        self,
        host: str,
        port: int,
        logger: logging.Logger,
    ) -> None:
        """
        Initialize HTTP transport.

        Args:
            host: Host to bind to
            port: Port to bind to
            logger: Logger instance
        """
        self._host = host
        self._port = port
        self._logger = logger
        self._handler: Optional[RequestHandler] = None
        self._app: Optional[FastAPI] = None
        self._setup_app()

    def _setup_app(self) -> None:
        """Setup FastAPI application with routes."""

        @asynccontextmanager
        async def lifespan(app: FastAPI):
            """Lifecycle manager for FastAPI."""
            self._logger.info(
                f"HTTP Transport starting on {self._host}:{self._port}"
            )
            yield
            self._logger.info("HTTP Transport shutting down")

        self._app = FastAPI(
            title="MCP Receipt Server",
            description="Model Context Protocol server for receipt management",
            version="1.0.0",
            lifespan=lifespan,
        )

        # Health check endpoint
        @self._app.get("/health")
        async def health_check():
            """Health check endpoint."""
            return {"status": "healthy", "service": "mcp-receipt-server"}

        # Tools endpoints
        @self._app.post("/tools/list")
        async def list_tools():
            """List all available tools."""
            return self._handle_mcp_request({"method": "tools/list", "params": {}})

        @self._app.post("/tools/call")
        async def call_tool(request: Request):
            """
            Call a tool.

            Expected body:
            {
                "name": "receipt.create",
                "arguments": {...}
            }
            """
            body = await request.json()
            mcp_request = {
                "method": "tools/call",
                "params": {
                    "name": body.get("name"),
                    "arguments": body.get("arguments", {}),
                },
            }
            return self._handle_mcp_request(mcp_request)

        # Resources endpoints
        @self._app.post("/resources/list")
        async def list_resources():
            """List all available resources."""
            return self._handle_mcp_request({"method": "resources/list", "params": {}})

        @self._app.post("/resources/read")
        async def read_resource(request: Request):
            """
            Read a resource.

            Expected body:
            {
                "uri": "receipts://recent?limit=10"
            }
            """
            body = await request.json()
            mcp_request = {
                "method": "resources/read",
                "params": {"uri": body.get("uri")},
            }
            return self._handle_mcp_request(mcp_request)

        # Prompts endpoints
        @self._app.post("/prompts/list")
        async def list_prompts():
            """List all available prompts."""
            return self._handle_mcp_request({"method": "prompts/list", "params": {}})

        @self._app.post("/prompts/get")
        async def get_prompt(request: Request):
            """
            Get a prompt.

            Expected body:
            {
                "name": "create_receipt",
                "arguments": {...}
            }
            """
            body = await request.json()
            mcp_request = {
                "method": "prompts/get",
                "params": {
                    "name": body.get("name"),
                    "arguments": body.get("arguments", {}),
                },
            }
            return self._handle_mcp_request(mcp_request)

        # Global exception handler
        @self._app.exception_handler(Exception)
        async def global_exception_handler(request: Request, exc: Exception):
            """Handle unexpected exceptions."""
            self._logger.error(f"Unhandled exception: {exc}", exc_info=True)
            return JSONResponse(
                status_code=500,
                content={
                    "error": {
                        "code": "internal_error",
                        "message": "Internal server error",
                    }
                },
            )

    def _handle_mcp_request(self, mcp_request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle an MCP request using the configured handler.

        Args:
            mcp_request: MCP request dictionary

        Returns:
            MCP response (returns raw dict, not MCPResponse model)
        """
        if self._handler is None:
            raise HTTPException(
                status_code=500, detail="Request handler not configured"
            )

        self._logger.debug(f"Handling MCP request: {mcp_request}")
        response = self._handler(mcp_request)
        self._logger.debug(f"MCP response: {response}")

        # Return the response directly without wrapping in MCPResponse
        # The dispatcher already returns the correct format
        return response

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
        Start the HTTP server.

        This method blocks until the server is stopped.
        """
        if self._app is None:
            raise RuntimeError("FastAPI app not initialized")

        if self._handler is None:
            raise RuntimeError("Request handler not set")

        self._logger.info(f"Starting HTTP server on {self._host}:{self._port}")

        # Run with uvicorn
        uvicorn.run(
            self._app,
            host=self._host,
            port=self._port,
            log_level="info",
        )

    def stop(self) -> None:
        """
        Stop the HTTP server gracefully.

        Note: With uvicorn.run(), this is typically handled by signal handlers.
        """
        self._logger.info("HTTP server stop requested")
        # Uvicorn handles shutdown via signal handlers
