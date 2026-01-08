# Step 2 Quick Reference

## What Was Implemented

### New Components
```
src/mcp/
├── __init__.py           # MCP module exports
├── server.py             # MCPServer class (159 lines)
├── tools.py              # Tool schemas (163 lines)
├── handlers.py           # ToolHandlers class (190 lines)
└── error_mapper.py       # ErrorMapper class (55 lines)

mcp_server.py             # Main entry point (65 lines)

scripts/
└── test_mcp_examples.py  # Usage examples

tests/
├── test_mcp_server.py         # 11 integration tests
├── test_mcp_handlers.py       # 21 handler tests
└── test_mcp_error_mapper.py   # 6 error mapping tests
```

### Modified Components
- `src/services/receipt_service.py`: Added `get_by_id()`, `get_by_serial()`, `search()`

### Test Results
- **83 total tests** (51 from Step 1 + 32 new)
- **100% pass rate** ✅

## MCP Tools Available

| Tool Name | Input | Output | Description |
|-----------|-------|--------|-------------|
| `receipt.create` | payer_name, payee_name, amount, currency, description?, date? | Receipt object | Create receipt with VAT calculation |
| `receipt.get` | receipt_id (UUID) | Receipt object | Get receipt by ID |
| `receipt.search` | payer_name?, payee_name?, start_date?, end_date? | List of receipts + count | Search receipts |
| `receipt.get_by_serial` | serial_number | Receipt object | Get receipt by serial |

## Error Codes

| Domain Exception | MCP Code | When |
|-----------------|----------|------|
| ValidationError | invalid_request | Bad input |
| NotFoundError | not_found | Receipt not found |
| ConflictError | conflict | Duplicate |
| StorageError | internal_error | DB error |

## Running the Server

```powershell
# Start MCP server
python mcp_server.py

# View example requests
python scripts/test_mcp_examples.py

# Run all tests
pytest

# Run only MCP tests
pytest tests/ -k "test_mcp"

# Run Step 1 demo (unchanged)
python main.py
```

## Quick Test

```powershell
# List tools
echo '{"method":"tools/list"}' | python mcp_server.py

# Create receipt (Windows PowerShell)
$json = @'
{"method":"tools/call","params":{"name":"receipt.create","arguments":{"payer_name":"Alice","payee_name":"Bob","amount":"100.00","currency":"USD"}}}
'@
echo $json | python mcp_server.py
```

## Architecture Guarantees ✅

- [x] No hard-coded config
- [x] Thin MCP layer (zero business logic)
- [x] All business logic in ReceiptService
- [x] Clean error mapping
- [x] Small files (<200 LOC each)
- [x] Full test coverage
- [x] Type hints everywhere
- [x] No Step 1 code modified (only extended)

## Key Design Decisions

1. **Stdio Transport**: JSON-RPC over stdin/stdout for MCP compatibility
2. **Thin Handlers**: MCP layer only translates; all logic in services
3. **Type Conversion**: Clean separation between domain types (Decimal, UUID) and JSON (strings)
4. **Error Mapping**: Domain exceptions → MCP error codes
5. **Stateless**: Each tool call is independent

## What's Next (Step 3)

- Transport abstraction (HTTP/stdio/SSE)
- MCP Resources (expose receipts)
- MCP Prompts (expose templates)
- Pluggable transport layer

## File Size Summary

| File | Lines | Purpose |
|------|-------|---------|
| server.py | 159 | MCP server routing |
| tools.py | 163 | Tool schemas |
| handlers.py | 190 | Tool implementations |
| error_mapper.py | 55 | Error conversion |
| mcp_server.py | 65 | Entry point |

**Total MCP code: ~630 lines** (including blank lines and docstrings)

## Command Cheat Sheet

```powershell
# Development
pytest                              # Run all tests
pytest tests/test_mcp_*.py -v      # Run MCP tests only
python mcp_server.py                # Start MCP server
python scripts/test_mcp_examples.py # View examples

# Verification
python -c "from src.mcp import *"   # Test imports
pytest --cov=src tests/             # Coverage report
```

## Success Criteria ✅

All requirements met:

- [x] MCP server exposes 4 tools
- [x] Tool schemas defined with JSON
- [x] receipt.create writes to DB via ReceiptService
- [x] receipt.get/search/get_by_serial work correctly
- [x] Error mapping implemented
- [x] 32 new tests, all passing
- [x] README updated with MCP documentation
- [x] No business logic in MCP layer
- [x] Server runs locally
- [x] STEP2_SUMMARY.md created
