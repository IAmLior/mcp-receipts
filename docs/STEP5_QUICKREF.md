# STEP 5 QUICK REFERENCE

## SDK, CLI, and Web UI Quick Reference

### Table of Contents
1. [SDK Quick Reference](#sdk-quick-reference)
2. [CLI Quick Reference](#cli-quick-reference)
3. [Web UI Quick Reference](#web-ui-quick-reference)
4. [Testing](#testing)

---

## SDK Quick Reference

### Installation
```python
pip install -r requirements.txt
```

### Basic SDK Usage
```python
from decimal import Decimal
from src.sdk import ReceiptClient

# Initialize
client = ReceiptClient()  # Uses env MCP_SERVER_URL or http://localhost:8000

# Create receipt
receipt = client.create_receipt(
    payer_name="John", payee_name="Acme",
    amount=Decimal("100"), currency="ILS"
)

# Get by ID or serial
receipt = client.get_receipt("uuid-here")
receipt = client.get_by_serial("RCP-2026-001")

# Search
receipts = client.search_receipts(payer_name="John")

# Recent
recent = client.get_recent(limit=10)

# Update
updated = client.update_description("uuid", "New description")

# Delete
success = client.delete_receipt("uuid")

# Cleanup
client.close()
```

### Context Manager
```python
with ReceiptClient() as client:
    receipt = client.create_receipt(...)
```

### Error Handling
```python
from src.sdk.exceptions import NotFoundError, ValidationError

try:
    receipt = client.get_receipt("bad-id")
except NotFoundError:
    print("Not found")
except ValidationError:
    print("Invalid input")
```

## CLI Quick Reference

### Commands
```bash
# Create
python -m src.cli.main create --payer "Alice" --payee "Bob" --amount 100 --currency ILS

# Get
python -m src.cli.main get --id <uuid>
python -m src.cli.main get --serial "RCP-2026-001"

# Search
python -m src.cli.main search --payer "Alice"
python -m src.cli.main search --from "2026-01-01T00:00:00"

# Recent
python -m src.cli.main recent --limit 10

# Update
python -m src.cli.main update --id <uuid> --description "New desc"

# Delete
python -m src.cli.main delete --id <uuid> --force
```

### Server Override
```bash
python -m src.cli.main --server-url http://custom:9000 <command>
```

---

## Web UI Quick Reference

### Running the Web UI
```bash
# Terminal 1: Start MCP server
python app.py

# Terminal 2: Start Web UI  
python -m src.web.app
```

### Access
- Open browser: `http://localhost:8001`
- MCP Server: `http://localhost:8000`

### Available Pages
- **Home** (`/`) - View recent receipts table
- **Create** (`/create`) - Form to create new receipt
- **Search** (`/search`) - Filter by payer, payee, or date range
- **Details** (`/receipt/{id}`) - View full receipt with VAT breakdown

### Configuration
```bash
# Environment variables
export WEB_UI_HOST=127.0.0.1
export WEB_UI_PORT=8001
export MCP_SERVER_URL=http://localhost:8000
```

### Features
- Server-rendered HTML with Jinja2
- Responsive CSS design
- Uses SDK internally (no business logic duplication)
- Error handling with friendly messages
- Success redirects after creation

---

## Testing
```bash
# All tests
pytest

# SDK only
pytest tests/test_sdk_client.py -v

# CLI only
pytest tests/test_cli.py -v

# Web UI only
pytest tests/test_web_ui.py -v
```

## Environment Variables
```bash
export MCP_SERVER_URL=http://localhost:8000  # SDK/Web UI server URL
export WEB_UI_HOST=127.0.0.1                 # Web UI host
export WEB_UI_PORT=8001                      # Web UI port
export DB_URL=sqlite:///receipts.db          # Server DB
export VAT_RATE=0.17                         # Server VAT rate
export LOG_LEVEL=INFO                        # Server logging
```

## Module Structure
```
src/sdk/
  __init__.py          # Exports
  client.py            # ReceiptClient
  exceptions.py        # SDK exceptions

src/cli/
  __init__.py          # Exports
  main.py              # CLI entry point
  formatting.py        # Output formatting

src/web/
  __init__.py          # Exports
  app.py               # FastAPI application
  config.py            # Configuration
  routes/              # Route handlers
  templates/           # Jinja2 HTML templates
  static/              # CSS and assets

tests/
  test_sdk_client.py   # SDK tests
  test_cli.py          # CLI tests
  test_web_ui.py       # Web UI tests
```

## Error Exit Codes
- `0`: Success
- `1`: Error (validation, not found, server error, etc.)
- `130`: Cancelled by user (Ctrl+C)
