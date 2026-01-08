"""Receipt details route."""
from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from src.sdk import ReceiptClient
from src.sdk.exceptions import NotFoundError, SDKError
from ..config import web_config


router = APIRouter()
templates = Jinja2Templates(directory=str(web_config.template_dir))


@router.get("/receipt/{receipt_id}", response_class=HTMLResponse)
async def receipt_details(
    request: Request,
    receipt_id: str,
    created: bool = False,
):
    """
    Display receipt details.
    
    Args:
        request: FastAPI request object
        receipt_id: Receipt UUID
        created: Flag indicating if just created
    """
    try:
        with ReceiptClient(base_url=web_config.mcp_server_url) as client:
            receipt = client.get_receipt(receipt_id)
        
        return templates.TemplateResponse(
            "details.html",
            {
                "request": request,
                "receipt": receipt,
                "created": created,
            },
        )
        
    except NotFoundError:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error_title": "Receipt Not Found",
                "error_message": f"Receipt with ID {receipt_id} was not found.",
                "status_code": 404,
            },
            status_code=404,
        )
    except SDKError as e:
        return templates.TemplateResponse(
            "error.html",
            {
                "request": request,
                "error_title": "Error Loading Receipt",
                "error_message": str(e),
                "status_code": 500,
            },
            status_code=500,
        )
