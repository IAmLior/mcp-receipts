"""Web UI configuration."""
import os
from pathlib import Path


class WebConfig:
    """Web UI configuration."""

    def __init__(self) -> None:
        """Initialize web configuration."""
        # Web UI server port
        self.port = int(os.getenv("WEB_UI_PORT", "8001"))
        self.host = os.getenv("WEB_UI_HOST", "127.0.0.1")
        
        # MCP server URL (where SDK connects)
        self.mcp_server_url = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
        
        # Template and static directories
        self.base_dir = Path(__file__).parent
        self.template_dir = self.base_dir / "templates"
        self.static_dir = self.base_dir / "static"


# Global config instance
web_config = WebConfig()
