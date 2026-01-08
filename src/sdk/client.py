"""Receipt Management SDK Client.

Provides a Pythonic interface to the MCP Receipt Server.
"""
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal

import requests

from .exceptions import (
    SDKError,
    ConnectionError as SDKConnectionError,
    NotFoundError,
    ValidationError as SDKValidationError,
    ServerError,
)


class ReceiptClient:
    """
    Python SDK client for Receipt Management System.

    Wraps HTTP/MCP calls with a friendly Pythonic API.
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        timeout: int = 30,
    ) -> None:
        """
        Initialize Receipt SDK client.

        Args:
            base_url: Base URL of the MCP server (default from MCP_SERVER_URL env)
            timeout: Request timeout in seconds
        """
        self._base_url = base_url or os.getenv(
            "MCP_SERVER_URL", "http://localhost:8000"
        )
        self._timeout = timeout
        self._session = requests.Session()

    def _call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Call an MCP tool via HTTP.

        Args:
            tool_name: Name of the tool to call
            arguments: Tool arguments

        Returns:
            Tool result dictionary

        Raises:
            SDKError: On any error
        """
        url = f"{self._base_url}/tools/call"
        payload = {
            "name": tool_name,
            "arguments": arguments,
        }

        try:
            response = self._session.post(
                url,
                json=payload,
                timeout=self._timeout,
            )
            response.raise_for_status()
            data = response.json()

            # Check for MCP error in response
            if "error" in data and data["error"]:
                error = data["error"]
                error_msg = error.get("message", "Unknown error")
                error_code = error.get("code", "UNKNOWN")

                # Map MCP errors to SDK exceptions
                if error_code == "NOT_FOUND" or "not found" in error_msg.lower():
                    raise NotFoundError(error_msg)
                elif error_code == "VALIDATION_ERROR" or "validation" in error_msg.lower():
                    raise SDKValidationError(error_msg)
                else:
                    raise ServerError(error_msg)

            # Return the result
            return data.get("result", {})

        except requests.exceptions.Timeout as e:
            raise SDKConnectionError(
                f"Request timeout after {self._timeout}s", original_error=e
            ) from e
        except requests.exceptions.ConnectionError as e:
            raise SDKConnectionError(
                f"Cannot connect to server at {self._base_url}", original_error=e
            ) from e
        except requests.exceptions.HTTPError as e:
            status_code = e.response.status_code if e.response else None
            raise ServerError(
                f"HTTP error: {e}", status_code=status_code
            ) from e
        except SDKError:
            # Re-raise SDK errors
            raise
        except Exception as e:
            raise SDKError(f"Unexpected error: {e}") from e

    def create_receipt(
        self,
        payer_name: str,
        payee_name: str,
        amount: Decimal,
        currency: str,
        description: Optional[str] = None,
        date: Optional[datetime] = None,
    ) -> Dict[str, Any]:
        """
        Create a new receipt.

        Args:
            payer_name: Name of the payer
            payee_name: Name of the payee
            amount: Base amount before VAT
            currency: Currency code (e.g., "USD", "ILS")
            description: Optional description
            date: Optional receipt date (defaults to now)

        Returns:
            Dictionary with receipt data including:
            - id: Receipt UUID
            - serial_number: Unique serial number
            - vat_amount: Calculated VAT
            - total_amount: Total including VAT
            - created_at: Creation timestamp

        Raises:
            ValidationError: If input validation fails
            ServerError: If server-side error occurs
        """
        arguments = {
            "payer_name": payer_name,
            "payee_name": payee_name,
            "amount": str(amount),
            "currency": currency,
        }

        if description is not None:
            arguments["description"] = description

        if date is not None:
            arguments["date"] = date.isoformat()

        return self._call_tool("receipt.create", arguments)

    def get_receipt(self, receipt_id: str) -> Dict[str, Any]:
        """
        Get a receipt by UUID.

        Args:
            receipt_id: Receipt UUID

        Returns:
            Dictionary with receipt data

        Raises:
            NotFoundError: If receipt not found
            ValidationError: If receipt_id is invalid
        """
        return self._call_tool("receipt.get", {"receipt_id": receipt_id})

    def get_by_serial(self, serial_number: str) -> Dict[str, Any]:
        """
        Get a receipt by serial number.

        Args:
            serial_number: Receipt serial number

        Returns:
            Dictionary with receipt data

        Raises:
            NotFoundError: If receipt not found
        """
        return self._call_tool(
            "receipt.get_by_serial", {"serial_number": serial_number}
        )

    def search_receipts(
        self,
        payer_name: Optional[str] = None,
        payee_name: Optional[str] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> List[Dict[str, Any]]:
        """
        Search receipts with optional filters.

        Args:
            payer_name: Filter by payer name (exact match)
            payee_name: Filter by payee name (exact match)
            start_date: Filter by created_at >= start_date
            end_date: Filter by created_at <= end_date

        Returns:
            List of receipt dictionaries

        Raises:
            ValidationError: If filter parameters are invalid
        """
        arguments = {}

        if payer_name is not None:
            arguments["payer_name"] = payer_name

        if payee_name is not None:
            arguments["payee_name"] = payee_name

        if start_date is not None:
            arguments["start_date"] = start_date.isoformat()

        if end_date is not None:
            arguments["end_date"] = end_date.isoformat()

        result = self._call_tool("receipt.search", arguments)
        return result.get("receipts", [])

    def get_recent(self, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Get recent receipts.

        Args:
            limit: Maximum number of receipts to return

        Returns:
            List of receipt dictionaries (most recent first)

        Raises:
            ValidationError: If limit is invalid
        """
        # Use search without filters and take the last N results
        # (MCP search returns in creation order)
        all_receipts = self.search_receipts()
        return all_receipts[-limit:] if len(all_receipts) > limit else all_receipts

    def update_description(
        self, receipt_id: str, description: Optional[str]
    ) -> Dict[str, Any]:
        """
        Update receipt description.

        Args:
            receipt_id: Receipt UUID
            description: New description (None to clear)

        Returns:
            Updated receipt dictionary

        Raises:
            NotFoundError: If receipt not found
            ValidationError: If parameters are invalid
        """
        return self._call_tool(
            "receipt.update_description",
            {"receipt_id": receipt_id, "description": description},
        )

    def delete_receipt(self, receipt_id: str) -> bool:
        """
        Delete a receipt.

        Args:
            receipt_id: Receipt UUID

        Returns:
            True if deleted successfully

        Raises:
            NotFoundError: If receipt not found
            ValidationError: If receipt_id is invalid
        """
        result = self._call_tool("receipt.delete", {"receipt_id": receipt_id})
        return result.get("success", False)

    def close(self) -> None:
        """Close the underlying HTTP session."""
        self._session.close()

    def __enter__(self) -> "ReceiptClient":
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """Context manager exit."""
        self.close()
