"""Tool schemas for MCP receipt management tools."""
from typing import Dict, Any

# Tool schema definitions following MCP specification
TOOL_SCHEMAS: Dict[str, Dict[str, Any]] = {
    "receipt.create": {
        "name": "receipt.create",
        "description": "Create a new receipt with automatic VAT calculation and serial number generation",
        "inputSchema": {
            "type": "object",
            "properties": {
                "payer_name": {
                    "type": "string",
                    "description": "Name of the person/entity paying",
                    "minLength": 1,
                },
                "payee_name": {
                    "type": "string",
                    "description": "Name of the person/entity receiving payment",
                    "minLength": 1,
                },
                "amount": {
                    "type": "string",
                    "description": "Base amount before VAT (decimal string, e.g., '100.50')",
                    "pattern": r"^\d+(\.\d{1,2})?$",
                },
                "currency": {
                    "type": "string",
                    "description": "Currency code (e.g., 'USD', 'ILS')",
                    "minLength": 3,
                    "maxLength": 3,
                },
                "description": {
                    "type": "string",
                    "description": "Optional description of the transaction",
                },
                "date": {
                    "type": "string",
                    "description": "Optional ISO 8601 date-time (e.g., '2026-01-03T10:30:00Z')",
                    "format": "date-time",
                },
            },
            "required": ["payer_name", "payee_name", "amount", "currency"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string", "description": "Receipt UUID"},
                "serial_number": {"type": "string", "description": "Unique serial number"},
                "payer_name": {"type": "string"},
                "payee_name": {"type": "string"},
                "amount": {"type": "string", "description": "Base amount"},
                "currency": {"type": "string"},
                "description": {"type": ["string", "null"]},
                "created_at": {"type": "string", "format": "date-time"},
                "vat_amount": {"type": "string", "description": "Calculated VAT"},
                "total_amount": {"type": "string", "description": "Total including VAT"},
            },
        },
    },
    "receipt.get": {
        "name": "receipt.get",
        "description": "Retrieve a receipt by its UUID",
        "inputSchema": {
            "type": "object",
            "properties": {
                "receipt_id": {
                    "type": "string",
                    "description": "UUID of the receipt to retrieve",
                    "format": "uuid",
                }
            },
            "required": ["receipt_id"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "serial_number": {"type": "string"},
                "payer_name": {"type": "string"},
                "payee_name": {"type": "string"},
                "amount": {"type": "string"},
                "currency": {"type": "string"},
                "description": {"type": ["string", "null"]},
                "created_at": {"type": "string", "format": "date-time"},
                "vat_amount": {"type": "string"},
                "total_amount": {"type": "string"},
            },
        },
    },
    "receipt.search": {
        "name": "receipt.search",
        "description": "Search receipts with optional filters",
        "inputSchema": {
            "type": "object",
            "properties": {
                "payer_name": {
                    "type": "string",
                    "description": "Filter by payer name (exact match)",
                },
                "payee_name": {
                    "type": "string",
                    "description": "Filter by payee name (exact match)",
                },
                "start_date": {
                    "type": "string",
                    "description": "Filter by created_at >= start_date (ISO 8601)",
                    "format": "date-time",
                },
                "end_date": {
                    "type": "string",
                    "description": "Filter by created_at <= end_date (ISO 8601)",
                    "format": "date-time",
                },
            },
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "receipts": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "string"},
                            "serial_number": {"type": "string"},
                            "payer_name": {"type": "string"},
                            "payee_name": {"type": "string"},
                            "amount": {"type": "string"},
                            "currency": {"type": "string"},
                            "description": {"type": ["string", "null"]},
                            "created_at": {"type": "string", "format": "date-time"},
                            "vat_amount": {"type": "string"},
                            "total_amount": {"type": "string"},
                        },
                    },
                },
                "count": {"type": "integer", "description": "Number of results"},
            },
        },
    },
    "receipt.get_by_serial": {
        "name": "receipt.get_by_serial",
        "description": "Retrieve a receipt by its serial number",
        "inputSchema": {
            "type": "object",
            "properties": {
                "serial_number": {
                    "type": "string",
                    "description": "Serial number of the receipt",
                    "minLength": 1,
                }
            },
            "required": ["serial_number"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "serial_number": {"type": "string"},
                "payer_name": {"type": "string"},
                "payee_name": {"type": "string"},
                "amount": {"type": "string"},
                "currency": {"type": "string"},
                "description": {"type": ["string", "null"]},
                "created_at": {"type": "string", "format": "date-time"},
                "vat_amount": {"type": "string"},
                "total_amount": {"type": "string"},
            },
        },
    },
    "receipt.update_description": {
        "name": "receipt.update_description",
        "description": "Update the description field of an existing receipt",
        "inputSchema": {
            "type": "object",
            "properties": {
                "receipt_id": {
                    "type": "string",
                    "description": "UUID of the receipt to update",
                    "format": "uuid",
                },
                "description": {
                    "type": ["string", "null"],
                    "description": "New description (null to clear)",
                    "maxLength": 1000,
                },
            },
            "required": ["receipt_id"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "id": {"type": "string"},
                "serial_number": {"type": "string"},
                "payer_name": {"type": "string"},
                "payee_name": {"type": "string"},
                "amount": {"type": "string"},
                "currency": {"type": "string"},
                "description": {"type": ["string", "null"]},
                "created_at": {"type": "string", "format": "date-time"},
                "vat_amount": {"type": "string"},
                "total_amount": {"type": "string"},
            },
        },
    },
    "receipt.delete": {
        "name": "receipt.delete",
        "description": "Delete a receipt by its UUID",
        "inputSchema": {
            "type": "object",
            "properties": {
                "receipt_id": {
                    "type": "string",
                    "description": "UUID of the receipt to delete",
                    "format": "uuid",
                }
            },
            "required": ["receipt_id"],
        },
        "outputSchema": {
            "type": "object",
            "properties": {
                "success": {"type": "boolean"},
                "message": {"type": "string"},
            },
        },
    },
}

