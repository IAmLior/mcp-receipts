## Step 4 Quick Reference: Transport Layer

### Architecture Overview

```
┌─────────────────────────────────────┐
│      Entry Points                    │
│  ┌──────────┐    ┌───────────────┐  │
│  │ app.py   │    │ mcp_server.py │  │
│  │  (HTTP)  │    │    (STDIO)    │  │
│  └────┬─────┘    └───────┬───────┘  │
└───────┼──────────────────┼──────────┘
        │                  │
        ▼                  ▼
┌──────────────────────────────────────┐
│      Transport Layer                 │
│  ┌──────────────┐  ┌──────────────┐ │
│  │   HTTP       │  │    STDIO     │ │
│  │  Transport   │  │  Transport   │ │
│  └──────┬───────┘  └───────┬──────┘ │
└─────────┼──────────────────┼────────┘
          │                  │
          └────────┬─────────┘
                   ▼
        ┌─────────────────────┐
        │   MCP Dispatcher    │
        │ (Transport-agnostic)│
        └──────────┬──────────┘
                   │
        ┌──────────┴──────────┐
        │                     │
        ▼                     ▼
  ┌─────────┐          ┌──────────┐
  │ Handlers│          │ Services │
  └─────────┘          └──────────┘
```

### Transport Protocol

```python
class Transport(Protocol):
    def start() -> None: ...
    def stop() -> None: ...
    def set_request_handler(handler: RequestHandler) -> None: ...
```

### HTTP Server (app.py)

**Start:**
```powershell
python app.py
# Runs on http://127.0.0.1:8000
```

**Configuration:**
```env
HTTP_HOST=127.0.0.1  # Default
HTTP_PORT=8000       # Default
```

**Endpoints:**
- `GET /health` - Health check
- `POST /tools/list` - List available tools
- `POST /tools/call` - Execute tool
- `POST /resources/list` - List resources
- `POST /resources/read` - Read resource
- `POST /prompts/list` - List prompts
- `POST /prompts/get` - Get prompt

### STDIO Server (mcp_server.py)

**Start:**
```powershell
python mcp_server.py
# Reads from stdin, writes to stdout
```

**Format:** JSON-RPC (one request per line)

### Curl Examples

**Create Receipt:**
```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "receipt.create",
    "arguments": {
      "payer_name": "Alice",
      "payee_name": "Bob",
      "amount": "100.00",
      "currency": "USD"
    }
  }'
```

**List Tools:**
```bash
curl -X POST http://localhost:8000/tools/list
```

**Get Resource:**
```bash
curl -X POST http://localhost:8000/resources/read \
  -H "Content-Type: application/json" \
  -d '{"uri": "receipts://recent?limit=5"}'
```

**Search Receipts:**
```bash
curl -X POST http://localhost:8000/tools/call \
  -H "Content-Type: application/json" \
  -d '{
    "name": "receipt.search",
    "arguments": {
      "payer_name": "Alice"
    }
  }'
```

**Get Prompt:**
```bash
curl -X POST http://localhost:8000/prompts/get \
  -H "Content-Type: application/json" \
  -d '{
    "name": "create_receipt_assistant",
    "arguments": {
      "user_request": "Create receipt from Alice to Bob for $50"
    }
  }'
```

### PowerShell Examples

**Create Receipt:**
```powershell
$body = @{
    name = "receipt.create"
    arguments = @{
        payer_name = "Alice"
        payee_name = "Bob"
        amount = "100.00"
        currency = "USD"
    }
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8000/tools/call" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body
```

**List Resources:**
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/resources/list" `
    -Method Post `
    -ContentType "application/json"
```

### Key Files

| File | Purpose |
|------|---------|
| `src/transport/base.py` | Transport protocol definition |
| `src/transport/http_fastapi.py` | HTTP transport (FastAPI) |
| `src/transport/stdio_transport.py` | STDIO transport |
| `src/transport/test_transport.py` | In-memory test transport |
| `src/mcp_core/dispatcher.py` | Transport-agnostic MCP logic |
| `app.py` | HTTP server entry point |
| `mcp_server.py` | STDIO server entry point |

### Testing

**Run transport tests:**
```powershell
python -m pytest tests/test_mcp_core_dispatcher.py -v
python -m pytest tests/test_transport_http.py -v
python -m pytest tests/test_transport_test.py -v
```

**Run all tests:**
```powershell
python -m pytest -v
```

### Transport Swappability

To add a new transport:

1. Create class implementing `Transport` protocol
2. Implement `start()`, `stop()`, `set_request_handler()`
3. Create entry point that wires dispatcher to new transport
4. No changes needed to MCP core or business logic

**Example:**
```python
# new_server.py
from src.mcp_core import MCPDispatcher
from src.transport.my_transport import MyTransport

dispatcher = MCPDispatcher(handlers, resources, prompts, errors, logger)
transport = MyTransport(config)
transport.set_request_handler(dispatcher.handle_request)
transport.start()
```

### Dependencies (New)

- `fastapi==0.109.0` - Web framework
- `uvicorn==0.27.0` - ASGI server
- `httpx==0.26.0` - HTTP client (for testing)
- `pydantic==2.5.3` - Data validation

### Response Format

**Success:**
```json
{
  "result": {
    "id": "uuid...",
    "serial_number": "2024-000001",
    ...
  }
}
```

**Error:**
```json
{
  "error": {
    "code": "not_found",
    "message": "Receipt not found"
  }
}
```

### HTTP Status Codes

- `200 OK` - All responses (including errors)
- `500 Internal Server Error` - Unhandled exceptions

MCP errors are returned in response body with 200 status.
