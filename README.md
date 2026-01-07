# Receipt Management System - Steps 1-4

A modular, well-tested backend for receipt management with VAT calculation, serial number generation, SQLite persistence, and **full MCP (Model Context Protocol) server** with Tools, Resources, Prompts, and **multiple transport layers**.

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

## Architecture

```
src/
├── config/          # Configuration loading from environment variables
├── logging/         # Centralized logging setup
├── domain/          # Domain entities (Receipt) and exceptions
├── services/        # Business logic (ReceiptService, VATCalculator)
├── repositories/    # Data access layer (ReceiptRepository interface & SQLite impl)
├── db/              # Database utilities (connection, serial generator, schema)
├── mcp_core/        # Transport-agnostic MCP dispatcher (NEW in Step 4)
│   └── dispatcher.py     # Request routing, tool/resource/prompt handling
├── transport/       # Transport layer implementations (NEW in Step 4)
│   ├── base.py          # Transport protocol definition
│   ├── http_fastapi.py  # HTTP transport with FastAPI
│   ├── stdio_transport.py # STDIO JSON-RPC transport
│   └── test_transport.py  # In-memory test transport
└── mcp/             # MCP components (from Steps 2 & 3)
    ├── tools.py          # 6 tool schema definitions
    ├── handlers.py       # Tool handler implementations
    ├── resources.py      # Resource manager (static + dynamic)
    ├── prompts.py        # Prompt templates for LLM guidance
    └── error_mapper.py   # Exception to MCP error mapping

tests/               # Unit tests for all components (145 tests)
app.py               # HTTP server entry point (NEW in Step 4)
mcp_server.py        # STDIO server entry point (updated for Step 4)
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

Steps 1-4 provide the complete core backend with full MCP support (Tools, Resources, Prompts) and multiple transport layers. Future steps will add:

- **Step 4**: Transport abstraction (HTTP/stdio/SSE) - make transport pluggable
- **Step 5**: SDK for client integration - Python/TypeScript clients + CLI tool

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
