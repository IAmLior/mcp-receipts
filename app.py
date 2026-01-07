"""Application entry point for HTTP transport."""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from src.config import Config
from src.db import init_database, SerialNumberGenerator
from src.repositories import SQLiteReceiptRepository
from src.services import ReceiptService, VATCalculator
from src.logging import setup_logger
from src.mcp.handlers import ToolHandlers
from src.mcp.error_mapper import ErrorMapper
from src.mcp.resources import ResourceManager
from src.mcp.prompts import PromptManager
from src.mcp_core import MCPDispatcher
from src.transport.http_fastapi import HTTPTransport


def main() -> None:
    """Initialize and start the HTTP server."""
    # Load configuration
    config = Config()

    # Setup logging
    logger = setup_logger(__name__, config.log_level)
    logger.info("Starting MCP Receipt Server (HTTP)")

    # Get SQLite database path
    db_path = config.get_sqlite_path()
    if not db_path:
        logger.error("Only SQLite databases are supported")
        sys.exit(1)

    # Initialize database
    init_database(db_path, logger)

    # Initialize business logic components
    serial_generator = SerialNumberGenerator(
        db_path=db_path,
        logger=logger,
    )
    vat_calculator = VATCalculator(
        vat_rate=config.vat_rate,
    )
    repository = SQLiteReceiptRepository(
        db_path=db_path,
        logger=logger,
    )
    receipt_service = ReceiptService(
        repository=repository,
        serial_generator=serial_generator,
        vat_calculator=vat_calculator,
        logger=logger,
    )

    # Initialize MCP core components (transport-agnostic)
    tool_handlers = ToolHandlers(receipt_service, logger)
    resource_manager = ResourceManager(receipt_service, logger)
    prompt_manager = PromptManager(logger)
    error_mapper = ErrorMapper()

    # Create transport-agnostic MCP dispatcher
    dispatcher = MCPDispatcher(
        tool_handlers, resource_manager, prompt_manager, error_mapper, logger
    )

    # Get HTTP configuration from environment (or use defaults)
    import os
    host = os.getenv("HTTP_HOST", "127.0.0.1")
    port = int(os.getenv("HTTP_PORT", "8000"))

    # Create HTTP transport
    transport = HTTPTransport(host=host, port=port, logger=logger)

    # Wire dispatcher to transport
    transport.set_request_handler(dispatcher.handle_request)

    # Start server (blocking)
    logger.info(f"HTTP server starting on http://{host}:{port}")
    logger.info("Press Ctrl+C to stop")
    transport.start()


if __name__ == "__main__":
    main()
