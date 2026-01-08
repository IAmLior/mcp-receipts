"""Web UI FastAPI application."""
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import web_config
from .routes import home, create, search, details


# Initialize FastAPI app
app = FastAPI(
    title="Receipt Management Web UI",
    description="Web interface for receipt management",
    version="1.0.0",
)

# Setup templates
templates = Jinja2Templates(directory=str(web_config.template_dir))

# Mount static files
app.mount("/static", StaticFiles(directory=str(web_config.static_dir)), name="static")

# Include routers
app.include_router(home.router)
app.include_router(create.router)
app.include_router(search.router)
app.include_router(details.router)


@app.exception_handler(404)
async def not_found_handler(request: Request, exc):
    """Handle 404 errors."""
    return templates.TemplateResponse(
        "error.html",
        {
            "request": request,
            "error_title": "Page Not Found",
            "error_message": "The page you're looking for doesn't exist.",
            "status_code": 404,
        },
        status_code=404,
    )


def main() -> None:
    """Run the web UI server."""
    import uvicorn
    
    print(f"Starting Web UI on http://{web_config.host}:{web_config.port}")
    print(f"MCP Server: {web_config.mcp_server_url}")
    
    uvicorn.run(
        "src.web.app:app",
        host=web_config.host,
        port=web_config.port,
        reload=True,
    )


if __name__ == "__main__":
    main()
