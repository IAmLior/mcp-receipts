"""MCP Resources for read-only data access."""
import json
import logging
import re
from typing import Dict, Any, List, Optional
from urllib.parse import parse_qs, urlparse

from src.services.receipt_service import ReceiptService
from src.domain.exceptions import ValidationError, NotFoundError


class ResourceManager:
    """
    Manages MCP resources - both static and dynamic read-only data.
    
    Resources provide read-only access to data and metadata.
    They must never modify state.
    """

    def __init__(self, receipt_service: ReceiptService, logger: logging.Logger) -> None:
        """
        Initialize resource manager.

        Args:
            receipt_service: Service for receipt operations
            logger: Logger instance
        """
        self._service = receipt_service
        self._logger = logger
        self._static_resources = self._define_static_resources()

    def _define_static_resources(self) -> Dict[str, Dict[str, Any]]:
        """Define static resource definitions."""
        return {
            "receipts://schema": {
                "uri": "receipts://schema",
                "name": "Receipt Schema",
                "description": "JSON schema describing receipt fields and constraints",
                "mimeType": "application/json",
            }
        }

    def list_resources(self) -> Dict[str, Any]:
        """
        List all available resources (templates for dynamic ones).

        Returns:
            Dictionary containing resources list
        """
        resources = [
            # Static resource
            {
                "uri": "receipts://schema",
                "name": "Receipt Schema",
                "description": "JSON schema describing receipt fields and constraints",
                "mimeType": "application/json",
            },
            # Dynamic resource templates
            {
                "uri": "receipts://recent{?limit}",
                "name": "Recent Receipts",
                "description": "Most recently created receipts (default limit: 10)",
                "mimeType": "application/json",
            },
            {
                "uri": "receipts://by-id/{id}",
                "name": "Receipt By ID",
                "description": "Retrieve a specific receipt by UUID",
                "mimeType": "application/json",
            },
        ]
        
        self._logger.info(f"Listed {len(resources)} resource templates")
        return {"resources": resources}

    def get_resource(self, uri: str) -> Dict[str, Any]:
        """
        Retrieve a resource by URI.

        Args:
            uri: Resource URI (e.g., "receipts://schema", "receipts://recent?limit=5")

        Returns:
            Resource content

        Raises:
            ValidationError: If URI is invalid or malformed
            NotFoundError: If resource doesn't exist
        """
        self._logger.debug(f"Getting resource: {uri}")

        # Parse URI
        if not uri.startswith("receipts://"):
            raise ValidationError(f"Invalid resource URI scheme: {uri}")

        # Static resource: schema
        if uri == "receipts://schema":
            return self._get_schema_resource()

        # Dynamic resource: recent receipts
        if uri.startswith("receipts://recent"):
            return self._get_recent_resource(uri)

        # Dynamic resource: by ID
        if uri.startswith("receipts://by-id/"):
            return self._get_by_id_resource(uri)

        raise NotFoundError(f"Resource not found: {uri}")

    def _get_schema_resource(self) -> Dict[str, Any]:
        """
        Get the receipt schema static resource.

        Returns:
            Schema definition as JSON
        """
        schema = {
            "type": "object",
            "title": "Receipt",
            "description": "A financial receipt with automatic VAT calculation",
            "properties": {
                "id": {
                    "type": "string",
                    "format": "uuid",
                    "description": "Unique receipt identifier",
                },
                "serial_number": {
                    "type": "string",
                    "description": "Human-readable unique serial number (format: YYYY-NNNNNN)",
                    "pattern": r"^\d{4}-\d{6}$",
                },
                "payer_name": {
                    "type": "string",
                    "description": "Name of the person/entity paying",
                    "minLength": 1,
                    "maxLength": 255,
                },
                "payee_name": {
                    "type": "string",
                    "description": "Name of the person/entity receiving payment",
                    "minLength": 1,
                    "maxLength": 255,
                },
                "amount": {
                    "type": "string",
                    "description": "Base amount before VAT (decimal string)",
                    "pattern": r"^\d+\.\d{2}$",
                },
                "currency": {
                    "type": "string",
                    "description": "ISO 4217 currency code",
                    "minLength": 3,
                    "maxLength": 3,
                    "examples": ["USD", "EUR", "ILS", "GBP"],
                },
                "description": {
                    "type": ["string", "null"],
                    "description": "Optional description of the transaction",
                    "maxLength": 1000,
                },
                "created_at": {
                    "type": "string",
                    "format": "date-time",
                    "description": "ISO 8601 timestamp when receipt was created",
                },
                "vat_amount": {
                    "type": "string",
                    "description": "Calculated VAT amount (decimal string)",
                    "pattern": r"^\d+\.\d{2}$",
                },
                "total_amount": {
                    "type": "string",
                    "description": "Total amount including VAT (decimal string)",
                    "pattern": r"^\d+\.\d{2}$",
                },
            },
            "required": [
                "id",
                "serial_number",
                "payer_name",
                "payee_name",
                "amount",
                "currency",
                "created_at",
                "vat_amount",
                "total_amount",
            ],
        }

        return {
            "uri": "receipts://schema",
            "mimeType": "application/json",
            "contents": json.dumps(schema, indent=2),
        }

    def _get_recent_resource(self, uri: str) -> Dict[str, Any]:
        """
        Get recent receipts dynamic resource.

        Args:
            uri: URI like "receipts://recent" or "receipts://recent?limit=20"

        Returns:
            Recent receipts as JSON

        Raises:
            ValidationError: If limit parameter is invalid
        """
        # Parse query parameters
        parsed = urlparse(uri)
        query_params = parse_qs(parsed.query)
        
        # Extract limit
        limit = 10  # Default
        if "limit" in query_params:
            try:
                limit = int(query_params["limit"][0])
                if limit < 1 or limit > 100:
                    raise ValidationError("Limit must be between 1 and 100")
            except (ValueError, IndexError) as e:
                raise ValidationError(f"Invalid limit parameter: {e}") from e

        # Get recent receipts by searching with no filters
        receipts = self._service.search(
            payer_name=None,
            payee_name=None,
            start_date=None,
            end_date=None,
        )

        # Sort by created_at descending and limit
        sorted_receipts = sorted(
            receipts, key=lambda r: r.created_at, reverse=True
        )[:limit]

        # Convert to dictionaries
        receipt_dicts = [
            {
                "id": str(r.id),
                "serial_number": r.serial_number,
                "payer_name": r.payer_name,
                "payee_name": r.payee_name,
                "amount": str(r.amount),
                "currency": r.currency,
                "description": r.description,
                "created_at": r.created_at.isoformat(),
                "vat_amount": str(r.vat_amount),
                "total_amount": str(r.total_amount),
            }
            for r in sorted_receipts
        ]

        return {
            "uri": uri,
            "mimeType": "application/json",
            "contents": json.dumps(
                {"receipts": receipt_dicts, "count": len(receipt_dicts)}, indent=2
            ),
        }

    def _get_by_id_resource(self, uri: str) -> Dict[str, Any]:
        """
        Get receipt by ID dynamic resource.

        Args:
            uri: URI like "receipts://by-id/123e4567-e89b-12d3-a456-426614174000"

        Returns:
            Receipt data as JSON

        Raises:
            ValidationError: If ID format is invalid
            NotFoundError: If receipt not found
        """
        # Extract ID from URI
        match = re.match(r"^receipts://by-id/([a-f0-9-]+)$", uri, re.IGNORECASE)
        if not match:
            raise ValidationError(f"Invalid by-id resource URI: {uri}")

        receipt_id_str = match.group(1)

        # Parse UUID
        from uuid import UUID

        try:
            receipt_id = UUID(receipt_id_str)
        except ValueError as e:
            raise ValidationError(f"Invalid UUID format: {receipt_id_str}") from e

        # Get receipt
        receipt = self._service.get_by_id(receipt_id)

        # Convert to dictionary
        receipt_dict = {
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

        return {
            "uri": uri,
            "mimeType": "application/json",
            "contents": json.dumps(receipt_dict, indent=2),
        }
