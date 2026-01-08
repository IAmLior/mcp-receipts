"""Home page route showing recent receipts."""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.sdk import ReceiptClient
from src.sdk.exceptions import SDKError
from ..config import web_config


router = APIRouter()
templates = Jinja2Templates(directory=str(web_config.template_dir))


@router.get("/", response_class=HTMLResponse)
async def home(request: Request, limit: int = 10):
    """
    Display home page with recent receipts.
    
    Args:
        request: FastAPI request object
        limit: Number of recent receipts to show
    """
    try:
        with ReceiptClient(base_url=web_config.mcp_server_url) as client:
            receipts = client.get_recent(limit=limit)
        
        return templates.TemplateResponse(
            "home.html",
            {
                "request": request,
                "receipts": receipts,
                "limit": limit,
            },
        )
    except SDKError as e:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error_title": "Error Loading Receipts",
                "error_message": str(e),
                "status_code": 500,
            },
            status_code=500,
        )
