"""Test script to demonstrate MCP server functionality.

This script shows how to send requests to the MCP server and receive responses.
It doesn't actually connect to the server - it demonstrates the request/response format.
"""
import json

# Example requests that can be sent to the MCP server via stdin

def print_request(name: str, request: dict) -> None:
    """Print a formatted MCP request example."""
    print(f"\n{'='*60}")
    print(f"Example: {name}")
    print(f"{'='*60}")
    print("Request (send to stdin):")
    print(json.dumps(request, indent=2))
    print()


# Example 1: List available tools
print_request(
    "List Tools",
    {"method": "tools/list"}
)

# Example 2: Create a receipt
print_request(
    "Create Receipt",
    {
        "method": "tools/call",
        "params": {
            "name": "receipt.create",
            "arguments": {
                "payer_name": "Alice Smith",
                "payee_name": "Bob's Consulting",
                "amount": "500.00",
                "currency": "USD",
                "description": "Consulting services for January 2026"
            }
        }
    }
)

# Example 3: Get receipt by ID (use ID from create response)
print_request(
    "Get Receipt by ID",
    {
        "method": "tools/call",
        "params": {
            "name": "receipt.get",
            "arguments": {
                "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
            }
        }
    }
)

# Example 4: Search receipts with filters
print_request(
    "Search Receipts",
    {
        "method": "tools/call",
        "params": {
            "name": "receipt.search",
            "arguments": {
                "payer_name": "Alice Smith",
                "start_date": "2026-01-01T00:00:00Z",
                "end_date": "2026-01-31T23:59:59Z"
            }
        }
    }
)

# Example 5: Get receipt by serial number
print_request(
    "Get Receipt by Serial Number",
    {
        "method": "tools/call",
        "params": {
            "name": "receipt.get_by_serial",
            "arguments": {
                "serial_number": "RCP-20260103-000001"
            }
        }
    }
)

# Example 6: Search all receipts (no filters)
print_request(
    "Search All Receipts",
    {
        "method": "tools/call",
        "params": {
            "name": "receipt.search",
            "arguments": {}
        }
    }
)

print("\n" + "="*60)
print("HOW TO USE:")
print("="*60)
print("""
1. Start the MCP server:
   python mcp_server.py

2. Send requests to stdin (one JSON object per line):
   echo '{"method": "tools/list"}' | python mcp_server.py

3. Or use an MCP client library to communicate with the server

4. The server will respond with JSON on stdout

Expected response format for successful tool calls:
{
  "result": {
    "id": "uuid-here",
    "serial_number": "RCP-20260103-000001",
    ...
  }
}

Expected response format for errors:
{
  "error": {
    "code": "not_found",
    "message": "Receipt not found"
  }
}
""")
