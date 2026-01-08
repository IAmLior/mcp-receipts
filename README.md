# Receipt Management System - Steps 1-5

A modular, well-tested backend for receipt management with VAT calculation, serial number generation, SQLite persistence, **full MCP (Model Context Protocol) server** with Tools, Resources, Prompts, **multiple transport layers**, and **SDK + CLI for friendly developer/user experience**.

## Table of Contents

- [Quick Start](#quick-start)
- [Features](#features)
- [Architecture](#architecture)
- [Project Highlights](#project-highlights)
- [Requirements](#requirements)
- [Setup & Installation](#setup)
  - [Option A: Install as Package](#option-a-install-as-package-recommended)
  - [Option B: Install from Wheel](#option-b-install-from-wheel)
  - [Option C: Development Installation](#option-c-development-installation)
  - [Option D: Manual Setup](#option-d-manual-setup)
- [Running the Application](#running-the-application)
- [MCP Primitives](#mcp-primitives)
  - [Tools (Write Operations)](#1-tools-write-operations)
  - [Resources (Read-Only)](#2-resources-read-only-data-access---new-in-step-3)
  - [Prompts (LLM Guidance)](#3-prompts-llm-guidance-templates---new-in-step-3)
- [HTTP API Endpoints](#http-api-endpoints-new-in-step-4)
- [Testing](#running-tests)
- [SDK and CLI Usage](#sdk-and-cli-usage-new-in-step-5)
- [Quick Reference Guide](#quick-reference-guide)
- [Package Distribution](#package-distribution)
- [Distribution Options](#distribution-options)
- [Complete Usage Examples](#complete-usage-examples)
- [Architecture Guarantees](#architecture-guarantees)
- [Development Workflow](#development-workflow)
- [Web UI](#web-ui-new-in-step-5)
- [What's New](#whats-new-in-step-2)
  - [Step 2: MCP Tools](#whats-new-in-step-2)
  - [Step 3: Resources & Prompts](#whats-new-in-step-3)
  - [Step 4: Transport Layer](#whats-new-in-step-4)
  - [Step 5: SDK, CLI & Web UI](#whats-new-in-step-5)
- [Implementation Details](#implementation-details--architecture-deep-dive)
- [Performance Considerations](#performance-considerations)
- [Security Considerations](#security-considerations)
- [Deployment Guide](#deployment-guide)
- [Troubleshooting](#troubleshooting)
- [Documentation Reference](#documentation-reference)
- [Project Statistics](#project-statistics)
- [Summary](#summary)
- [License](#license)

---

## Quick Start

**Get started in 3 steps:**

```powershell
# 1. Install package
pip install -e .

# 2. Start MCP HTTP server
receipts-server

# 3. In another terminal, create a receipt
receipts create --payer "Alice" --payee "Bob" --amount 100 --currency ILS
```

**Or try the Web UI:**
```powershell
# Terminal 1: Start server
receipts-server

# Terminal 2: Start Web UI
receipts-web

# Open browser to http://localhost:8001
```

---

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

### Simplified Request Flow

For a clearer view of the data flow:

```
Web UI (HTML forms)
    ↓ uses
SDK (ReceiptClient) 
    ↓ makes HTTP POST requests to
FastAPI MCP Server (http://localhost:8000)
    ↓ uses
MCP Dispatcher
    ↓ calls
Business Logic (Services, Repositories, DB)
```

This architecture ensures:
- **Single Integration Point**: All UIs use the SDK, which talks to the MCP server
- **Transport Independence**: Business logic doesn't know about HTTP, HTML, or CLI
- **No Duplication**: VAT calculations, SQL queries, and business rules exist only once
- **Testability**: Each layer can be tested independently with mocks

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

---

## Project Highlights

### What Makes This Project Special?

**1. Educational Architecture Evolution**
- Demonstrates incremental software development through 5 clear steps
- Each step builds on the previous with zero regression
- Git worktrees allow side-by-side comparison of implementations
- Perfect for learning MCP, clean architecture, and Python best practices

**2. Production-Ready Quality**
- 200+ passing unit tests with 100% deterministic behavior
- Type hints throughout for IDE support and type safety
- Transaction-safe database operations with proper rollback
- Comprehensive error handling at every boundary
- No hard-coded configuration - all environment-based

**3. Complete MCP Implementation**
- **All three MCP primitives** implemented: Tools, Resources, Prompts
- Multiple transport layers (HTTP, STDIO, Test) with zero coupling
- LLM-friendly prompt templates for natural language interaction
- Read-only resources separated from state-modifying tools

**4. Developer Experience**
- Python SDK hides protocol complexity behind clean API
- CLI tool with interactive confirmations and pretty output
- Web UI for non-technical users
- One-command installation with entry points
- Comprehensive documentation with real examples

**5. Clean Architecture**
- Thin layers: MCP/Transport/UI have zero business logic
- Protocol-based abstractions enable swappability
- Single source of truth for all business rules
- No code duplication across UIs (all use SDK)
- Small, focused files averaging 100-150 LOC

**6. Package Distribution**
- Proper Python package with `pyproject.toml`
- Installable via pip with command-line entry points
- Includes static assets (templates, CSS) in distribution
- Ready for PyPI or private repo deployment

### Use Cases

- **Learning**: Study MCP protocol implementation patterns
- **Template**: Bootstrap new MCP server projects
- **Integration**: Embed receipt management in larger systems via SDK
- **Production**: Deploy as standalone receipt management service
- **Research**: Experiment with LLM-driven financial applications

---

## Requirements

- Python 3.9+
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

After installation, three commands are available globally:

#### 1. `receipts` - CLI Tool
Command-line interface for receipt management:
```bash
# Create a receipt
receipts create --payer "Alice" --payee "Bob" --amount 100 --currency ILS

# View recent receipts
receipts recent --limit 10

# Search receipts
receipts search --payer "Alice"

# Get receipt by ID or serial
receipts get --id <uuid>
receipts get --serial "RCP-20260103-000001"

# Update description
receipts update --id <uuid> --description "New description"

# Delete receipt (with confirmation)
receipts delete --id <uuid>

# Get help
receipts --help
```

#### 2. `receipts-server` - MCP HTTP Server
Starts the MCP server on `http://localhost:8000`:
```bash
receipts-server

# Custom configuration via environment
export HTTP_HOST=0.0.0.0
export HTTP_PORT=9000
receipts-server
```

#### 3. `receipts-web` - Web UI
Starts the Web UI on `http://localhost:8001`:
```bash
receipts-web

# Custom configuration via environment
export WEB_UI_HOST=0.0.0.0
export WEB_UI_PORT=8080
receipts-web
```

#### Using as a Python Library
```python
from decimal import Decimal
from src.sdk import ReceiptClient

# Use the SDK in your code
with ReceiptClient() as client:
    receipt = client.create_receipt(
        payer_name="John Doe",
        payee_name="Acme Corp",
        amount=Decimal("100.00"),
        currency="ILS"
    )
    print(f"Created: {receipt['serial_number']}")
```

### Option B: Install from Wheel

Build and install the distribution package:

```powershell
# Install build tool
pip install build

# Build the package
python -m build

# Install the wheel file
pip install dist/mcp_receipts-1.0.0-py3-none-any.whl
```

**Distribution files created:**
- `dist/mcp_receipts-1.0.0.tar.gz` - Source distribution
- `dist/mcp_receipts-1.0.0-py3-none-any.whl` - Wheel distribution

### Option C: Development Installation

For development with tests:

```powershell
# Install with dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=src tests/

# Run specific test suite
pytest tests/test_sdk_client.py -v
```

### Option D: Manual Setup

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
    "serial_number": "RCP-20260103-000001",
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
    "contents": "{\"id\": \"f47ac10b...\", \"serial_number\": \"RCP-20260103-000001\", ...}"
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
      "receipt_data": "{\"serial_number\": \"RCP-20260103-000001\", \"amount\": \"100.00\"}",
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
  - Format: `RCP-YYYYMMDD-NNNNNN` (e.g., RCP-20260103-000001)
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
receipt = client.get_by_serial("RCP-20260103-000001")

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
Receipt: RCP-20260103-000001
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
python -m src.cli.main get --serial "RCP-20260103-000001"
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
RCP-20260107-000001  Alice                Bob                  100 ILS         117.00 ILS      2026-01-07          
RCP-20260108-000001  Alice                Charlie              200 ILS         234.00 ILS      2026-01-08          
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
python -m src.cli.main get --serial "RCP-20260103-000001"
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
    print(f"Created: {r['serial_number']}")
    
    # Search
    all_receipts = client.search_receipts()
    print(f"Total: {len(all_receipts)} receipts")
```

---

## Quick Reference Guide

### HTTP API Endpoints

All endpoints use POST with JSON payloads:

#### Tools
```bash
POST /tools/list        # List all available tools
POST /tools/call        # Execute a specific tool
```

#### Resources
```bash
POST /resources/list    # List all resources
POST /resources/read    # Read a specific resource
```

#### Prompts
```bash
POST /prompts/list      # List all prompts
POST /prompts/get       # Get a prompt with arguments
```

#### Health
```bash
GET /health            # Server health check
```

### PowerShell Examples

#### Create Receipt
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

Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/tools/call" `
  -Body $body `
  -ContentType "application/json"
```

#### Get Recent Receipts
```powershell
$body = @{
    uri = "receipts://recent?limit=10"
} | ConvertTo-Json

Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/resources/read" `
  -Body $body `
  -ContentType "application/json"
```

#### List All Tools
```powershell
Invoke-RestMethod -Method Post `
  -Uri "http://localhost:8000/tools/list" `
  -ContentType "application/json"
```

### Curl Examples (Unix/Linux/Mac)

#### Health Check
```bash
curl http://localhost:8000/health
```

#### Create Receipt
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

#### Search Receipts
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

#### Get Receipt Schema
```bash
curl -X POST http://localhost:8000/resources/read \
  -H "Content-Type: application/json" \
  -d '{"uri": "receipts://schema"}'
```

### SDK Quick Reference

```python
from decimal import Decimal
from datetime import datetime
from src.sdk import ReceiptClient
from src.sdk.exceptions import NotFoundError, ValidationError

# Initialize with context manager
with ReceiptClient() as client:
    # Create
    r = client.create_receipt(
        payer_name="John", 
        payee_name="Acme",
        amount=Decimal("100"), 
        currency="ILS",
        description="Optional description"
    )
    
    # Get by ID or serial
    receipt = client.get_receipt(r["id"])
    receipt = client.get_by_serial(r["serial_number"])
    
    # Search with filters
    receipts = client.search_receipts(
        payer_name="John",
        start_date=datetime(2026, 1, 1)
    )
    
    # Get recent
    recent = client.get_recent(limit=10)
    
    # Update
    updated = client.update_description(r["id"], "New description")
    
    # Delete
    try:
        client.delete_receipt(r["id"])
    except NotFoundError:
        print("Receipt not found")
```

### CLI Quick Reference

```bash
# Create receipt
receipts create --payer "Alice" --payee "Bob" --amount 100 --currency ILS [--desc "Text"]

# Get receipt
receipts get --id <uuid>
receipts get --serial "RCP-20260103-000001"

# Search receipts
receipts search [--payer "Alice"] [--payee "Bob"] [--from "2026-01-01T00:00:00"] [--to "2026-12-31T23:59:59"]

# Recent receipts
receipts recent [--limit 10]

# Update description
receipts update --id <uuid> --description "New text"

# Delete receipt
receipts delete --id <uuid> [--force]

# Custom server
receipts --server-url http://custom:9000 <command>

# Help
receipts --help
receipts <command> --help
```

---

## Package Distribution

### Building the Package

The project is configured as a proper Python package using modern `pyproject.toml`:

```bash
# Install build tool
pip install build

# Build source distribution and wheel
python -m build
```

**Output:**
- `dist/mcp_receipts-1.0.0.tar.gz` - Source distribution
- `dist/mcp_receipts-1.0.0-py3-none-any.whl` - Universal wheel

### Package Structure

```
mcp-receipts-1.0.0/
├── src/
│   ├── cli/           # CLI module (receipts command)
│   ├── sdk/           # SDK module
│   ├── web/           # Web UI module
│   │   ├── routes/
│   │   ├── templates/  # Bundled HTML templates
│   │   └── static/     # Bundled CSS files
│   ├── mcp/           # MCP components
│   ├── mcp_core/      # Transport-agnostic dispatcher
│   ├── transport/     # HTTP, STDIO, Test transports
│   ├── services/      # Business logic
│   ├── repositories/  # Data access
│   ├── domain/        # Domain entities
│   ├── db/            # Database utilities
│   ├── config/        # Configuration
│   └── logging/       # Logging setup
├── tests/             # Complete test suite
├── app.py             # MCP server entry point
├── mcp_server.py      # STDIO server entry point
├── pyproject.toml     # Package metadata
├── MANIFEST.in        # Distribution file includes
├── README.md          # This file
└── LICENSE            # MIT License
```

### Package Metadata

From `pyproject.toml`:
- **Name**: mcp-receipts
- **Version**: 1.0.0
- **Python**: >=3.9
- **Entry Points**: 
  - `receipts` → CLI tool
  - `receipts-server` → MCP HTTP server
  - `receipts-web` → Web UI server

### Installation Methods

```bash
# From source (development)
pip install -e .

# From wheel (distribution)
pip install mcp_receipts-1.0.0-py3-none-any.whl

# With dev dependencies
pip install -e ".[dev]"
```

### Verifying Installation

```bash
# Check if installed
pip show mcp-receipts

# Test commands
receipts --help
receipts-server --help
receipts-web --help
```

### Distribution Checklist

✅ **Package Structure**
- Modern `pyproject.toml` configuration
- Clean namespace (`src/` layout)
- Entry points for CLI commands
- All dependencies specified

✅ **Included Files**
- All Python modules
- HTML templates (`*.html`)
- CSS static files (`*.css`)
- Documentation (`README.md`, `LICENSE`)
- Entry point scripts

✅ **Excluded Files**
- `__pycache__/` directories
- `*.pyc` compiled files
- `.db` database files
- Test artifacts
- Git metadata

✅ **Tested Distribution**
- Built successfully with `python -m build`
- Installs cleanly with pip
- All commands work after installation
- Can be imported as library

---

## Development Workflow

### Git Worktrees Structure

This project uses **Git worktrees** to maintain multiple development stages simultaneously:

```
mcp-receipts/                     # Main project (master branch)
├── worktrees/
│   ├── step1/                    # Step 1: Core backend (branch: step1)
│   ├── step2/                    # Step 2: MCP Tools (branch: step2)
│   ├── step3/                    # Step 3: Resources & Prompts (branch: step3)
│   ├── step4/                    # Step 4: Transport layer (branch: step4)
│   └── step5/                    # Step 5: SDK, CLI, Web UI (branch: step5)
```

**Worktree Paths:**
```
<path>/mcp-receipts                  182ee69 [master]
<path>/mcp-receipts/worktrees/step1  7c68afe [step1]
<path>/mcp-receipts/worktrees/step2  f3ca56f [step2]
<path>/mcp-receipts/worktrees/step3  5f1e39f [step3]
<path>/mcp-receipts/worktrees/step4  e33090a [step4]
<path>/mcp-receipts/worktrees/step5  182ee69 [step5]
```

**Benefits:**
- **No branch switching**: Each step exists in its own directory
- **Side-by-side comparison**: Compare implementations across steps
- **Parallel development**: Run different versions simultaneously
- **Educational clarity**: Clear separation of development stages

### Branch History

The project evolved through five distinct steps, each building on the previous:

```
* 182ee69 (HEAD -> master, step5) step 5: add SDK, CLI & Web UI & pack as a python package
* e33090a (step4) step 4: Transport layer (http)
* 5f1e39f (step3) step3: add MCP resources and prompts primitives
*   f128bf4 Merge branch 'step2'
|\
| * f3ca56f (step2) Update .gitignore with explicit Python cache patterns
| * 4339ed6 Step 2: Add MCP server with Tools layer
* | 7c68afe (step1) Remove cached files that should be ignored (__pycache__, .db)
|/
* 53774cf Step 1: Core backend foundation with SQLite - Domain models, Repository pattern, Business logic, 51 passing tests
* 159360c ignore worktrees folder
```

**Development Steps:**
- **Step 1**: Core backend foundation with SQLite (Domain models, Repository pattern, Business logic)
- **Step 2**: MCP server with Tools layer
- **Step 3**: MCP resources and prompts primitives
- **Step 4**: Transport layer (HTTP)
- **Step 5**: SDK, CLI & Web UI + Python package

### Project Evolution

```
Step 1 (step1 branch)
  ├─ Core backend foundation
  ├─ Domain models & Repository pattern
  ├─ SQLite persistence
  └─ 51 passing tests

Step 2 (step2 branch)
  ├─ MCP server with Tools
  ├─ STDIO transport (JSON-RPC)
  ├─ 4 tools (create, get, search, get_by_serial)
  └─ 83 passing tests

Step 3 (step3 branch)
  ├─ Resources (3 types)
  ├─ Prompts (3 templates)
  ├─ Extended tools (update, delete)
  └─ 112 passing tests

Step 4 (step4 branch)
  ├─ Transport abstraction layer
  ├─ HTTP transport (FastAPI)
  ├─ Multiple transport support
  └─ 145 passing tests

Step 5 (master branch)
  ├─ Python SDK client
  ├─ CLI with argparse
  ├─ Web UI with Jinja2
  ├─ Python package distribution
  └─ 200+ passing tests
```

### Working with Worktrees

```bash
# List all worktrees
git worktree list

# Navigate to a specific step
cd worktrees/step3

# Run that step's tests
pytest

# Compare files across steps
diff worktrees/step2/src/mcp/tools.py worktrees/step3/src/mcp/tools.py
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

## What's New in Step 2?

### Added Components
- `src/mcp/server.py` - MCPServer class for JSON-RPC over stdio
- `src/mcp/tools.py` - TOOL_SCHEMAS with 4 tool definitions
- `src/mcp/handlers.py` - ToolHandlers for MCP → ReceiptService translation
- `src/mcp/error_mapper.py` - Domain exceptions → MCP error codes mapping
- `tests/test_mcp_handlers.py` - 20 tests for all tool handlers
- `tests/test_mcp_error_mapper.py` - 5 tests for error mapping
- `tests/test_mcp_server.py` - 7 tests for server integration
- `mcp_server.py` - Entry point for STDIO server

### Extended Components
- `ReceiptService` - Added search capabilities (payer, payee, date range filters)
- `ReceiptRepository` - Added `list()` method with filter support
- `SQLiteReceiptRepository` - Implemented filtered queries with proper WHERE clauses

### Tools Exposed (4 total)

| Tool | Description | New in Step 2 |
|------|-------------|---------------|
| `receipt.create` | Create receipt with VAT calculation | ✅ |
| `receipt.get` | Retrieve receipt by UUID | ✅ |
| `receipt.search` | Search receipts with filters | ✅ |
| `receipt.get_by_serial` | Retrieve by serial number | ✅ |

### Key Achievements
- ✅ **MCP Server**: Full JSON-RPC stdio transport implementation
- ✅ **4 Tools**: All CRUD operations exposed via MCP
- ✅ **JSON Schemas**: Complete input/output validation schemas
- ✅ **Error Mapping**: Domain exceptions cleanly mapped to MCP codes
- ✅ **Zero Business Logic**: MCP layer is pure translation/routing
- ✅ **32 new tests** (83 total) - all passing
- ✅ **Type Safety**: Decimal/UUID/datetime ↔ JSON string conversions

### Design Principles
- **Thin Layer**: No business logic in MCP - delegates to ReceiptService
- **Reuse**: No code duplication - uses existing Step 1 services
- **Stateless**: Each tool call is independent
- **Standard**: JSON-RPC over stdin/stdout for MCP compatibility

### Benefits
- **LLM Integration**: Receipts accessible to AI assistants via MCP
- **Protocol Compliance**: Follows MCP specification for tools
- **Type Safety**: Strong typing with validation at boundaries
- **Testability**: Complete test coverage with mocked services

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

---

## What's New in Step 4?

### Added Components
- `src/transport/base.py` - Transport protocol interface (start, stop, set_request_handler)
- `src/transport/http_fastapi.py` - HTTP transport with FastAPI
- `src/transport/stdio_transport.py` - Refactored STDIO transport
- `src/transport/test_transport.py` - In-memory transport for unit tests
- `src/mcp_core/dispatcher.py` - Transport-agnostic MCP request dispatcher
- `tests/test_mcp_core_dispatcher.py` - 15 tests for dispatcher
- `tests/test_transport_http.py` - 11 tests for HTTP transport
- `tests/test_transport_test.py` - 7 tests for test transport
- `app.py` - HTTP server entry point

### Architecture Transformation

**Before Step 4:** MCP Server tightly coupled to STDIO transport
```
MCP Server → Handlers → Services
```

**After Step 4:** Clean separation with transport abstraction
```
HTTP/STDIO/Test Transport → Dispatcher → Handlers → Services
```

### HTTP Endpoints (NEW)

| Endpoint | Method | Purpose |
|----------|--------|--------|
| `/health` | GET | Health check |
| `/tools/list` | POST | List all tools |
| `/tools/call` | POST | Execute a tool |
| `/resources/list` | POST | List all resources |
| `/resources/read` | POST | Read a resource |
| `/prompts/list` | POST | List all prompts |
| `/prompts/get` | POST | Get a prompt |

### Key Achievements
- ✅ **Transport Independence**: MCP core has zero knowledge of transport
- ✅ **3 Transports**: HTTP (FastAPI), STDIO (refactored), Test (in-memory)
- ✅ **Protocol-Based**: Clean abstraction enables easy transport additions
- ✅ **HTTP REST API**: Full MCP exposure via HTTP POST endpoints
- ✅ **Health Monitoring**: `/health` endpoint for deployment readiness
- ✅ **33 new tests** (145 total) - all passing
- ✅ **Swappability**: Change transport by modifying 1 line of code

### Design Principles
- **Transport Abstraction**: Protocol defines contract, implementations vary
- **Zero Coupling**: Dispatcher doesn't import HTTP, STDIO, or any transport
- **Single Dispatcher**: One routing layer for all transports
- **Pydantic Validation**: Type-safe request/response handling in HTTP

### Benefits
- **HTTP Access**: Call MCP via curl, Postman, or HTTP clients
- **Flexibility**: Add WebSocket, SSE, gRPC without touching core
- **Testing**: In-memory transport enables fast, isolated tests
- **Production Ready**: HTTP with health checks for cloud deployment
- **Backward Compatible**: STDIO transport still works for Claude Desktop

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
- `pyproject.toml` - Package configuration with entry points
- `MANIFEST.in` - Include templates/static in distribution

### Package Entry Points (NEW)

| Command | Purpose | Port |
|---------|---------|------|
| `receipts` | CLI tool for receipt management | - |
| `receipts-server` | Start MCP HTTP server | 8000 |
| `receipts-web` | Start Web UI server | 8001 |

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

**Package Distribution:**
- Proper Python package with `pyproject.toml`
- Universal wheel compatible with Python 3.9+
- Entry points create commands: `receipts`, `receipts-server`, `receipts-web`
- Includes static assets (templates, CSS) in distribution
- Ready for PyPI or private repository deployment

### Key Achievements
- ✅ **3 User Interfaces**: SDK (programmatic), CLI (terminal), Web UI (browser)
- ✅ **Zero Duplication**: All UIs use SDK, SDK uses MCP server
- ✅ **Python Package**: Installable via `pip install -e .`
- ✅ **Command-Line Tools**: Global commands after installation
- ✅ **60+ new tests** (200+ total) - all passing
- ✅ **Professional Polish**: Confirmation prompts, pretty formatting, error handling

### Design Principles
- **Thin UI Layer**: Both CLI and Web UI are presentation layers only
- **SDK Reuse**: All operations go through SDK → MCP → Business Logic
- **No Duplication**: No VAT calculation, SQL queries, or business logic in UIs
- **Clean Separation**: Each UI type runs independently, consuming same SDK
- **Testability**: All UIs tested with mocked HTTP responses

### Benefits
- **Developer Experience**: SDK hides MCP protocol details
- **User Experience**: CLI provides friendly interface for power users
- **Non-Technical Users**: Web UI for those who prefer browsers
- **Integration**: Easy to embed in other Python projects via SDK
- **Distribution**: One-command install creates all tools
- **Testing**: Complete test coverage with FastAPI TestClient
- **Documentation**: Comprehensive usage examples for all interfaces

---

## Implementation Details & Architecture Deep Dive

### Step 1: Core Backend Foundation

**Components Implemented:**
- **Domain Layer** (`src/domain/`): Receipt entity (immutable dataclass) with validation, custom exceptions
- **Services Layer** (`src/services/`): VATCalculator, ReceiptService with business logic
- **Repository Layer** (`src/repositories/`): Abstract interface + SQLite implementation
- **Database Layer** (`src/db/`): SerialNumberGenerator with thread-safe counter, schema initialization
- **Configuration** (`src/config/`): Environment-based config (DB_URL, VAT_RATE, LOG_LEVEL)
- **Logging** (`src/logging/`): Centralized structured logging

**Key Achievements:**
- ✅ 51 comprehensive unit tests
- ✅ Decimal arithmetic for currency (no floating-point errors)
- ✅ Transaction safety with proper rollback
- ✅ Immutable receipts (frozen dataclasses)
- ✅ No hard-coded configuration
- ✅ Domain-specific exceptions

**Serial Number Format:**
```
RCP-YYYYMMDD-NNNNNN
Example: RCP-20260103-000001
```
- Uses database counter with row-level locking
- Format includes date for human readability
- Guaranteed uniqueness even under concurrency

### Step 2: MCP Tools Layer

**Components Implemented:**
- **MCP Server** (`src/mcp/server.py`): Routes tool calls, stdio mode (JSON-RPC)
- **Tool Schemas** (`src/mcp/tools.py`): 4 tools with complete JSON schemas
- **Tool Handlers** (`src/mcp/handlers.py`): Thin handlers delegating to ReceiptService
- **Error Mapper** (`src/mcp/error_mapper.py`): Maps domain exceptions to MCP error codes

**Tools Exposed:**
1. `receipt.create` - Create with VAT calculation
2. `receipt.get` - Get by UUID
3. `receipt.search` - Search with filters
4. `receipt.get_by_serial` - Get by serial number

**Key Achievements:**
- ✅ 32 new tests (83 total)
- ✅ Thin MCP layer (zero business logic)
- ✅ Complete reuse of Step 1 services
- ✅ Stdio transport (stdin/stdout JSON-RPC)
- ✅ Comprehensive error mapping
- ✅ Type conversions (Decimal → string, UUID → string)

**Error Mapping:**
| Domain Exception | MCP Error Code |
|-----------------|----------------|
| ValidationError | invalid_request |
| NotFoundError | not_found |
| ConflictError | conflict |
| StorageError | internal_error |

### Step 3: Resources & Prompts

**Components Implemented:**
- **ResourceManager** (`src/mcp/resources.py`): 3 resources (1 static, 2 dynamic)
- **PromptManager** (`src/mcp/prompts.py`): 3 LLM guidance templates
- **Extended Tools**: Added `receipt.update_description`, `receipt.delete`
- **Extended Repository**: Added `update()`, `delete()` methods

**Resources:**
1. `receipts://schema` - Static JSON schema
2. `receipts://recent?limit=N` - Dynamic recent receipts
3. `receipts://by-id/{uuid}` - Dynamic specific receipt

**Prompts:**
1. `create_receipt_assistant` - Extract parameters from natural language
2. `search_receipts_assistant` - Build queries, ask clarifying questions
3. `receipt_summary_formatter` - Format in detailed/brief/table styles

**Key Achievements:**
- ✅ 29 new tests (112 total)
- ✅ All three MCP primitives (Tools, Resources, Prompts)
- ✅ Read-only resources (never modify state)
- ✅ 6 tools total (4 + 2 new)
- ✅ LLM-friendly prompt templates
- ✅ URI-based resource access

### Step 4: Transport Layer Abstraction

**Components Implemented:**
- **Transport Protocol** (`src/transport/base.py`): Abstract transport interface
- **MCP Core Dispatcher** (`src/mcp_core/dispatcher.py`): Transport-agnostic request routing
- **HTTP Transport** (`src/transport/http_fastapi.py`): FastAPI REST API
- **STDIO Transport** (`src/transport/stdio_transport.py`): Original JSON-RPC mode
- **Test Transport** (`src/transport/test_transport.py`): In-memory for unit tests

**Architecture Achievement:**
```
Entry Points (app.py, mcp_server.py)
         ↓
Transport Layer (HTTP / STDIO / Test) ← SWAPPABLE
         ↓
MCP Core Dispatcher (TRANSPORT-AGNOSTIC)
         ↓
Handlers, Resources, Prompts, Services
```

**Key Achievements:**
- ✅ 33 new tests (145 total, 1 skipped)
- ✅ Complete transport independence
- ✅ Zero knowledge of transport in MCP core
- ✅ HTTP REST API with FastAPI
- ✅ Health check endpoint
- ✅ Swappable transports (change 1 line)
- ✅ Pydantic validation

**HTTP Endpoints:**
- `GET /health` - Health check
- `POST /tools/list`, `POST /tools/call`
- `POST /resources/list`, `POST /resources/read`
- `POST /prompts/list`, `POST /prompts/get`

### Step 5: SDK, CLI, and Web UI

**Components Implemented:**
- **Python SDK** (`src/sdk/`): ReceiptClient wrapping HTTP/MCP calls
- **SDK Exceptions** (`src/sdk/exceptions.py`): Friendly error mapping
- **CLI Tool** (`src/cli/`): Full argparse-based command-line interface
- **CLI Formatting** (`src/cli/formatting.py`): Pretty tables and output
- **Web UI** (`src/web/`): FastAPI + Jinja2 browser interface
- **Web Routes** (`src/web/routes/`): Home, create, search, details pages
- **Templates** (`src/web/templates/`): HTML templates with base layout
- **Static Assets** (`src/web/static/`): Clean, responsive CSS

**SDK Methods:**
```python
create_receipt()      # Create new receipt
get_receipt()         # Get by UUID
get_by_serial()       # Get by serial number
search_receipts()     # Search with filters
get_recent()          # Get recent receipts
update_description()  # Update description
delete_receipt()      # Delete receipt
```

**CLI Commands:**
```bash
receipts create       # Create receipt
receipts get          # Get by ID or serial
receipts search       # Search with filters
receipts recent       # Recent receipts
receipts update       # Update description
receipts delete       # Delete with confirmation
```

**Web UI Pages:**
- `/` - Home (recent receipts table)
- `/create` - Create receipt form
- `/search` - Search with filters
- `/receipt/{id}` - Receipt details

**Key Achievements:**
- ✅ 60+ new tests (200+ total)
- ✅ SDK with context manager support
- ✅ CLI with interactive confirmations
- ✅ Web UI with server-rendered HTML
- ✅ Python package distribution
- ✅ Three entry points (receipts, receipts-server, receipts-web)
- ✅ All UIs use SDK (no duplication)

### Quality Metrics Summary

**Test Coverage:**
- Step 1: 51 tests (Core backend)
- Step 2: +32 tests (MCP Tools)
- Step 3: +29 tests (Resources & Prompts)
- Step 4: +33 tests (Transport layer)
- Step 5: +60 tests (SDK, CLI, Web UI)
- **Total: 200+ tests, all passing** ✅

**Code Quality:**
- ✅ Type hints throughout
- ✅ Small, focused files (< 300 LOC each)
- ✅ Zero hard-coded configuration
- ✅ Protocol-based abstractions
- ✅ No code duplication
- ✅ Comprehensive error handling
- ✅ Clean separation of concerns

**Architecture Principles:**
1. **Modularity**: Each layer independent and replaceable
2. **Thin Layers**: MCP, transport, UI have zero business logic
3. **Testability**: Complete isolation with mocks/test doubles
4. **Extensibility**: Add transports, UIs, tools without touching core
5. **Maintainability**: Small files, clear responsibilities, documented

---

## Troubleshooting

### Common Issues

**Issue: Commands not found after installation**
```bash
# Solution: Reinstall package
pip uninstall mcp-receipts
pip install -e .

# Verify installation
pip show mcp-receipts
receipts --help
```

**Issue: Module not found errors**
```bash
# Solution: Install dependencies
pip install -r requirements.txt

# Or install with package
pip install -e ".[dev]"
```

**Issue: Database file not found**
```bash
# Solution: Database is created automatically
# Check DB_URL in environment or use default
export DB_URL=sqlite:///receipts.db
python app.py
```

**Issue: Port already in use**
```bash
# Solution: Change port via environment
export HTTP_PORT=9000
export WEB_UI_PORT=8002

# Or kill process using the port
# Windows:
netstat -ano | findstr :8000
taskkill /PID <process_id> /F

# Unix/Linux/Mac:
lsof -ti:8000 | xargs kill -9
```

**Issue: MCP server not responding**
```bash
# Solution: Check if server is running
curl http://localhost:8000/health

# Check logs for errors
# Ensure DB is initialized
python main.py  # Runs demo, initializes DB
```

**Issue: Web UI can't connect to MCP server**
```bash
# Solution: Ensure MCP server is running first
# Terminal 1:
python app.py  # or receipts-server

# Terminal 2:
python -m src.web.app  # or receipts-web

# Check MCP_SERVER_URL environment variable
export MCP_SERVER_URL=http://localhost:8000
```

### Getting Help

```bash
# Command-line help
receipts --help
receipts create --help
receipts-server --help
receipts-web --help

# Run tests to verify installation
pytest -v

# Check package info
pip show mcp-receipts
```

### Additional Troubleshooting

**Issue: Commands not found (after installation)**
```bash
# Make sure Python Scripts directory is in your PATH
# Or use module syntax as alternative:
python -m src.cli.main create --payer "Alice" --payee "Bob" --amount 100 --currency ILS
```

**Issue: Import errors**
```bash
# Force reinstall
pip install --force-reinstall -e .
```

**Issue: Templates not found in Web UI**
```bash
# Check that MANIFEST.in includes template files
# Rebuild package without isolation
python -m build --no-isolation
```

---

## Distribution Options

Once you've built the package, you have several distribution options:

### Option 1: GitHub Release

Upload the wheel file as a GitHub release asset.

### Option 2: PyPI (Python Package Index)

Publish to PyPI for global availability.

### Option 3: Private Repository

Host on a private PyPI server or share wheel files directly.

### Benefits of Package Distribution

1. **Easy Installation** - One `pip install` command
2. **Command-Line Tools** - Convenient `receipts`, `receipts-server`, `receipts-web` commands
3. **Professional** - Follows Python packaging standards
4. **Portable** - Works anywhere Python 3.9+ is installed
5. **Version Control** - Semantic versioning (1.0.0)
6. **Dependencies** - Automatically installs required packages
7. **Clean Uninstall** - `pip uninstall mcp-receipts` removes everything

---

## Complete Usage Examples

### Example 1: Full Workflow with SDK

```python
from decimal import Decimal
from datetime import datetime
from src.sdk import ReceiptClient

# Context manager handles connection cleanup
with ReceiptClient() as client:
    # Create multiple receipts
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
    
    # Search all receipts
    all_receipts = client.search_receipts()
    print(f"Total receipts: {len(all_receipts)}")
    
    # Get by serial number
    receipt = client.get_by_serial(r1['serial_number'])
    print(f"Found: {receipt['payer_name']} -> {receipt['payee_name']}")
    
    # Update description
    updated = client.update_description(
        receipt_id=r1['id'],
        description="Updated: Monthly subscription - January 2026"
    )
    
    # Search by date range
    recent = client.search_receipts(
        start_date=datetime(2026, 1, 1),
        end_date=datetime(2026, 1, 31)
    )
    print(f"January receipts: {len(recent)}")
```

### Example 2: CLI Complete Session

```powershell
# Create receipt
python -m src.cli.main create `
  --payer "John Doe" `
  --payee "Acme Corp" `
  --amount 150.50 `
  --currency ILS `
  --desc "Monthly subscription"

# Output:
# ✓ Receipt created successfully!
# ============================================================
# Receipt: RCP-20260107-000001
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
# RCP-20260107-000001  John Doe             Acme Corp            150.50 ILS      176.09 ILS      2026-01-07          
# ========================================================================================================================
# Total: 1 receipt(s)

# Search receipts by payer
python -m src.cli.main search --payer "John"

# Get specific receipt
python -m src.cli.main get --serial "RCP-20260107-000001"

# Update receipt description
python -m src.cli.main update `
  --id abc-123-def-456 `
  --description "Updated: Monthly subscription - January 2026"

# Delete receipt (with confirmation)
python -m src.cli.main delete --id abc-123-def-456
# Prompt: Are you sure you want to delete receipt abc-123-def-456? (y/N): y
# ✓ Receipt abc-123-def-456 deleted successfully!
```

### Example 3: Web UI Workflow

1. **Start Servers:**
   ```powershell
   # Terminal 1: MCP Server
   python app.py
   
   # Terminal 2: Web UI
   python -m src.web.app
   ```

2. **Open Browser:** `http://localhost:8001`

3. **Create Receipt:**
   - Navigate to "Create Receipt"
   - Fill form:
     - Payer: Emma Watson
     - Payee: TechCorp Ltd
     - Amount: 500
     - Currency: EUR
     - Description: Software license
   - Click Submit
   - Redirected to receipt details page

4. **Search Receipts:**
   - Navigate to "Search"
   - Enter payer name: "Emma"
   - Click Search
   - View results table

5. **View Details:**
   - Click "View" on any receipt
   - See complete transaction information with VAT breakdown

---

## Architecture Guarantees

### Core Design Principles

✅ **No Hard-Coded Configuration**
- All settings via environment variables or explicit config
- Defaults clearly documented
- No magic values in business logic

✅ **Modularity**
- Each layer independent and replaceable
- Clear interfaces between components
- Protocol-based abstractions

✅ **Thin Layers**
- MCP layer: zero business logic (pure translation)
- Transport layer: zero MCP knowledge
- UI layers: zero business logic

✅ **Clean Code**
- Small, focused files (< 300 LOC each)
- Single responsibility principle
- Type hints throughout
- Clear, descriptive names

✅ **Testability**
- Complete test isolation
- Mock external dependencies
- Deterministic tests
- 200+ tests, all passing

✅ **Reliability**
- Transaction safety with rollback
- Proper error handling at all boundaries
- Domain-specific exceptions
- Comprehensive error mapping

✅ **Extensibility**
- Add new transports without touching core
- Add new tools without changing server
- Add new UIs without duplicating logic
- Clean plugin architecture

### Quality Metrics

**Test Coverage:**
- **200+ unit tests** covering all layers
- **100% pass rate** across all test suites
- Mock-based isolation for external dependencies
- Fixed timestamps for deterministic results

**Code Quality:**
- **Type hints** on all functions and classes
- **No code duplication** - DRY principle enforced
- **Protocol-based abstractions** for clean interfaces
- **Small files** - average 100-150 LOC per module

**Architecture:**
- **Zero coupling** between transport and business logic
- **Thin MCP layer** delegates all operations to services
- **Single source of truth** for business rules
- **Clear separation of concerns** at every boundary

---

## Additional Documentation

For more detailed documentation, see the [`/docs`](docs/) directory:

### Quick Reference Guides
- **[STEP4_QUICKREF.md](docs/STEP4_QUICKREF.md)** - HTTP API quick reference (curl/PowerShell examples)
- **[STEP5_QUICKREF.md](docs/STEP5_QUICKREF.md)** - SDK, CLI, and Web UI quick reference

### Complete Implementation Guides
- **[STEP4_COMPLETE.md](docs/STEP4_COMPLETE.md)** - Transport layer implementation details
- **[STEP5_COMPLETE.md](docs/STEP5_COMPLETE.md)** - SDK, CLI, and Web UI implementation details

### Installation & Distribution
- **[INSTALLATION.md](docs/INSTALLATION.md)** - Detailed installation guide with troubleshooting
- **[PACKAGING_SUMMARY.md](docs/PACKAGING_SUMMARY.md)** - Package building and distribution details

### Development History
- **[STEP1_SUMMARY.md](docs/STEP1_SUMMARY.md)** - Core backend foundation (51 tests)
- **[STEP2_SUMMARY.md](docs/STEP2_SUMMARY.md)** - MCP Tools layer (83 tests)
- **[STEP3_SUMMARY.md](docs/STEP3_SUMMARY.md)** - Resources & Prompts (112 tests)
- **[STEP4_SUMMARY.md](docs/STEP4_SUMMARY.md)** - Transport layer (145 tests)
- **[STEP5_SUMMARY.md](docs/STEP5_SUMMARY.md)** - SDK, CLI, Web UI (200+ tests)
- **[WORKTREES.md](docs/WORKTREES.md)** - Git worktrees development workflow

### Screenshots
See [`/docs/screenshots`](docs/screenshots/) for Web UI screenshots.

---

## Deployment Guide

### Option 1: Local Development

```powershell
# Install and run
pip install -e .
receipts-server  # Runs on http://localhost:8000
```

### Option 2: Docker Deployment (Production)

Create `Dockerfile`:
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . /app

RUN pip install --no-cache-dir -e .

# Create non-root user
RUN useradd -m appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')"

CMD ["receipts-server"]
```

Build and run:
```bash
docker build -t mcp-receipts:1.0.0 .
docker run -d -p 8000:8000 \
  -e DB_URL=sqlite:///data/receipts.db \
  -e VAT_RATE=0.17 \
  -v receipts-data:/app/data \
  --name receipts-server \
  mcp-receipts:1.0.0
```

---

## Documentation Reference

For more detailed documentation, see the [`/docs`](docs/) directory:

### Quick Reference Guides
- **[STEP4_QUICKREF.md](docs/STEP4_QUICKREF.md)** - HTTP API quick reference (curl/PowerShell examples)
- **[STEP5_QUICKREF.md](docs/STEP5_QUICKREF.md)** - SDK, CLI, and Web UI quick reference

### Complete Implementation Guides
- **[STEP4_COMPLETE.md](docs/STEP4_COMPLETE.md)** - Transport layer implementation details
- **[STEP5_COMPLETE.md](docs/STEP5_COMPLETE.md)** - SDK, CLI, and Web UI implementation details

### Installation & Distribution
- **[INSTALLATION.md](docs/INSTALLATION.md)** - Detailed installation guide with troubleshooting
- **[PACKAGING_SUMMARY.md](docs/PACKAGING_SUMMARY.md)** - Package building and distribution details

### Development History
- **[STEP1_SUMMARY.md](docs/STEP1_SUMMARY.md)** - Core backend foundation (51 tests)
- **[STEP2_SUMMARY.md](docs/STEP2_SUMMARY.md)** - MCP Tools layer (83 tests)
- **[STEP3_SUMMARY.md](docs/STEP3_SUMMARY.md)** - Resources & Prompts (112 tests)
- **[STEP4_SUMMARY.md](docs/STEP4_SUMMARY.md)** - Transport layer (145 tests)
- **[STEP5_SUMMARY.md](docs/STEP5_SUMMARY.md)** - SDK, CLI, Web UI (200+ tests)
- **[WORKTREES.md](docs/WORKTREES.md)** - Git worktrees development workflow

### Screenshots
See [`/docs/screenshots`](docs/screenshots/) for Web UI screenshots.

---

## Project Statistics

**Lines of Code:**
- **Source Code**: ~3,500 LOC (Python)
- **Tests**: ~2,800 LOC (200+ test functions)
- **Documentation**: ~3,000 lines (README + supplementary docs)
- **Total**: ~9,300 LOC

**Test Coverage:**
- **200+ unit tests** across 14 test files
- **100% pass rate** with deterministic behavior
- **All layers tested**: Domain, Services, Repositories, MCP, Transport, SDK, CLI, Web UI

**Architecture Metrics:**
- **5 development steps** with complete Git history
- **3 transport layers** (HTTP, STDIO, Test)
- **3 user interfaces** (SDK, CLI, Web UI)
- **6 MCP tools**, **3 resources**, **3 prompts**
- **7 core services/repositories**
- **14 supplementary documentation files**

**Package Distribution:**
- **3 entry points**: `receipts`, `receipts-server`, `receipts-web`
- **10 core dependencies** specified in `pyproject.toml`
- **Universal wheel** compatible with any Python 3.9+ installation
- **MANIFEST.in** includes templates and static assets

---

## Summary

This project demonstrates **professional Python development** with:

1. **Clean Architecture** - Strict layer separation, protocol-based abstractions, zero coupling
2. **Complete MCP Implementation** - All three primitives (Tools, Resources, Prompts) with multiple transports
3. **Developer Experience** - SDK, CLI, and Web UI all using the same core services
4. **Production Quality** - 200+ tests, type hints, proper error handling, transaction safety
5. **Educational Value** - 5-step evolution documented with Git worktrees for learning
6. **Package Distribution** - Proper Python package ready for PyPI or private deployment

**Perfect for:**
- Learning MCP protocol implementation patterns
- Understanding clean architecture in Python
- Building production-ready API services
- Studying incremental software development
- Template for new MCP server projects

---

## License

Internal project for demonstration purposes.

---

**Built with ❤️ as a comprehensive example of modern Python development practices.**
