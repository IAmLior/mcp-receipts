# STEP 5: SDK, CLI, and Web UI Implementation

## Overview
Step 5 adds a Python SDK client, command-line interface (CLI), and Web UI for the Receipt Management System, providing friendly experiences for developers, terminal users, and browser users on top of the MCP server.

## Components Added

### 1. SDK Layer (`src/sdk/`)

#### `src/sdk/client.py`
- **ReceiptClient**: Main SDK client class
  - `create_receipt()`: Create a new receipt
  - `get_receipt()`: Get receipt by UUID
  - `get_by_serial()`: Get receipt by serial number
  - `search_receipts()`: Search with filters
  - `get_recent()`: Get recent receipts
  - `update_description()`: Update receipt description
  - `delete_receipt()`: Delete a receipt
- Wraps raw MCP HTTP calls with Pythonic API
- Context manager support (`with` statement)
- Configuration via environment variable or constructor

#### `src/sdk/exceptions.py`
- **SDKError**: Base exception
- **ConnectionError**: Network/timeout errors
- **NotFoundError**: Resource not found
- **ValidationError**: Input validation failures
- **ServerError**: Server-side errors
- Maps MCP error codes to friendly exceptions

### 2. CLI Layer (`src/cli/`)

#### `src/cli/main.py`
- Command-line interface using argparse
- Subcommands:
  - `create`: Create a new receipt
  - `get`: Get receipt by ID or serial
  - `search`: Search with filters
  - `recent`: Get recent receipts
  - `update`: Update description
  - `delete`: Delete receipt (with confirmation)
- Clear error messages
- Exit codes (0 = success, 1 = error, 130 = cancelled)

#### `src/cli/formatting.py`
- `format_receipt()`: Pretty-print single receipt
- `format_receipt_list()`: Table view for multiple receipts
- Helper functions: `print_success()`, `print_error()`, `print_info()`, `print_warning()`

### 3. Web UI Layer (`src/web/`)

#### `src/web/app.py`
- FastAPI application for Web UI (runs on port 8001)
- Jinja2 template configuration
- Static files mounting for CSS
- Router includes for all pages
- 404 error handler

#### `src/web/config.py`
- Configuration class for Web UI
- Environment variable loading
- Template and static directory paths
- MCP server URL configuration

#### `src/web/routes/`
- **home.py**: Recent receipts page
- **create.py**: Receipt creation form and submission
- **search.py**: Search with filters (payer, payee, dates)
- **details.py**: Receipt details view with VAT breakdown

#### `src/web/templates/`
- **base.html**: Base layout with navigation and footer
- **home.html**: Recent receipts table
- **create.html**: Receipt creation form
- **search.html**: Search form and results
- **details.html**: Detailed receipt view
- **error.html**: Error page template

#### `src/web/static/`
- **style.css**: Clean, responsive CSS (~300 lines)

### 4. Tests

#### `tests/test_sdk_client.py`
- Comprehensive SDK tests with mocked HTTP
- Tests for all client methods
- Error handling scenarios
- Connection timeout/error tests
- Context manager tests

#### `tests/test_cli.py`
- CLI command tests
- Argument parsing tests
- Error scenario tests
- User interaction tests (confirmation prompts)

#### `tests/test_web_ui.py`
- Web UI route tests with FastAPI TestClient
- Tests for all pages (home, create, search, details)
- Form submission and validation tests
- Error handling (404, not found, validation errors)

## Installation

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Configure Server URL (Optional)
```bash
# Set custom server URL (default: http://localhost:8000)
export MCP_SERVER_URL=http://localhost:8000
```

## Usage

### SDK Usage

#### Basic Example
```python
from decimal import Decimal
from src.sdk import ReceiptClient

# Create client
client = ReceiptClient(base_url="http://localhost:8000")

# Create a receipt
receipt = client.create_receipt(
    payer_name="John Doe",
    payee_name="Acme Corp",
    amount=Decimal("100.00"),
    currency="ILS",
    description="Consulting services"
)
print(f"Created receipt: {receipt['serial_number']}")

# Get receipt by ID
receipt = client.get_receipt(receipt["id"])

# Search receipts
receipts = client.search_receipts(payer_name="John Doe")
print(f"Found {len(receipts)} receipts")

# Get recent receipts
recent = client.get_recent(limit=10)

# Update description
updated = client.update_description(
    receipt_id=receipt["id"],
    description="Updated description"
)

# Delete receipt
client.delete_receipt(receipt["id"])

# Close connection
client.close()
```

#### Using Context Manager
```python
from decimal import Decimal
from src.sdk import ReceiptClient

with ReceiptClient() as client:
    receipt = client.create_receipt(
        payer_name="Alice",
        payee_name="Bob",
        amount=Decimal("50.00"),
        currency="USD"
    )
    print(receipt)
# Connection automatically closed
```

#### Error Handling
```python
from src.sdk import ReceiptClient
from src.sdk.exceptions import NotFoundError, ValidationError, ConnectionError

client = ReceiptClient()

try:
    receipt = client.get_receipt("nonexistent-id")
except NotFoundError:
    print("Receipt not found")
except ValidationError as e:
    print(f"Invalid input: {e}")
except ConnectionError:
    print("Cannot connect to server")
```

### CLI Usage

#### Create Receipt
```bash
# Basic creation
python -m src.cli.main create \
  --payer "John Doe" \
  --payee "Acme Corp" \
  --amount 100 \
  --currency ILS \
  --desc "Consulting services"

# With custom date
python -m src.cli.main create \
  --payer "Alice" \
  --payee "Bob" \
  --amount 50.25 \
  --currency USD \
  --date "2026-01-07T10:30:00"
```

#### Get Receipt
```bash
# By ID
python -m src.cli.main get --id abc-123-def-456

# By serial number
python -m src.cli.main get --serial "RCP-2026-001"
```

#### Search Receipts
```bash
# Search by payer
python -m src.cli.main search --payer "John Doe"

# Search by payee
python -m src.cli.main search --payee "Acme Corp"

# Search by date range
python -m src.cli.main search \
  --from "2026-01-01T00:00:00" \
  --to "2026-01-31T23:59:59"

# Combined filters
python -m src.cli.main search \
  --payer "Alice" \
  --from "2026-01-01T00:00:00"
```

#### Get Recent Receipts
```bash
# Get last 10 receipts
python -m src.cli.main recent

# Get last 20 receipts
python -m src.cli.main recent --limit 20
```

#### Update Receipt
```bash
python -m src.cli.main update \
  --id abc-123-def-456 \
  --description "Updated description"
```

#### Delete Receipt
```bash
# With confirmation prompt
python -m src.cli.main delete --id abc-123-def-456

# Skip confirmation (force)
python -m src.cli.main delete --id abc-123-def-456 --force
```

#### Custom Server URL
```bash
# Override server URL for any command
python -m src.cli.main --server-url http://custom:9000 recent
```

#### Help
```bash
# General help
python -m src.cli.main --help

# Command-specific help
python -m src.cli.main create --help
python -m src.cli.main search --help
```

## Example Session

### 1. Start the MCP Server
```bash
# Terminal 1: Start HTTP server
python app.py
```

### 2. Use SDK in Python
```python
# Terminal 2: Python REPL
from decimal import Decimal
from src.sdk import ReceiptClient

with ReceiptClient() as client:
    # Create receipts
    r1 = client.create_receipt(
        payer_name="Alice",
        payee_name="Bob",
        amount=Decimal("100"),
        currency="ILS"
    )
    print(f"Created: {r1['serial_number']}")
    
    r2 = client.create_receipt(
        payer_name="Charlie",
        payee_name="Diana",
        amount=Decimal("200"),
        currency="USD"
    )
    
    # Search
    all_receipts = client.search_receipts()
    print(f"Total receipts: {len(all_receipts)}")
    
    # Get by serial
    receipt = client.get_by_serial(r1['serial_number'])
    print(f"Found: {receipt['payer_name']} -> {receipt['payee_name']}")
```

### 3. Use CLI
```bash
# Terminal 2: CLI commands
# Create receipt
python -m src.cli.main create \
  --payer "John Doe" \
  --payee "Acme Corp" \
  --amount 150.50 \
  --currency ILS \
  --desc "Monthly subscription"

# Output:
# ✓ Receipt created successfully!
# ============================================================
# Receipt: RCP-2026-003
# ============================================================
# ID:          abc-123-def-456
# Payer:       John Doe
# Payee:       Acme Corp
# Amount:      150.50 ILS
# VAT:         25.59 ILS
# Total:       176.09 ILS
# Description: Monthly subscription
# Created:     2026-01-07T12:00:00Z
# ============================================================

# List recent receipts
python -m src.cli.main recent --limit 5

# Output:
# ℹ Showing 5 most recent receipt(s)
# ========================================================================================================================
# Serial               Payer                Payee                Amount          Total           Date                
# ========================================================================================================================
# RCP-2026-001         Alice                Bob                  100 ILS         117.00 ILS      2026-01-07          
# RCP-2026-002         Charlie              Diana                200 USD         234.00 USD      2026-01-07          
# RCP-2026-003         John Doe             Acme Corp            150.50 ILS      176.09 ILS      2026-01-07          
# ========================================================================================================================
# Total: 3 receipt(s)

# Search receipts
python -m src.cli.main search --payer "Alice"

# Get specific receipt
python -m src.cli.main get --serial "RCP-2026-001"

# Update receipt
python -m src.cli.main update \
  --id abc-123-def-456 \
  --description "Updated: Monthly subscription - January 2026"

# Delete receipt
python -m src.cli.main delete --id abc-123-def-456
# Prompt: Are you sure you want to delete receipt abc-123-def-456? (y/N): y
# ✓ Receipt abc-123-def-456 deleted successfully!
```

### 4. Use Web UI
```bash
# Terminal 3: Start Web UI
python -m src.web.app
```

**Open browser to `http://localhost:8001`**

**Web UI Workflow:**
1. **Home Page** (`/`) - See recent receipts in a table
2. **Create Receipt** (`/create`) - Fill form:
   - Payer: Emma Watson
   - Payee: TechCorp Ltd
   - Amount: 500
   - Currency: EUR
   - Description: Software license
   - Submit → Redirected to details page
3. **Search** (`/search`) - Filter receipts:
   - Enter payer name "Emma"
   - Click Search → Results table
4. **View Details** (`/receipt/{id}`) - Click "View" on any receipt:
   - See transaction info (payer, payee, serial, date)
   - See financial details (amount, VAT, total)
5. **Navigate** - Use navbar to go between Home, Create, Search

## Testing

### Run All Tests
```bash
pytest
```

**Expected:** `197 passed, 1 skipped`

### Run SDK Tests Only
```bash
pytest tests/test_sdk_client.py -v
```

### Run CLI Tests Only
```bash
pytest tests/test_cli.py -v
```

### Run Web UI Tests Only
```bash
pytest tests/test_web_ui.py -v
```

### Test Coverage
```bash
pytest --cov=src.sdk --cov=src.cli --cov=src.web tests/
```

## Architecture Notes

### SDK Design
- **No Hard-Coding**: Server URL from environment or constructor
- **Clean API**: Pythonic methods hide MCP payload formatting
- **Type Safety**: Type hints throughout
- **Error Mapping**: MCP errors mapped to friendly SDK exceptions
- **Resource Management**: Context manager support for proper cleanup
- **Testability**: Easy to mock for testing

### CLI Design
- **User-Friendly**: Clear subcommands and options
- **Safe Defaults**: Confirmation prompts for destructive actions
- **Flexible Input**: Multiple ways to specify parameters
- **Clear Output**: Formatted tables and status messages
- **Error Handling**: Informative error messages with exit codes

### Web UI Design
- **Separate Application**: Runs on different port (8001) from MCP server (8000)
- **Thin Layer**: No business logic - all operations via SDK
- **Server-Rendered**: Jinja2 templates for HTML rendering
- **Responsive**: Clean CSS for all screen sizes
- **RESTful Routes**: Standard HTTP methods (GET for display, POST for actions)
- **Error Handling**: User-friendly error pages and messages
- **SDK Integration**: Uses ReceiptClient internally (no duplication)

### Modularity
- SDK is independent of CLI and Web UI
- CLI and Web UI both use SDK (not direct MCP calls)
- Formatting separated from business logic
- Tests mock external dependencies

## Configuration

### Environment Variables
```bash
# SDK configuration
export MCP_SERVER_URL=http://localhost:8000  # Server URL (default: http://localhost:8000)

# Web UI configuration
export WEB_UI_HOST=127.0.0.1                 # Web UI host (default: 127.0.0.1)
export WEB_UI_PORT=8001                      # Web UI port (default: 8001)

# Server configuration (for running the server)
export DB_URL=sqlite:///receipts.db          # Database URL
export VAT_RATE=0.17                         # VAT rate (17%)
export LOG_LEVEL=INFO                        # Logging level
```

## Future Enhancements (Optional)
- Rich/colorama for colored output
- Progress bars for bulk operations
- Export to CSV/JSON
- Interactive mode (REPL)
- Batch operations
- Configuration file support
- Shell completion scripts
- Async SDK client for better performance
- Web UI enhancements (pagination, charts, bulk delete)

## Files Added/Modified

### New Files
- `src/sdk/__init__.py`
- `src/sdk/client.py`
- `src/sdk/exceptions.py`
- `src/cli/__init__.py`
- `src/cli/main.py`
- `src/cli/formatting.py`
- `src/web/__init__.py`
- `src/web/app.py`
- `src/web/config.py`
- `src/web/routes/__init__.py`
- `src/web/routes/home.py`
- `src/web/routes/create.py`
- `src/web/routes/search.py`
- `src/web/routes/details.py`
- `src/web/templates/base.html`
- `src/web/templates/home.html`
- `src/web/templates/create.html`
- `src/web/templates/search.html`
- `src/web/templates/details.html`
- `src/web/templates/error.html`
- `src/web/static/style.css`
- `tests/test_sdk_client.py`
- `tests/test_cli.py`
- `tests/test_web_ui.py`

### Modified Files
- `requirements.txt` (added `requests`, `jinja2`, `python-multipart`)

## Quality Checklist
✅ No hard-coded configuration  
✅ Clean modular design  
✅ Small, focused files  
✅ No duplicated logic  
✅ OOP with clear interfaces  
✅ Comprehensive unit tests  
✅ Robust error handling  
✅ Type hints everywhere  
✅ Clear documentation  
✅ Deterministic tests (mocked HTTP)  

## Summary
Step 5 successfully implements a complete SDK, CLI, and Web UI layer that:
- Provides a Pythonic interface to the MCP server
- Offers a command-line tool for terminal users
- Delivers a browser-based interface for non-technical users
- Hides raw MCP payload complexity
- Offers clear error messages and user feedback
- Includes comprehensive tests with mocked dependencies
- Maintains architectural quality standards
- Enables easy integration and end-user interaction across multiple interfaces
