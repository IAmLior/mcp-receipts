# Step 3 Quick Reference

## MCP Server Endpoints

### Tools (6 total)
```
tools/list         → List all available tools
tools/call         → Execute a tool
```

**Available tools:**
- `receipt.create` - Create receipt with VAT
- `receipt.get` - Get receipt by UUID
- `receipt.search` - Search with filters
- `receipt.get_by_serial` - Get by serial number
- `receipt.update_description` - Update description
- `receipt.delete` - Delete receipt

### Resources (3 total)
```
resources/list     → List all available resources
resources/read     → Read a specific resource by URI
```

**Available resources:**
- `receipts://schema` - Receipt JSON schema (static)
- `receipts://recent?limit=N` - Recent receipts (dynamic, default 10)
- `receipts://by-id/{uuid}` - Specific receipt (dynamic)

### Prompts (3 total)
```
prompts/list       → List all available prompts
prompts/get        → Get a specific prompt with arguments
```

**Available prompts:**
- `create_receipt_assistant` - Extract creation parameters
- `search_receipts_assistant` - Build search queries
- `receipt_summary_formatter` - Format output

## Example Requests

### List Tools
```json
{"method": "tools/list"}
```

### Create Receipt
```json
{
  "method": "tools/call",
  "params": {
    "name": "receipt.create",
    "arguments": {
      "payer_name": "John",
      "payee_name": "Jane",
      "amount": "100.00",
      "currency": "USD"
    }
  }
}
```

### Get Recent Receipts (Resource)
```json
{
  "method": "resources/read",
  "params": {
    "uri": "receipts://recent?limit=5"
  }
}
```

### Get Create Assistant Prompt
```json
{
  "method": "prompts/get",
  "params": {
    "name": "create_receipt_assistant",
    "arguments": {
      "user_request": "Create receipt from Alice to Bob for $50"
    }
  }
}
```

## Error Codes

| Code | Domain Exception | Usage |
|------|-----------------|-------|
| `invalid_request` | ValidationError | Bad input, malformed URI |
| `not_found` | NotFoundError | Receipt/resource not found |
| `conflict` | ConflictError | Duplicate ID/serial |
| `internal_error` | StorageError | Database errors |

## Running Tests

```powershell
# All tests
pytest

# Specific module
pytest tests/test_mcp_resources.py

# With coverage
pytest --cov=src tests/
```

## Running Server

```powershell
python mcp_server.py
```

Server listens on stdin for JSON-RPC requests and writes responses to stdout.

## File Structure

```
src/mcp/
├── server.py         # Main MCP server
├── tools.py          # 6 tool schemas
├── handlers.py       # Tool handlers
├── resources.py      # 3 resources (static + dynamic)
├── prompts.py        # 3 prompts for LLM
└── error_mapper.py   # Exception mapping
```

## Quick Stats

- **Total Tests**: 112 (all passing ✅)
- **Tools**: 6
- **Resources**: 3 (1 static, 2 dynamic)
- **Prompts**: 3
- **Lines of Code**: ~3000 (excluding tests)
- **Test Coverage**: 100% of MCP layer
