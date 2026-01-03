# Receipt Management System - Step 1

A modular, well-tested backend core for receipt management with VAT calculation, serial number generation, and SQLite persistence.

## Features

- ✅ **Receipt Management**: Create, store, and query receipts
- ✅ **VAT Calculation**: Configurable VAT rate with accurate decimal arithmetic
- ✅ **Serial Number Generation**: Thread-safe, sequential serial numbers (format: `RCP-YYYYMMDD-NNNNNN`)
- ✅ **Data Persistence**: SQLite-based repository with transaction support
- ✅ **Configuration**: Environment-based configuration (no hard-coded values)
- ✅ **Logging**: Structured logging throughout the application
- ✅ **Type Safety**: Full type hints and validation
- ✅ **Comprehensive Tests**: Unit tests with deterministic behavior

## Architecture

```
src/
├── config/          # Configuration loading from environment variables
├── logging/         # Centralized logging setup
├── domain/          # Domain entities (Receipt) and exceptions
├── services/        # Business logic (ReceiptService, VATCalculator)
├── repositories/    # Data access layer (ReceiptRepository interface & SQLite impl)
└── db/              # Database utilities (connection, serial generator, schema)

tests/               # Unit tests for all components
```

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

Run the demo application to see the system in action:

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

Run with coverage:

```powershell
pytest --cov=src tests/
```

## Project Structure Details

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

1. **No Hard-Coded Configuration**: All configuration via environment variables or explicit defaults in config module

2. **Decimal Arithmetic**: Uses `Decimal` for currency to avoid floating-point precision issues

3. **Immutable Receipts**: Receipts are frozen dataclasses (cannot be modified after creation)

4. **Transaction Safety**: All database writes use transactions with proper rollback on errors

5. **Domain Exceptions**: Business logic raises domain-specific exceptions, not raw database errors

6. **Deterministic Tests**: Tests use fixed timestamps and temporary databases for reproducibility

7. **Small Files**: Each module focused on single responsibility (~50-150 LOC)

## Testing Strategy

All components have comprehensive unit tests:

- **Config Tests**: Validation, default values, environment variable loading
- **Domain Tests**: Receipt validation, exception hierarchy
- **VAT Calculator Tests**: Calculation accuracy, rounding, edge cases
- **Serial Generator Tests**: Uniqueness, format, sequential behavior
- **Repository Tests**: CRUD operations, filtering, error handling
- **Service Tests**: End-to-end receipt creation with all integrations

Tests use:
- Temporary SQLite databases (cleaned up after tests)
- Fixed timestamps for deterministic behavior
- Proper exception assertions
- Isolation (no test dependencies)

## Next Steps (Future)

Step 1 provides the core backend foundation. Future steps will add:

- Step 2: MCP protocol integration (tools, resources, prompts)
- Step 3: Transport abstraction (HTTP/stdio/SSE)
- Step 4: SDK for client integration
- Step 5: CLI tool for end users

## License

Internal project for demonstration purposes.
