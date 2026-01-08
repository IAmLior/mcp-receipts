# Receipt Management System - Steps 1-5

A modular, well-tested backend for receipt management with VAT calculation, serial number generation, SQLite persistence, **full MCP (Model Context Protocol) server** with Tools, Resources, Prompts, **multiple transport layers**, and **SDK + CLI for friendly developer/user experience**.

## Features

### Step 1: Core Backend
- ✅ **Receipt Management**: Create, store, and query receipts
- ✅ **VAT Calculation**: Configurable VAT rate with accurate decimal arithmetic
- ✅ **Serial Number Generation**: Thread-safe, sequential serial numbers (format: `YYYY-NNNNNN`)
- ✅ **Data Persistence**: SQLite-based repository with transaction support
- ✅ **Configuration**: Environment-based configuration (no hard-coded values)
- ✅ **Logging**: Structured logging throughout the application
- ✅ **Type Safety**: Full type hints and validation
- ✅ **Comprehensive Tests**: Unit tests with deterministic behavior

### Step 2: MCP Tools
- ✅ **MCP Tools**: Expose receipt operations via Model Context Protocol
- ✅ **Tool Registry**: Four tools (receipt.create, receipt.get, receipt.search, receipt.get_by_serial)
- ✅ **JSON Schemas**: Comprehensive input/output schemas for all tools
- ✅ **Error Mapping**: Domain exceptions mapped to MCP error codes
- ✅ **Thin Layer**: MCP layer delegates to existing ReceiptService
- ✅ **Stdio Transport**: JSON-RPC over stdin/stdout
- ✅ **Full Test Coverage**: Unit and integration tests

### Step 3: Complete MCP Support
- ✅ **All Three MCP Primitives**: Tools, Resources, and Prompts
- ✅ **Additional Tools**: receipt.update_description, receipt.delete (6 tools total)
- ✅ **Static Resources**: receipts://schema (receipt JSON schema)
- ✅ **Dynamic Resources**: receipts://recent?limit=N, receipts://by-id/{id}
- ✅ **LLM Prompts**: 3 prompt templates for assistant guidance
- ✅ **Read-Only Resources**: Resources never modify state
- ✅ **Clean Separation**: resources.py, prompts.py, extended tools.py

### Step 4: Transport Layer (NEW!)
- ✅ **Transport Abstraction**: Protocol-based transport interface
- ✅ **HTTP Transport**: FastAPI-based REST API with full MCP support
- ✅ **STDIO Transport**: Original JSON-RPC over stdin/stdout
- ✅ **Test Transport**: In-memory transport for testing
- ✅ **Transport Independence**: MCP core has zero knowledge of transport layer
- ✅ **Swappability**: Change transport without touching business logic
- ✅ **Health Endpoints**: HTTP health check and monitoring
- ✅ **Complete Test Coverage**: Transport-specific and integration tests

### Step 5: SDK, CLI, and Web UI (NEW!)
- ✅ **Python SDK**: Clean Pythonic client wrapping MCP HTTP calls
- ✅ **SDK Methods**: create_receipt, get_receipt, search_receipts, get_recent, update_description, delete_receipt
- ✅ **Friendly Exceptions**: Map MCP errors to SDK-specific exceptions
- ✅ **Context Manager**: Resource management with `with` statement
- ✅ **CLI Tool**: Full-featured command-line interface with argparse
- ✅ **CLI Commands**: create, get, search, recent, update, delete subcommands
- ✅ **Pretty Output**: Formatted tables and clear success/error messages
- ✅ **Interactive Features**: Confirmation prompts for destructive operations
- ✅ **Web UI**: Browser-based interface with FastAPI and Jinja2
- ✅ **Web Routes**: Home, create, search, and details pages
- ✅ **Responsive Design**: Clean CSS styling for all screen sizes
- ✅ **Comprehensive Tests**: SDK, CLI, and Web UI all fully tested

## Architecture

### Request Flow Pipeline

The system follows a clean separation of concerns with this request flow:

```
┌─────────────────────────────────────────────────────────────────┐
│                      USER INTERFACES                             │
├─────────────────────────────────────────────────────────────────┤
│  Web UI (HTML forms)  │  CLI (Terminal)  │  SDK (Python code)   │
│    Port 8001          │                   │                      │
└──────────┬────────────┴──────────┬────────┴──────────┬──────────┘
           │                       │                    │
           └───────────────────────┴────────────────────┘
                                   ↓ uses
                        ┌──────────────────────┐
                        │  SDK (ReceiptClient) │
                        │  HTTP Client Layer   │
                        └──────────┬───────────┘
                                   ↓ makes HTTP POST to
                        ┌──────────────────────────┐
                        │  FastAPI MCP Server      │
                        │  http://localhost:8000   │
                        │  (app.py)                │
                        └──────────┬───────────────┘
                                   ↓ uses
                        ┌──────────────────────┐
                        │  MCP Dispatcher      │
                        │  (mcp_core/)         │
                        └──────────┬───────────┘
                                   ↓ calls
                        ┌──────────────────────────────┐
                        │  Business Logic              │
                        │  - MCP Handlers (mcp/)       │
                        │  - Services (services/)      │
                        │  - Repositories (repositories/) │
                        │  - Database (SQLite)         │
                        └──────────────────────────────┘
```

**Key Points:**
- **Web UI** and **CLI** both use the **SDK** (no duplicate HTTP code)
- **SDK** makes HTTP requests to the **MCP Server** (single point of integration)
- **MCP Server** routes through **Dispatcher** to maintain transport independence
- **Business Logic** is completely separate from transport/UI concerns

### Directory Structure

```
src/
├── config/          # Configuration loading from environment variables
├── logging/         # Centralized logging setup
├── domain/          # Domain entities (Receipt) and exceptions
├── services/        # Business logic (ReceiptService, VATCalculator)
├── repositories/    # Data access layer (ReceiptRepository interface & SQLite impl)
├── db/              # Database utilities (connection, serial generator, schema)
├── mcp_core/        # Transport-agnostic MCP dispatcher (Step 4)
│   └── dispatcher.py     # Request routing, tool/resource/prompt handling
├── transport/       # Transport layer implementations (Step 4)
│   ├── base.py          # Transport protocol definition
│   ├── http_fastapi.py  # HTTP transport with FastAPI
│   ├── stdio_transport.py # STDIO JSON-RPC transport
│   └── test_transport.py  # In-memory test transport
├── mcp/             # MCP components (Steps 2 & 3)
│   ├── tools.py          # 6 tool schema definitions
│   ├── handlers.py       # Tool handler implementations
│   ├── resources.py      # Resource manager (static + dynamic)
│   ├── prompts.py        # Prompt templates for LLM guidance
│   └── error_mapper.py   # Exception to MCP error mapping
├── sdk/             # Python SDK client (NEW in Step 5)
│   ├── client.py         # ReceiptClient wrapping HTTP/MCP
│   └── exceptions.py     # SDK-specific exceptions
├── cli/             # Command-line interface (NEW in Step 5)
│   ├── main.py           # CLI entry point with argparse
│   └── formatting.py     # Output formatting utilities
└── web/             # Web UI (NEW in Step 5)
    ├── app.py            # FastAPI application for Web UI
    ├── config.py         # Web UI configuration
    ├── routes/           # Route handlers (home, create, search, details)
    ├── templates/        # Jinja2 HTML templates
    └── static/           # CSS and static assets

tests/               # Unit tests for all components (200+ tests)
app.py               # MCP HTTP server entry point (Step 4)
mcp_server.py        # STDIO server entry point (Steps 2-4)
```

### MCP Layer Design Principles

The MCP layer (`src/mcp/` and `src/mcp_core/`) follows these strict principles:

1. **Thin Layer**: No business logic - all calls delegate to ReceiptService
2. **No Knowledge of Domain Details**: MCP layer doesn't know SQL, VAT rates, or serial generation
3. **Transport Independence**: Core dispatcher has zero knowledge of HTTP, STDIO, or any transport
4. **Error Mapping**: Converts domain exceptions to MCP-friendly error codes
5. **JSON Serialization**: Converts Receipt entities to JSON-serializable dictionaries
6. **Schema Validation**: Defines clear input/output schemas for all tools
7. **Read-Only Resources**: Resources provide data access without state modification
8. **Prompt Guidance**: Prompts help LLMs extract parameters and format responses

## Requirements

- Python 3.11+
- Dependencies listed in `requirements.txt`

## Setup

### Option A: Install as Package (Recommended)

Install the entire project as a Python package with command-line tools:

```powershell
# Install in development mode (editable)
pip install -e .

# Or install normally
pip install .
```

This provides three commands:
- `receipts` - CLI tool for receipt management
- `receipts-server` - Start MCP HTTP server
- `receipts-web` - Start Web UI

See [INSTALLATION.md](INSTALLATION.md) for complete package installation guide.

### Option B: Manual Setup

### 1. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 2. Configure Environment (Optional)

Create a `.env` file in the project root to customize configuration:

```env
# Database URL (defaults to sqlite:///receipts.db)
DB_URL=sqlite:///receipts.db

# VAT rate as decimal (defaults to 0.17 for 17%)
VAT_RATE=0.17

# Log level (defaults to INFO)
LOG_LEVEL=INFO

# HTTP server configuration (Step 4)
HTTP_HOST=127.0.0.1
HTTP_PORT=8000
```

**Configuration defaults (used if not set in environment):**
- `DB_URL`: `sqlite:///receipts.db`
- `VAT_RATE`: `0.17` (17%)
- `LOG_LEVEL`: `INFO`
- `HTTP_HOST`: `127.0.0.1`
- `HTTP_PORT`: `8000`

## Running the Application

### Option 1: Core Backend Demo (Step 1)

Run the demo application to see the core system in action:

```powershell
python main.py
```

This will:
1. Initialize the SQLite database
2. Create two sample receipts with VAT calculation
3. Retrieve receipts by serial number
4. List all receipts in the system

**Expected output:**
```
2026-01-03 12:00:00 - __main__ - INFO - Starting Receipt Management System Demo
2026-01-03 12:00:00 - __main__ - INFO - Database: sqlite:///receipts.db
2026-01-03 12:00:00 - __main__ - INFO - VAT Rate: 0.17
...
Receipt 1 Created:
  Serial: RCP-20260103-000001
  From: Acme Corporation
  To: Consulting Services Ltd
  Amount: 1000.00 USD
  VAT: 170.00 USD
  Total: 1170.00 USD
...
```

### Option 2: HTTP Server (NEW in Step 4)

Start the HTTP server to expose MCP via REST API:

```powershell
python app.py
```

The server will start on `http://127.0.0.1:8000` by default.

**Quick Test:**
```bash
# Health check
curl http://localhost:8000/health

# Create receipt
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

See [STEP4_QUICKREF.md](STEP4_QUICKREF.md) for complete HTTP API documentation.

### Option 3: STDIO Server (Steps 2-4)

Start the MCP server in STDIO mode for JSON-RPC communication:

```powershell
python mcp_server.py
```

The server runs in stdio mode, listening for JSON-RPC requests on stdin and writing responses to stdout.

---

## MCP Primitives

The MCP server now supports **all three MCP primitives**:

### 1. Tools (Write Operations)

Tools perform actions that modify state.

#### Available Tools (6 total):

| Tool | Description |
|------|-------------|
| `receipt.create` | Create receipt with VAT calculation |
| `receipt.get` | Retrieve receipt by UUID |
| `receipt.search` | Search receipts with filters |
| `receipt.get_by_serial` | Retrieve receipt by serial number |
| `receipt.update_description` | Update receipt description |
| `receipt.delete` | Delete receipt by UUID |

#### Tool Examples

**1. List Available Tools:**
```json
{"method": "tools/list"}
```

**Response:**
```json
{
  "tools": [
    {
      "name": "receipt.create",
      "description": "Create a new receipt with automatic VAT calculation and serial number generation",
      "inputSchema": {...}
    },
    ...
  ]
}
```

**2. Create a Receipt:**
```json
{
  "method": "tools/call",
  "params": {
    "name": "receipt.create",
    "arguments": {
      "payer_name": "Alice Smith",
      "payee_name": "Bob's Services",
      "amount": "250.00",
      "currency": "USD",
      "description": "Consulting services"
    }
  }
}
```

**Response:**
```json
{
  "result": {
    "id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "serial_number": "2026-000001",
    "payer_name": "Alice Smith",
    "payee_name": "Bob's Services",
    "amount": "250.00",
    "currency": "USD",
    "description": "Consulting services",
    "created_at": "2026-01-07T10:30:00",
    "vat_amount": "42.50",
    "total_amount": "292.50"
  }
}
```

**3. Update Description (NEW in Step 3):**
```json
{
  "method": "tools/call",
  "params": {
    "name": "receipt.update_description",
    "arguments": {
      "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479",
      "description": "Updated: Web development services"
    }
  }
}
```

**4. Delete Receipt (NEW in Step 3):**
```json
{
  "method": "tools/call",
  "params": {
    "name": "receipt.delete",
    "arguments": {
      "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
    }
  }
}
```

**Response:**
```json
{
  "result": {
    "success": true,
    "message": "Receipt f47ac10b-58cc-4372-a567-0e02b2c3d479 deleted successfully"
  }
}
```

---

### 2. Resources (Read-Only Data Access) - NEW in Step 3

Resources provide **read-only** access to data and metadata. They **never modify state**.

#### Available Resources (3 total):

| Resource URI | Type | Description |
|--------------|------|-------------|
| `receipts://schema` | Static | JSON schema of Receipt fields |
| `receipts://recent?limit=N` | Dynamic | Recent receipts (default: 10) |
| `receipts://by-id/{uuid}` | Dynamic | Specific receipt by ID |

#### Resource Examples

**1. List Available Resources:**
```json
{"method": "resources/list"}
```

**Response:**
```json
{
  "resources": [
    {
      "uri": "receipts://schema",
      "name": "Receipt Schema",
      "description": "JSON schema describing receipt fields and constraints",
      "mimeType": "application/json"
    },
    {
      "uri": "receipts://recent{?limit}",
      "name": "Recent Receipts",
      "description": "Most recently created receipts (default limit: 10)",
      "mimeType": "application/json"
    },
    {
      "uri": "receipts://by-id/{id}",
      "name": "Receipt By ID",
      "description": "Retrieve a specific receipt by UUID",
      "mimeType": "application/json"
    }
  ]
}
```

**2. Get Receipt Schema (Static Resource):**
```json
{
  "method": "resources/read",
  "params": {
    "uri": "receipts://schema"
  }
}
```

**Response:**
```json
{
  "result": {
    "uri": "receipts://schema",
    "mimeType": "application/json",
    "contents": "{\"type\": \"object\", \"title\": \"Receipt\", \"properties\": {...}}"
  }
}
```

**3. Get Recent Receipts (Dynamic Resource):**
```json
{
  "method": "resources/read",
  "params": {
    "uri": "receipts://recent?limit=5"
  }
}
```

**Response:**
```json
{
  "result": {
    "uri": "receipts://recent?limit=5",
    "mimeType": "application/json",
    "contents": "{\"receipts\": [{...}, {...}], \"count\": 5}"
  }
}
```

**4. Get Receipt by ID (Dynamic Resource):**
```json
{
  "method": "resources/read",
  "params": {
    "uri": "receipts://by-id/f47ac10b-58cc-4372-a567-0e02b2c3d479"
  }
}
```

**Response:**
```json
{
  "result": {
    "uri": "receipts://by-id/f47ac10b-58cc-4372-a567-0e02b2c3d479",
    "mimeType": "application/json",
    "contents": "{\"id\": \"f47ac10b...\", \"serial_number\": \"2026-000001\", ...}"
  }
}
```

---

### 3. Prompts (LLM Guidance Templates) - NEW in Step 3

Prompts help LLMs understand how to:
- Extract parameters from user input
- Ask clarifying questions
- Format responses consistently

#### Available Prompts (3 total):

| Prompt Name | Purpose |
|-------------|---------|
| `create_receipt_assistant` | Extract receipt creation parameters |
| `search_receipts_assistant` | Extract search filters, ask clarifying questions |
| `receipt_summary_formatter` | Format receipt data for humans |

#### Prompt Examples

**1. List Available Prompts:**
```json
{"method": "prompts/list"}
```

**Response:**
```json
{
  "prompts": [
    {
      "name": "create_receipt_assistant",
      "description": "Guide LLM to extract receipt creation parameters from user input",
      "arguments": [
        {
          "name": "user_request",
          "description": "The user's natural language request to create a receipt",
          "required": true
        }
      ]
    },
    ...
  ]
}
```

**2. Get Create Receipt Prompt:**
```json
{
  "method": "prompts/get",
  "params": {
    "name": "create_receipt_assistant",
    "arguments": {
      "user_request": "Create receipt from John to Jane for $150"
    }
  }
}
```

**Response:**
```json
{
  "result": {
    "name": "create_receipt_assistant",
    "description": "Extract receipt creation parameters from user request",
    "messages": [
      {
        "role": "system",
        "content": "You are a receipt creation assistant. Your job is to extract structured receipt information from natural language requests.\n\nREQUIRED FIELDS:\n- payer_name: Who is paying...\n..."
      },
      {
        "role": "user",
        "content": "Create receipt from John to Jane for $150"
      }
    ]
  }
}
```

**3. Get Receipt Summary Formatter Prompt:**
```json
{
  "method": "prompts/get",
  "params": {
    "name": "receipt_summary_formatter",
    "arguments": {
      "receipt_data": "{\"serial_number\": \"2026-000001\", \"amount\": \"100.00\"}",
      "format_style": "detailed"
    }
  }
}
```

The prompt provides detailed instructions for formatting receipt data in three styles:
- **detailed**: Full information with labels
- **brief**: Compact one-line summary
- **table**: Markdown table format

---

## Using Prompts + Tools Together

Prompts and tools work together to create intelligent assistants:

**Workflow Example:**

1. **User says**: "Create receipt from Alice to Bob for $200"

2. **LLM uses prompt**: `create_receipt_assistant` with the user request

3. **Prompt guides LLM** to extract:
   - payer_name: "Alice"
   - payee_name: "Bob"
   - amount: "200.00"
   - currency: Ask user (not specified)

4. **LLM asks**: "What currency? (USD, EUR, ILS, etc.)"

5. **User says**: "USD"

6. **LLM calls tool**: `receipt.create` with extracted parameters

7. **Tool returns**: Receipt with ID and serial number

8. **LLM uses prompt**: `receipt_summary_formatter` with receipt data

9. **LLM responds**: Formatted receipt summary to user

---

#### Error Handling

The MCP server maps domain exceptions to appropriate error codes for **all** primitives (tools, resources, prompts):

| Domain Exception | MCP Error Code | When Used |
|-----------------|----------------|-----------|
| `ValidationError` | `invalid_request` | Invalid input parameters, malformed URIs |
| `NotFoundError` | `not_found` | Receipt not found, resource not found |
| `ConflictError` | `conflict` | Duplicate serial/ID |
| `StorageError` | `internal_error` | Database errors |

**Example error response:**
```json
{
  "error": {
    "code": "not_found",
    "message": "Receipt with ID f47ac10b-58cc-4372-a567-0e02b2c3d479 not found"
  }
}
```

---

## Running Tests

Run all tests with pytest:

```powershell
pytest
```

Run with verbose output:

```powershell
pytest -v
```

Run specific test file:

```powershell
pytest tests/test_receipt_service.py
```

Run only MCP tests:

```powershell
pytest tests/ -k "test_mcp"
```

Run with coverage:

```powershell
pytest --cov=src tests/
```

**Test Coverage:**
- Step 1: 51 tests (domain, services, repositories, config)
- Step 2: 32 tests (MCP handlers, error mapper, server integration)
- Step 3: 29 tests (resources, prompts, new tools)
- **Total: 112 tests** - all passing ✅

## Project Structure Details

### MCP Layer (`src/mcp/`) - Steps 2 & 3

- **`MCPServer`**: Main server class
  - Registers tools, resources, and prompts
  - Supports all MCP methods: `tools/*`, `resources/*`, `prompts/*`
  - Runs in stdio mode (JSON-RPC over stdin/stdout)
  - Comprehensive error handling

- **`TOOL_SCHEMAS`**: 6 tool definitions with JSON schemas
  - `receipt.create`: Create receipt with VAT calculation
  - `receipt.get`: Retrieve receipt by UUID
  - `receipt.search`: Search receipts with optional filters
  - `receipt.get_by_serial`: Retrieve receipt by serial number
  - `receipt.update_description`: Update receipt description (Step 3)
  - `receipt.delete`: Delete receipt (Step 3)

- **`ToolHandlers`**: Thin handlers that bridge MCP to ReceiptService
  - Parse input parameters (amounts, dates, UUIDs)
  - Call ReceiptService methods
  - Convert Receipt entities to JSON-serializable dicts
  - No business logic (just translation)

- **`ResourceManager`** (NEW in Step 3): Manages read-only data resources
  - Static resource: `receipts://schema` (JSON schema)
  - Dynamic resources: `receipts://recent`, `receipts://by-id/{id}`
  - Validates URIs and parameters
  - Never modifies state

- **`PromptManager`** (NEW in Step 3): Provides LLM guidance templates
  - `create_receipt_assistant`: Extract creation parameters
  - `search_receipts_assistant`: Build search queries
  - `receipt_summary_formatter`: Format output
  - Fills templates with user arguments

- **`ErrorMapper`**: Exception to MCP error code mapping
  - ValidationError → `invalid_request`
  - NotFoundError → `not_found`
  - ConflictError → `conflict`
  - StorageError → `internal_error`

### Domain Layer (`src/domain/`)

- **`Receipt`**: Immutable dataclass with validation
  - Fields: id, serial_number, payer_name, payee_name, amount, currency, description, created_at, vat_amount, total_amount
  - Validates: non-empty names, positive amounts, non-empty currency

- **Exceptions**:
  - `ValidationError`: Entity validation failures
  - `NotFoundError`: Entity not found in repository
  - `StorageError`: Database operation failures
  - `ConflictError`: Resource conflicts (duplicate ID/serial)

### Services Layer (`src/services/`)

- **`VATCalculator`**: Calculates VAT and total amounts
  - Configurable VAT rate
  - Proper decimal rounding (2 decimal places)

- **`ReceiptService`**: Core business logic
  - Creates receipts with serial generation
  - Computes VAT and total
  - Persists to repository
  - Retrieval methods (get_by_id, get_by_serial, search)
  - **NEW in Step 3**: update_description, delete
  - Returns fully formed Receipt entities

### Repository Layer (`src/repositories/`)

- **`ReceiptRepository`**: Abstract interface (Protocol)
  - `save(receipt)`: Persist receipt
  - `get_by_id(id)`: Retrieve by UUID
  - `get_by_serial(serial)`: Retrieve by serial number
  - `list(filters)`: Query receipts with optional filters
  - **NEW in Step 3**: `update(receipt)`, `delete(id)`

- **`SQLiteReceiptRepository`**: SQLite implementation
  - Transaction support for data integrity
  - Safe parameter binding (no SQL injection)
  - Proper error handling with domain exceptions

### Database Layer (`src/db/`)

- **`SerialNumberGenerator`**: Thread-safe serial generation
  - Format: `RCP-YYYYMMDD-NNNNNN`
  - Uses database counter with row-level locking
  - No duplicates even under concurrent access

- **`init_database()`**: Schema initialization
  - Creates `receipts` table with indexes
  - Creates `counters` table for serial generation
  - Idempotent (safe to run multiple times)

## Key Design Decisions

### Step 1 (Core Backend)

1. **No Hard-Coded Configuration**: All configuration via environment variables or explicit defaults in config module

2. **Decimal Arithmetic**: Uses `Decimal` for currency to avoid floating-point precision issues

3. **Immutable Receipts**: Receipts are frozen dataclasses (cannot be modified after creation)

4. **Transaction Safety**: All database writes use transactions with proper rollback on errors

5. **Domain Exceptions**: Business logic raises domain-specific exceptions, not raw database errors

6. **Deterministic Tests**: Tests use fixed timestamps and temporary databases for reproducibility

7. **Small Files**: Each module focused on single responsibility (~50-150 LOC)

### Step 2 (MCP Server)

1. **Thin MCP Layer**: Zero business logic in MCP layer - pure translation/routing

2. **Reuse Existing Services**: All operations delegate to ReceiptService (no duplication)

3. **Clear Error Mapping**: Domain exceptions cleanly mapped to MCP error codes

4. **JSON Schemas**: Comprehensive schemas for input validation and documentation

5. **Stdio Transport**: Standard JSON-RPC over stdin/stdout for MCP client compatibility

6. **Stateless Handlers**: Each tool call is independent (no shared state)

7. **Type Conversions**: Clean separation between domain types (Decimal, UUID, datetime) and JSON-serializable types (strings)

### Step 3 (Full MCP Support)

1. **All Three Primitives**: Implemented Tools, Resources, and Prompts

2. **Read-Only Resources**: Resources never modify state, purely for data access

3. **Static + Dynamic Resources**: Schema is static, recent/by-id are dynamic based on DB state

4. **LLM-Friendly Prompts**: Templates guide LLMs on parameter extraction and formatting

5. **Extended Repository**: Added update and delete methods to support new tools

6. **Clean Separation**: resources.py and prompts.py are independent modules

7. **URI-Based Access**: Resources use URI scheme (receipts://) for clean namespacing

## HTTP API Endpoints (NEW in Step 4)

The HTTP transport provides REST-like endpoints for all MCP operations:

### Health & Monitoring

```bash
GET /health
```

Returns server health status.

### Tools

```bash
POST /tools/list        # List all tools
POST /tools/call        # Execute a tool
```

**Example - Create Receipt:**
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

### Resources

```bash
POST /resources/list    # List all resources
POST /resources/read    # Read a resource
```

**Example - Get Recent Receipts:**
```bash
curl -X POST http://localhost:8000/resources/read \
  -H "Content-Type: application/json" \
  -d '{"uri": "receipts://recent?limit=5"}'
```

### Prompts

```bash
POST /prompts/list      # List all prompts
POST /prompts/get       # Get a prompt with arguments
```

**Example - Get Prompt:**
```bash
curl -X POST http://localhost:8000/prompts/get \
  -H "Content-Type: application/json" \
  -d '{
    "name": "create_receipt_assistant",
    "arguments": {
      "user_request": "Create a receipt from Alice to Bob for $100"
    }
  }'
```

See [STEP4_QUICKREF.md](STEP4_QUICKREF.md) for complete HTTP API documentation with PowerShell examples.

## Testing Strategy

### Step 1: Core Backend Tests

All components have comprehensive unit tests:

- **Config Tests**: Validation, default values, environment variable loading
- **Domain Tests**: Receipt validation, exception hierarchy
- **VAT Calculator Tests**: Calculation accuracy, rounding, edge cases
- **Serial Generator Tests**: Uniqueness, format, sequential behavior
- **Repository Tests**: CRUD operations, filtering, error handling
- **Service Tests**: End-to-end receipt creation with all integrations

### Step 2: MCP Layer Tests

All MCP components have full test coverage:

- **Error Mapper Tests**: All domain exceptions mapped correctly to MCP error codes
- **Handler Tests**: All tool handlers tested with:
  - Success cases (valid inputs)
  - Validation failures (invalid amounts, dates, UUIDs)
  - Not found scenarios
  - Empty results
  - Edge cases (null descriptions, multiple results)
- **Server Integration Tests**: End-to-end tool call routing with:
  - Tool listing
  - Successful tool calls
  - Error propagation
  - Invalid tool names
  - Unknown methods

### Step 3: Resources & Prompts Tests

All new components have comprehensive test coverage:

- **Resource Tests**: All 3 resources tested with:
  - Static resource (schema) retrieval
  - Dynamic resources (recent, by-id)
  - URI validation and parsing
  - Query parameter handling (limit validation)
  - Error cases (not found, invalid UUID, invalid scheme)
- **Prompt Tests**: All 3 prompts tested with:
  - Prompt listing
  - Template retrieval with arguments
  - Required argument validation
  - Content quality (includes rules, examples, formatting)
  - Metadata accuracy (argument specifications)
- **Handler Tests**: New tools (update_description, delete) tested with:
  - Success cases
  - Validation failures
  - Not found scenarios

### Step 4: Transport Layer Tests (NEW)

All transport components have comprehensive test coverage:

- **MCP Core Dispatcher Tests**: Transport-agnostic dispatcher tested with:
  - All request types (tools, resources, prompts)
  - Success and error scenarios
  - Invalid requests and missing parameters
  - Complete isolation from transport details
- **HTTP Transport Tests**: FastAPI transport tested with:
  - All endpoints (health, tools, resources, prompts)
  - Request/response validation
  - Error handling
  - TestClient integration tests
- **Test Transport Tests**: In-memory transport tested with:
  - Request/response capture
  - History management
  - Transport swappability proof

**Test Results**: **145 passed, 1 skipped** (all transport tests passing)

**All tests use:**
- Temporary SQLite databases (cleaned up after tests)
- Fixed timestamps for deterministic behavior
- Mock dependencies where appropriate
- Proper exception assertions
- Isolation (no test dependencies)
- FastAPI TestClient for HTTP transport testing

## Next Steps (Future)

Steps 1-5 provide the complete system with:
- Core backend with VAT and serial generation
- Full MCP support (Tools, Resources, Prompts)
- Multiple transport layers (HTTP, STDIO, Test)
- SDK for programmatic access
- CLI for end-user interaction

Future enhancements could include:
- Web UI dashboard
- Async SDK client
- Export/import features (CSV, JSON, PDF)
- Multi-currency conversion
- Receipt templates
- Batch operations
- Email notifications
- REST API documentation (OpenAPI/Swagger)

---

## SDK and CLI Usage (NEW in Step 5)

### Python SDK

The SDK provides a clean Pythonic interface to the Receipt Management System.

#### Installation

```powershell
pip install -r requirements.txt
```

#### Basic Usage

```python
from decimal import Decimal
from src.sdk import ReceiptClient

# Create client (uses MCP_SERVER_URL env or http://localhost:8000)
client = ReceiptClient()

# Create a receipt
receipt = client.create_receipt(
    payer_name="John Doe",
    payee_name="Acme Corp",
    amount=Decimal("100.00"),
    currency="ILS",
    description="Consulting services"
)
print(f"Created: {receipt['serial_number']}")

# Get receipt by ID
receipt = client.get_receipt(receipt["id"])

# Get by serial number
receipt = client.get_by_serial("RCP-2026-001")

# Search receipts
receipts = client.search_receipts(
    payer_name="John Doe",
    start_date=datetime(2026, 1, 1)
)

# Get recent receipts
recent = client.get_recent(limit=10)

# Update description
updated = client.update_description(
    receipt_id=receipt["id"],
    description="Updated description"
)

# Delete receipt
success = client.delete_receipt(receipt["id"])

# Close connection
client.close()
```

#### Context Manager

```python
with ReceiptClient() as client:
    receipt = client.create_receipt(...)
    # Connection automatically closed
```

#### Error Handling

```python
from src.sdk.exceptions import NotFoundError, ValidationError, ConnectionError

try:
    receipt = client.get_receipt("nonexistent-id")
except NotFoundError:
    print("Receipt not found")
except ValidationError as e:
    print(f"Invalid input: {e}")
except ConnectionError:
    print("Cannot connect to server")
```

### Command-Line Interface

The CLI provides an easy-to-use interface for all receipt operations.

#### Create Receipt

```powershell
python -m src.cli.main create `
  --payer "John Doe" `
  --payee "Acme Corp" `
  --amount 100 `
  --currency ILS `
  --desc "Consulting services"
```

**Output:**
```
✓ Receipt created successfully!
============================================================
Receipt: RCP-2026-001
============================================================
ID:          abc-123-def-456
Payer:       John Doe
Payee:       Acme Corp
Amount:      100.00 ILS
VAT:         17.00 ILS
Total:       117.00 ILS
Description: Consulting services
Created:     2026-01-07T12:00:00Z
============================================================
```

#### Get Receipt

```powershell
# By ID
python -m src.cli.main get --id abc-123-def-456

# By serial number
python -m src.cli.main get --serial "RCP-2026-001"
```

#### Search Receipts

```powershell
# By payer
python -m src.cli.main search --payer "John Doe"

# By date range
python -m src.cli.main search `
  --from "2026-01-01T00:00:00" `
  --to "2026-01-31T23:59:59"

# Combined filters
python -m src.cli.main search --payer "Alice" --from "2026-01-01T00:00:00"
```

**Output:**
```
========================================================================================================================
Serial               Payer                Payee                Amount          Total           Date                
========================================================================================================================
RCP-2026-001         Alice                Bob                  100 ILS         117.00 ILS      2026-01-07          
RCP-2026-002         Alice                Charlie              200 ILS         234.00 ILS      2026-01-08          
========================================================================================================================
Total: 2 receipt(s)
```

#### Recent Receipts

```powershell
python -m src.cli.main recent --limit 10
```

#### Update Receipt

```powershell
python -m src.cli.main update `
  --id abc-123-def-456 `
  --description "Updated description"
```

#### Delete Receipt

```powershell
# With confirmation prompt
python -m src.cli.main delete --id abc-123-def-456

# Skip confirmation
python -m src.cli.main delete --id abc-123-def-456 --force
```

#### Custom Server URL

```powershell
python -m src.cli.main --server-url http://custom:9000 recent
```

#### Help

```powershell
# General help
python -m src.cli.main --help

# Command-specific help
python -m src.cli.main create --help
```

### Complete Example Session

**1. Start the HTTP Server:**
```powershell
# Terminal 1
python app.py
```

**2. Use the CLI:**
```powershell
# Terminal 2
# Create a receipt
python -m src.cli.main create `
  --payer "Alice" --payee "Bob" `
  --amount 150 --currency ILS

# List recent receipts
python -m src.cli.main recent

# Search by payer
python -m src.cli.main search --payer "Alice"

# Get by serial
python -m src.cli.main get --serial "RCP-2026-001"
```

**3. Use the SDK:**
```python
# Python REPL
from decimal import Decimal
from src.sdk import ReceiptClient

with ReceiptClient() as client:
    # Create
    r = client.create_receipt(
        payer_name="Charlie",
        payee_name="Diana",
        amount=Decimal("200"),
        currency="USD"
    )
    
    # Search
    all_receipts = client.search_receipts()
    print(f"Total: {len(all_receipts)} receipts")
```

See [STEP5_COMPLETE.md](STEP5_COMPLETE.md) for comprehensive SDK and CLI documentation.

---

## Web UI (NEW in Step 5)

The Web UI provides a browser-based interface for managing receipts.

### Running the Web UI

**1. Start the MCP Server:**
```powershell
# Terminal 1 - Start backend server
python app.py
```

**2. Start the Web UI:**
```powershell
# Terminal 2 - Start Web UI
python -m src.web.app
```

The Web UI will be available at `http://localhost:8001`

### Screenshots

**Home Page - Recent Receipts**

![Home Page](docs/screenshots/home-page.png)

The home page displays recent receipts in a clean table format with serial numbers, payer/payee information, amounts with VAT, and action buttons.

**Create Receipt Form**

![Create Receipt](docs/screenshots/create-receipt.png)

Simple form interface to create new receipts with fields for payer name, payee name, amount, currency selection, optional description, and date.

**Receipt Details**

![Receipt Details](docs/screenshots/receipt-details.png)

Detailed view showing complete transaction information including Receipt ID, serial number, payer/payee details, timestamps, and financial breakdown with base amount, VAT calculation, and total.

### Web UI Features

- **Home Page** (`/`) - View recent receipts in a table
- **Create Receipt** (`/create`) - Form to create new receipts
- **Search Receipts** (`/search`) - Filter receipts by payer, payee, or date range
- **Receipt Details** (`/receipt/{id}`) - View full receipt details with VAT breakdown

### Configuration

Set environment variables to customize the Web UI:

```env
# Web UI server configuration
WEB_UI_HOST=127.0.0.1
WEB_UI_PORT=8001

# MCP server URL (where SDK connects)
MCP_SERVER_URL=http://localhost:8000
```

### Architecture

```
Browser → Web UI (FastAPI on :8001)
              ↓ (uses SDK)
          MCP Server (FastAPI on :8000)
              ↓
          Business Logic
```

**Key Design Principles:**
- Web UI is a thin presentation layer
- All business logic goes through SDK → MCP Server
- No direct database access or VAT calculations in Web UI
- Server-rendered HTML with Jinja2 templates
- Minimal CSS for clean, responsive design

### Demo Workflow

**1. Open Home Page:**
Visit `http://localhost:8001` to see recent receipts

**2. Create a Receipt:**
- Click "Create Receipt" or go to `/create`
- Fill in the form:
  - Payer: Alice
  - Payee: Bob's Services
  - Amount: 150
  - Currency: ILS
  - Description: Consulting
- Submit → Redirected to receipt details

**3. Search Receipts:**
- Click "Search" or go to `/search`
- Enter payer name "Alice"
- Click Search to see filtered results

**4. View Details:**
- Click "View" on any receipt
- See transaction details and financial breakdown with VAT

### Testing the Web UI

```powershell
# Run Web UI tests
pytest tests/test_web_ui.py -v

# Run all tests including Web UI
pytest -v
```

**Example Test:**
```python
from fastapi.testclient import TestClient
from src.web.app import app

def test_home_page():
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert b"Recent Receipts" in response.content
```

---

## What's New in Step 5?

### Added Components
- `src/sdk/client.py` - ReceiptClient with clean Pythonic API
- `src/sdk/exceptions.py` - SDK-specific exceptions (ConnectionError, NotFoundError, etc.)
- `src/cli/main.py` - Full CLI with argparse (create, get, search, recent, update, delete)
- `src/cli/formatting.py` - Pretty output formatting (tables, success/error messages)
- `src/web/app.py` - FastAPI Web UI application
- `src/web/config.py` - Web UI configuration
- `src/web/routes/` - Route handlers (home, create, search, details)
- `src/web/templates/` - Jinja2 HTML templates
- `src/web/static/style.css` - Minimal CSS styling
- `tests/test_sdk_client.py` - 28 tests for SDK functionality
- `tests/test_cli.py` - 23 tests for CLI commands
- `tests/test_web_ui.py` - 13 tests for Web UI routes

### Key Features

**SDK:**
- Wraps MCP HTTP calls in friendly Python methods
- Automatic error mapping from MCP to SDK exceptions
- Context manager support for resource cleanup
- Type hints and documentation throughout
- Configuration via environment or constructor

**CLI:**
- All receipt operations accessible via command line
- Formatted table output for lists
- Pretty-printed single receipt view
- Confirmation prompts for destructive operations
- Clear error messages with helpful hints
- Exit codes (0=success, 1=error, 130=cancelled)

**Web UI:**
- Browser-based interface for managing receipts
- Server-rendered HTML with Jinja2 templates
- Responsive design with clean, minimal CSS
- Four main pages: Home, Create, Search, Details
- Uses SDK to call MCP server (no business logic duplication)
- Runs on separate port (8001) from MCP server (8000)

### Design Principles

- **Thin UI Layer**: Both CLI and Web UI are presentation layers only
- **SDK Reuse**: All operations go through the SDK → MCP → Business Logic
- **No Duplication**: No VAT calculation, SQL queries, or business logic in UIs
- **Clean Separation**: Each UI type runs independently, consuming same SDK
- **Testability**: All UIs tested with mocked HTTP responses

### Benefits
- **Developer Experience**: SDK hides MCP protocol details
- **User Experience**: CLI provides friendly interface
- **Integration**: Easy to integrate into other Python projects
- **Testing**: Both SDK and CLI fully tested with mocked HTTP
- **Documentation**: Comprehensive usage examples

---

## What's New in Step 3?

### Added Components
- `src/mcp/resources.py` - ResourceManager for static + dynamic resources (3 resources)
- `src/mcp/prompts.py` - PromptManager for LLM guidance templates (3 prompts)
- `tests/test_mcp_resources.py` - 11 tests for resource functionality
- `tests/test_mcp_prompts.py` - 11 tests for prompt functionality
- Extended `tests/test_mcp_handlers.py` - 7 new tests for update/delete tools

### Extended Components
- `ReceiptService` - Added `update_description()`, `delete()` methods
- `ReceiptRepository` - Added `update()`, `delete()` abstract methods
- `SQLiteReceiptRepository` - Implemented `update()`, `delete()` with proper error handling
- `TOOL_SCHEMAS` - Added `receipt.update_description`, `receipt.delete` schemas
- `ToolHandlers` - Added `handle_update_description()`, `handle_delete()` handlers
- `MCPServer` - Added resource and prompt endpoints alongside tools

### Key Achievements
- ✅ **All Three MCP Primitives**: Tools, Resources, and Prompts fully implemented
- ✅ 6 tools total (4 from Step 2 + 2 new)
- ✅ 3 resources (1 static + 2 dynamic)
- ✅ 3 prompts for LLM assistant guidance
- ✅ Read-only guarantee for resources (never modify state)
- ✅ 29 new tests (112 total tests - all passing)
- ✅ Comprehensive examples in README
- ✅ Maintains all Step 1 & 2 guarantees

### Benefits of Full MCP Support

**Tools** enable LLMs to:
- Create, update, and delete receipts
- Query receipts by ID, serial, or search filters

**Resources** enable LLMs to:
- Access receipt schema for validation
- Browse recent receipts without triggering tools
- Retrieve specific receipts read-only

**Prompts** enable LLMs to:
- Extract structured data from natural language
- Ask clarifying questions when info is missing
- Format responses consistently for users

Together, these primitives create a complete, intelligent receipt management assistant!

## License

Internal project for demonstration purposes.
