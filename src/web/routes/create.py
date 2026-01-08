"""Create receipt routes."""
from decimal import Decimal, InvalidOperation
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates

from src.sdk import ReceiptClient
from src.sdk.exceptions import SDKError, ValidationError as SDKValidationError
from ..config import web_config


router = APIRouter()
templates = Jinja2Templates(directory=str(web_config.template_dir))


@router.get("/create", response_class=HTMLResponse)
async def create_form(request: Request):
    """Display create receipt form."""
    return templates.TemplateResponse(
        "create.html",
        {"request": request},
    )


@router.post("/create", response_class=HTMLResponse)
async def create_receipt(
    request: Request,
    payer_name: str = Form(...),
    payee_name: str = Form(...),
    amount: str = Form(...),
    currency: str = Form(...),
    description: Optional[str] = Form(None),
    date: Optional[str] = Form(None),
):
    """
    Handle receipt creation form submission.
    
    Args:
        request: FastAPI request object
        payer_name: Name of payer
        payee_name: Name of payee
        amount: Amount as string
        currency: Currency code
        description: Optional description
        date: Optional date string (ISO format)
    """
    try:
        # Parse amount
        try:
            amount_decimal = Decimal(amount)
        except InvalidOperation:
            raise SDKValidationError(f"Invalid amount: {amount}")
        
        # Parse date if provided
        date_obj = None
        if date:
            try:
                date_obj = datetime.fromisoformat(date)
            except ValueError:
                raise SDKValidationError(f"Invalid date format: {date}")
        
        # Create receipt via SDK
        with ReceiptClient(base_url=web_config.mcp_server_url) as client:
            receipt = client.create_receipt(
                payer_name=payer_name,
                payee_name=payee_name,
                amount=amount_decimal,
                currency=currency,
                description=description if description else None,
                date=date_obj,
            )
        
        # Redirect to details page
        return RedirectResponse(
            url=f"/receipt/{receipt['id']}?created=true",
            status_code=303,
        )
        
    except SDKValidationError as e:
        return templates.TemplateResponse(
            "create.html",
            {
                "request": request,
                "error": str(e),
                "payer_name": payer_name,
                "payee_name": payee_name,
                "amount": amount,
                "currency": currency,
                "description": description,
                "date": date,
            },
            status_code=400,
        )
    except SDKError as e:
        return templates.TemplateResponse(
            "create.html",
            {
                "request": request,
                "error": f"Failed to create receipt: {e}",
                "payer_name": payer_name,
                "payee_name": payee_name,
                "amount": amount,
                "currency": currency,
                "description": description,
                "date": date,
            },
            status_code=500,
        )
