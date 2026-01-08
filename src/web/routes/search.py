"""Search receipts routes."""
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.sdk import ReceiptClient
from src.sdk.exceptions import SDKError
from ..config import web_config


router = APIRouter()
templates = Jinja2Templates(directory=str(web_config.template_dir))


@router.get("/search", response_class=HTMLResponse)
async def search_receipts(
    request: Request,
    payer_name: Optional[str] = None,
    payee_name: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
):
    """
    Search receipts with filters.
    
    Args:
        request: FastAPI request object
        payer_name: Filter by payer name
        payee_name: Filter by payee name
        start_date: Filter by start date (ISO format)
        end_date: Filter by end date (ISO format)
    """
    receipts = []
    error = None
    searched = any([payer_name, payee_name, start_date, end_date])
    
    if searched:
        try:
            # Parse dates if provided
            start_dt = None
            end_dt = None
            
            if start_date:
                try:
                    start_dt = datetime.fromisoformat(start_date)
                except ValueError:
                    error = f"Invalid start date format: {start_date}"
            
            if end_date and not error:
                try:
                    end_dt = datetime.fromisoformat(end_date)
                except ValueError:
                    error = f"Invalid end date format: {end_date}"
            
            # Search via SDK if no date parsing errors
            if not error:
                with ReceiptClient(base_url=web_config.mcp_server_url) as client:
                    receipts = client.search_receipts(
                        payer_name=payer_name if payer_name else None,
                        payee_name=payee_name if payee_name else None,
                        start_date=start_dt,
                        end_date=end_dt,
                    )
                    
        except SDKError as e:
            error = f"Search failed: {e}"
    
    return templates.TemplateResponse(
        "search.html",
        {
            "request": request,
            "receipts": receipts,
            "searched": searched,
            "error": error,
            "payer_name": payer_name or "",
            "payee_name": payee_name or "",
            "start_date": start_date or "",
            "end_date": end_date or "",
        },
    )
