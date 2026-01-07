"""Tool handlers for MCP receipt operations."""
import logging
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Dict, Any
from uuid import UUID

from src.services.receipt_service import ReceiptService
from src.domain import Receipt


class ToolHandlers:
    """Thin handlers that bridge MCP tool calls to ReceiptService."""

    def __init__(self, receipt_service: ReceiptService, logger: logging.Logger) -> None:
        """
        Initialize tool handlers.

        Args:
            receipt_service: Service for receipt business logic
            logger: Logger instance
        """
        self._service = receipt_service
        self._logger = logger

    def handle_create(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle receipt.create tool call.

        Args:
            params: Tool parameters (payer_name, payee_name, amount, currency, description?, date?)

        Returns:
            Receipt data as dictionary

        Raises:
            ValidationError: If parameters are invalid
            StorageError: If save fails
            ConflictError: If duplicate exists
        """
        self._logger.debug(f"Handling receipt.create: {params}")

        # Parse amount
        try:
            amount = Decimal(params["amount"])
        except (InvalidOperation, ValueError) as e:
            from src.domain.exceptions import ValidationError

            raise ValidationError(f"Invalid amount format: {params['amount']}") from e

        # Parse optional date
        created_at = None
        if "date" in params and params["date"]:
            try:
                created_at = datetime.fromisoformat(
                    params["date"].replace("Z", "+00:00")
                )
            except (ValueError, AttributeError) as e:
                from src.domain.exceptions import ValidationError

                raise ValidationError(f"Invalid date format: {params['date']}") from e

        # Call service
        receipt = self._service.create_receipt(
            payer_name=params["payer_name"],
            payee_name=params["payee_name"],
            amount=amount,
            currency=params["currency"],
            description=params.get("description"),
            created_at=created_at,
        )

        return self._receipt_to_dict(receipt)

    def handle_get(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle receipt.get tool call.

        Args:
            params: Tool parameters (receipt_id)

        Returns:
            Receipt data as dictionary

        Raises:
            ValidationError: If receipt_id is invalid UUID
            NotFoundError: If receipt not found
            StorageError: If retrieval fails
        """
        self._logger.debug(f"Handling receipt.get: {params}")

        # Parse UUID
        try:
            receipt_id = UUID(params["receipt_id"])
        except (ValueError, AttributeError) as e:
            from src.domain.exceptions import ValidationError

            raise ValidationError(f"Invalid UUID format: {params['receipt_id']}") from e

        # Call service
        receipt = self._service.get_by_id(receipt_id)

        return self._receipt_to_dict(receipt)

    def handle_search(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle receipt.search tool call.

        Args:
            params: Tool parameters (payer_name?, payee_name?, start_date?, end_date?)

        Returns:
            Dictionary with 'receipts' list and 'count'

        Raises:
            ValidationError: If date formats are invalid
            StorageError: If search fails
        """
        self._logger.debug(f"Handling receipt.search: {params}")

        # Parse optional dates
        start_date = None
        end_date = None

        if "start_date" in params and params["start_date"]:
            try:
                start_date = datetime.fromisoformat(
                    params["start_date"].replace("Z", "+00:00")
                )
            except (ValueError, AttributeError) as e:
                from src.domain.exceptions import ValidationError

                raise ValidationError(
                    f"Invalid start_date format: {params['start_date']}"
                ) from e

        if "end_date" in params and params["end_date"]:
            try:
                end_date = datetime.fromisoformat(
                    params["end_date"].replace("Z", "+00:00")
                )
            except (ValueError, AttributeError) as e:
                from src.domain.exceptions import ValidationError

                raise ValidationError(
                    f"Invalid end_date format: {params['end_date']}"
                ) from e

        # Call service
        receipts = self._service.search(
            payer_name=params.get("payer_name"),
            payee_name=params.get("payee_name"),
            start_date=start_date,
            end_date=end_date,
        )

        return {
            "receipts": [self._receipt_to_dict(r) for r in receipts],
            "count": len(receipts),
        }

    def handle_get_by_serial(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle receipt.get_by_serial tool call.

        Args:
            params: Tool parameters (serial_number)

        Returns:
            Receipt data as dictionary

        Raises:
            NotFoundError: If receipt not found
            StorageError: If retrieval fails
        """
        self._logger.debug(f"Handling receipt.get_by_serial: {params}")

        # Call service
        receipt = self._service.get_by_serial(params["serial_number"])

        return self._receipt_to_dict(receipt)

    @staticmethod
    def _receipt_to_dict(receipt: Receipt) -> Dict[str, Any]:
        """
        Convert Receipt entity to dictionary for JSON serialization.

        Args:
            receipt: Receipt entity

        Returns:
            Dictionary representation
        """
        return {
            "id": str(receipt.id),
            "serial_number": receipt.serial_number,
            "payer_name": receipt.payer_name,
            "payee_name": receipt.payee_name,
            "amount": str(receipt.amount),
            "currency": receipt.currency,
            "description": receipt.description,
            "created_at": receipt.created_at.isoformat(),
            "vat_amount": str(receipt.vat_amount),
            "total_amount": str(receipt.total_amount),
        }

    def handle_update_description(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle receipt.update_description tool call.

        Args:
            params: Tool parameters (receipt_id, description?)

        Returns:
            Updated receipt data as dictionary

        Raises:
            ValidationError: If receipt_id is invalid UUID
            NotFoundError: If receipt not found
            StorageError: If update fails
        """
        self._logger.debug(f"Handling receipt.update_description: {params}")

        # Parse UUID
        try:
            receipt_id = UUID(params["receipt_id"])
        except (ValueError, AttributeError) as e:
            from src.domain.exceptions import ValidationError

            raise ValidationError(f"Invalid UUID format: {params['receipt_id']}") from e

        # Get new description (may be None or null)
        new_description = params.get("description")

        # Call service
        receipt = self._service.update_description(receipt_id, new_description)

        return self._receipt_to_dict(receipt)

    def handle_delete(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle receipt.delete tool call.

        Args:
            params: Tool parameters (receipt_id)

        Returns:
            Success confirmation

        Raises:
            ValidationError: If receipt_id is invalid UUID
            NotFoundError: If receipt not found
            StorageError: If delete fails
        """
        self._logger.debug(f"Handling receipt.delete: {params}")

        # Parse UUID
        try:
            receipt_id = UUID(params["receipt_id"])
        except (ValueError, AttributeError) as e:
            from src.domain.exceptions import ValidationError

            raise ValidationError(f"Invalid UUID format: {params['receipt_id']}") from e

        # Call service
        self._service.delete(receipt_id)

        return {
            "success": True,
            "message": f"Receipt {receipt_id} deleted successfully",
        }

