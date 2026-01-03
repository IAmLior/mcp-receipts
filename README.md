# Receipt Management System - Steps 1 & 2

A modular, well-tested backend for receipt management with VAT calculation, serial number generation, SQLite persistence, and **MCP (Model Context Protocol) server** exposure.

## Features

### Step 1: Core Backend
- ✅ **Receipt Management**: Create, store, and query receipts
- ✅ **VAT Calculation**: Configurable VAT rate with accurate decimal arithmetic
- ✅ **Serial Number Generation**: Thread-safe, sequential serial numbers (format: `RCP-YYYYMMDD-NNNNNN`)
- ✅ **Data Persistence**: SQLite-based repository with transaction support
- ✅ **Configuration**: Environment-based configuration (no hard-coded values)
- ✅ **Logging**: Structured logging throughout the application
- ✅ **Type Safety**: Full type hints and validation
- ✅ **Comprehensive Tests**: Unit tests with deterministic behavior

### Step 2: MCP Server (NEW!)
- ✅ **MCP Tools**: Expose receipt operations via Model Context Protocol
- ✅ **Tool Registry**: Four tools (receipt.create, receipt.get, receipt.search, receipt.get_by_serial)
- ✅ **JSON Schemas**: Comprehensive input/output schemas for all tools
- ✅ **Error Mapping**: Domain exceptions mapped to MCP error codes
- ✅ **Thin Layer**: MCP layer delegates to existing ReceiptService (no business logic duplication)
- ✅ **Stdio Transport**: JSON-RPC over stdin/stdout for MCP client communication
- ✅ **Full Test Coverage**: Unit and integration tests for all MCP components

## Architecture

```
src/
├── config/          # Configuration loading from environment variables
├── logging/         # Centralized logging setup
├── domain/          # Domain entities (Receipt) and exceptions
├── services/        # Business logic (ReceiptService, VATCalculator)
├── repositories/    # Data access layer (ReceiptRepository interface & SQLite impl)
├── db/              # Database utilities (connection, serial generator, schema)
└── mcp/             # MCP server layer (NEW in Step 2)
    ├── server.py         # MCP server with tool routing
    ├── tools.py          # Tool schema definitions
    ├── handlers.py       # Tool handler implementations
    └── error_mapper.py   # Exception to MCP error mapping

tests/               # Unit tests for all components
mcp_server.py        # Main entry point for MCP server (NEW)
```

### MCP Layer Design Principles

The MCP layer (`src/mcp/`) follows these strict principles:

1. **Thin Layer**: No business logic - all calls delegate to ReceiptService
2. **No Knowledge of Domain Details**: MCP layer doesn't know SQL, VAT rates, or serial generation
3. **Error Mapping**: Converts domain exceptions to MCP-friendly error codes
4. **JSON Serialization**: Converts Receipt entities to JSON-serializable dictionaries
5. **Schema Validation**: Defines clear input/output schemas for all tools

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
```

**Configuration defaults (used if not set in environment):**
- `DB_URL`: `sqlite:///receipts.db`
- `VAT_RATE`: `0.17` (17%)
- `LOG_LEVEL`: `INFO`

## Running the Demo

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

### Option 2: MCP Server (Step 2) - NEW!

Start the MCP server to expose receipt management via Model Context Protocol:

```powershell
python mcp_server.py
```

The server runs in stdio mode, listening for JSON-RPC requests on stdin and writing responses to stdout.

#### MCP Tool Examples

Once the server is running, you can send JSON-RPC requests. Here are example payloads:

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
    "serial_number": "RCP-20260103-000001",
    "payer_name": "Alice Smith",
    "payee_name": "Bob's Services",
    "amount": "250.00",
    "currency": "USD",
    "description": "Consulting services",
    "created_at": "2026-01-03T10:30:00",
    "vat_amount": "42.50",
    "total_amount": "292.50"
  }
}
```

**3. Get Receipt by ID:**
```json
{
  "method": "tools/call",
  "params": {
    "name": "receipt.get",
    "arguments": {
      "receipt_id": "f47ac10b-58cc-4372-a567-0e02b2c3d479"
    }
  }
}
```

**4. Search Receipts:**
```json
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
```

**Response:**
```json
{
  "result": {
    "receipts": [
      {...},
      {...}
    ],
    "count": 2
  }
}
```

**5. Get Receipt by Serial Number:**
```json
{
  "method": "tools/call",
  "params": {
    "name": "receipt.get_by_serial",
    "arguments": {
      "serial_number": "RCP-20260103-000001"
    }
  }
}
```

#### Error Handling

The MCP server maps domain exceptions to appropriate error codes:

| Domain Exception | MCP Error Code | When Used |
|-----------------|----------------|-----------|
| `ValidationError` | `invalid_request` | Invalid input parameters |
| `NotFoundError` | `not_found` | Receipt not found |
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
- **Total: 83 tests** - all passing ✅

## Project Structure Details

### MCP Layer (`src/mcp/`) - NEW in Step 2

- **`MCPServer`**: Main server class
  - Registers tools and routes calls to handlers
  - Supports `tools/list` and `tools/call` methods
  - Runs in stdio mode (JSON-RPC over stdin/stdout)
  - Includes comprehensive error handling

- **`TOOL_SCHEMAS`**: Tool definitions with JSON schemas
  - `receipt.create`: Create receipt with VAT calculation
  - `receipt.get`: Retrieve receipt by UUID
  - `receipt.search`: Search receipts with optional filters
  - `receipt.get_by_serial`: Retrieve receipt by serial number

- **`ToolHandlers`**: Thin handlers that bridge MCP to ReceiptService
  - Parse input parameters (amounts, dates, UUIDs)
  - Call ReceiptService methods
  - Convert Receipt entities to JSON-serializable dicts
  - No business logic (just translation)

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
  - **NEW**: Retrieval methods (get_by_id, get_by_serial, search)
  - Returns fully formed Receipt entities

### Repository Layer (`src/repositories/`)

- **`ReceiptRepository`**: Abstract interface (Protocol)
  - `save(receipt)`: Persist receipt
  - `get_by_id(id)`: Retrieve by UUID
  - `get_by_serial(serial)`: Retrieve by serial number
  - `list(filters)`: Query receipts with optional filters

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

## Testing Strategy

### Step 1: Core Backend Tests

All components have comprehensive unit tests:

- **Config Tests**: Validation, default values, environment variable loading
- **Domain Tests**: Receipt validation, exception hierarchy
- **VAT Calculator Tests**: Calculation accuracy, rounding, edge cases
- **Serial Generator Tests**: Uniqueness, format, sequential behavior
- **Repository Tests**: CRUD operations, filtering, error handling
- **Service Tests**: End-to-end receipt creation with all integrations

### Step 2: MCP Layer Tests (NEW)

All MCP components have full test coverage:

- **Error Mapper Tests**: All domain exceptions mapped correctly to MCP error codes
- **Handler Tests**: All 4 tool handlers tested with:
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

**All tests use:**
- Temporary SQLite databases (cleaned up after tests)
- Fixed timestamps for deterministic behavior
- Mock dependencies where appropriate
- Proper exception assertions
- Isolation (no test dependencies)

## Next Steps (Future)

Steps 1 & 2 provide the core backend and MCP tool exposure. Future steps will add:

- **Step 3**: Transport abstraction (HTTP/stdio/SSE) - make transport pluggable
- **Step 4**: SDK for client integration - Python/TypeScript clients
- **Step 5**: CLI tool for end users - command-line interface

## What's New in Step 2?

### Added Components
- `src/mcp/` - Complete MCP server implementation (4 files)
- `mcp_server.py` - Main entry point for MCP server
- `tests/test_mcp_*.py` - 32 new tests for MCP layer

### Extended Components
- `ReceiptService` - Added `get_by_id()`, `get_by_serial()`, `search()` methods

### Key Achievements
- ✅ MCP server exposes 4 tools via stdio transport
- ✅ All tool calls validated against JSON schemas
- ✅ Domain exceptions cleanly mapped to MCP error codes
- ✅ Zero business logic in MCP layer (thin delegation)
- ✅ 100% test coverage for MCP components
- ✅ Maintains all Step 1 guarantees (no changes to core backend)

## License

Internal project for demonstration purposes.
