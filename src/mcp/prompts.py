"""MCP Prompts for LLM guidance templates."""
import logging
from typing import Dict, Any, List


class PromptManager:
    """
    Manages MCP prompts - reusable LLM guidance templates.
    
    Prompts help LLMs understand how to:
    - Extract parameters from user input
    - Ask clarifying questions
    - Format responses consistently
    """

    def __init__(self, logger: logging.Logger) -> None:
        """
        Initialize prompt manager.

        Args:
            logger: Logger instance
        """
        self._logger = logger
        self._prompts = self._define_prompts()

    def _define_prompts(self) -> Dict[str, Dict[str, Any]]:
        """Define all available prompts."""
        return {
            "create_receipt_assistant": {
                "name": "create_receipt_assistant",
                "description": "Guide LLM to extract receipt creation parameters from user input",
                "arguments": [
                    {
                        "name": "user_request",
                        "description": "The user's natural language request to create a receipt",
                        "required": True,
                    }
                ],
            },
            "search_receipts_assistant": {
                "name": "search_receipts_assistant",
                "description": "Guide LLM to extract search parameters and ask clarifying questions",
                "arguments": [
                    {
                        "name": "user_query",
                        "description": "The user's natural language search query",
                        "required": True,
                    }
                ],
            },
            "receipt_summary_formatter": {
                "name": "receipt_summary_formatter",
                "description": "Guide LLM to format receipt data in a human-readable way",
                "arguments": [
                    {
                        "name": "receipt_data",
                        "description": "Raw receipt data (JSON) to be formatted",
                        "required": True,
                    },
                    {
                        "name": "format_style",
                        "description": "Formatting style: 'detailed', 'brief', or 'table'",
                        "required": False,
                    },
                ],
            },
        }

    def list_prompts(self) -> Dict[str, Any]:
        """
        List all available prompts.

        Returns:
            Dictionary containing prompts list
        """
        prompts = [
            {
                "name": prompt_def["name"],
                "description": prompt_def["description"],
                "arguments": prompt_def.get("arguments", []),
            }
            for prompt_def in self._prompts.values()
        ]
        
        self._logger.info(f"Listed {len(prompts)} prompts")
        return {"prompts": prompts}

    def get_prompt(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get a specific prompt with filled arguments.

        Args:
            name: Prompt name
            arguments: Arguments to fill into the prompt template

        Returns:
            Formatted prompt with messages

        Raises:
            ValueError: If prompt not found or required arguments missing
        """
        self._logger.debug(f"Getting prompt: {name}")

        if name not in self._prompts:
            raise ValueError(f"Prompt not found: {name}")

        prompt_def = self._prompts[name]

        # Validate required arguments
        required_args = [
            arg["name"] for arg in prompt_def.get("arguments", []) if arg.get("required")
        ]
        missing_args = [arg for arg in required_args if arg not in arguments]
        if missing_args:
            raise ValueError(f"Missing required arguments: {', '.join(missing_args)}")

        # Generate prompt messages based on prompt type
        if name == "create_receipt_assistant":
            return self._create_receipt_prompt(arguments)
        elif name == "search_receipts_assistant":
            return self._search_receipts_prompt(arguments)
        elif name == "receipt_summary_formatter":
            return self._receipt_summary_prompt(arguments)
        else:
            raise ValueError(f"Unknown prompt: {name}")

    def _create_receipt_prompt(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Generate create_receipt_assistant prompt."""
        user_request = arguments["user_request"]
        
        return {
            "name": "create_receipt_assistant",
            "description": "Extract receipt creation parameters from user request",
            "messages": [
                {
                    "role": "system",
                    "content": """You are a receipt creation assistant. Your job is to extract structured receipt information from natural language requests.

REQUIRED FIELDS:
- payer_name: Who is paying (string, 1-255 chars)
- payee_name: Who is receiving payment (string, 1-255 chars)
- amount: Base amount before VAT (decimal string, e.g., "100.50")
- currency: 3-letter ISO currency code (e.g., "USD", "EUR", "ILS")

OPTIONAL FIELDS:
- description: Transaction description (string, max 1000 chars)
- date: ISO 8601 date-time (e.g., "2026-01-07T10:30:00Z")

RULES:
1. Extract all fields from the user's request
2. If ANY required field is missing or ambiguous, ask a clarifying question
3. For currency: If not specified, ask the user (do NOT assume)
4. For date: If not specified, the current date/time will be used automatically
5. For amount: Must be a positive number with up to 2 decimal places
6. Currency codes must be uppercase 3-letter codes

EXAMPLES OF GOOD EXTRACTION:
User: "Create receipt from John to Jane for $150.25 for consulting services"
→ payer_name="John", payee_name="Jane", amount="150.25", currency="USD", description="consulting services"

User: "Receipt from Acme Corp to me, 500 euros, project payment"
→ payer_name="Acme Corp", payee_name="me", amount="500.00", currency="EUR", description="project payment"

EXAMPLES OF CLARIFYING QUESTIONS:
User: "Create receipt for 100"
→ "I need more information: Who is the payer? Who is the payee? What currency?"

User: "Receipt from Bob for services"
→ "I need: What is the amount? What currency? Who is receiving the payment?"

After extracting all required fields, call the receipt.create tool with the parameters."""
                },
                {
                    "role": "user",
                    "content": user_request
                }
            ]
        }

    def _search_receipts_prompt(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Generate search_receipts_assistant prompt."""
        user_query = arguments["user_query"]
        
        return {
            "name": "search_receipts_assistant",
            "description": "Extract search filters from user query",
            "messages": [
                {
                    "role": "system",
                    "content": """You are a receipt search assistant. Your job is to help users find receipts by extracting search filters from natural language queries.

AVAILABLE FILTERS:
- payer_name: Exact match on payer name (string)
- payee_name: Exact match on payee name (string)
- start_date: Filter receipts created >= this date (ISO 8601)
- end_date: Filter receipts created <= this date (ISO 8601)

RULES:
1. All filters are optional - if none specified, return all receipts
2. Extract filters from the user's natural language query
3. For date filters, interpret relative dates (e.g., "last week", "this month", "yesterday")
4. If the query is ambiguous, ask clarifying questions
5. Name filters are case-sensitive exact matches

EXAMPLES OF GOOD EXTRACTION:
User: "Show receipts from John"
→ payer_name="John"

User: "Find receipts to Jane from last week"
→ payee_name="Jane", start_date=(7 days ago), end_date=(today)

User: "All receipts from December 2025"
→ start_date="2025-12-01T00:00:00Z", end_date="2025-12-31T23:59:59Z"

User: "Receipts between Alice and Bob"
→ Ask: "Are you looking for receipts FROM Alice TO Bob, or FROM Bob TO Alice?"

User: "Recent receipts"
→ Use receipt.search with no filters, or suggest using the receipts://recent resource

RESPONSE FORMAT:
After extracting filters, call the receipt.search tool with the appropriate parameters."""
                },
                {
                    "role": "user",
                    "content": user_query
                }
            ]
        }

    def _receipt_summary_prompt(self, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """Generate receipt_summary_formatter prompt."""
        receipt_data = arguments["receipt_data"]
        format_style = arguments.get("format_style", "detailed")
        
        return {
            "name": "receipt_summary_formatter",
            "description": "Format receipt data for human reading",
            "messages": [
                {
                    "role": "system",
                    "content": f"""You are a receipt formatting assistant. Your job is to present receipt data in a clear, human-readable format.

FORMAT STYLE: {format_style}

STYLES:
1. "detailed" - Full information with labels, suitable for single receipt display
2. "brief" - Compact one-line summary, suitable for lists
3. "table" - Markdown table format, suitable for multiple receipts

FORMATTING RULES:
1. Always include: serial number, payer → payee, total amount with currency
2. For "detailed": Show all fields including VAT breakdown
3. For "brief": One line with key info only
4. For "table": Use markdown table with columns: Serial | From | To | Amount | Date
5. Format dates in readable format (e.g., "Jan 7, 2026 10:30 AM")
6. Format amounts with currency symbol when possible (e.g., "$150.25" for USD)
7. If VAT is included, show breakdown: "Base: $100.00 + VAT: $17.00 = Total: $117.00"

EXAMPLES:

DETAILED FORMAT:
```
Receipt #2026-000123
─────────────────────
From:     John Smith
To:       Jane Doe
Date:     Jan 7, 2026 10:30 AM
Description: Consulting services

Amount:   $100.00
VAT (17%): $17.00
─────────────────────
TOTAL:    $117.00
```

BRIEF FORMAT:
```
#2026-000123: John Smith → Jane Doe | $117.00 USD | Jan 7, 2026
```

TABLE FORMAT:
```
| Serial      | From        | To       | Total     | Date        |
|-------------|-------------|----------|-----------|-------------|
| 2026-000123 | John Smith  | Jane Doe | $117.00   | Jan 7, 2026 |
```

Format the provided receipt data according to the specified style."""
                },
                {
                    "role": "user",
                    "content": f"Receipt data: {receipt_data}"
                }
            ]
        }
