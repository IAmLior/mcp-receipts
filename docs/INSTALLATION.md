# Package Installation Guide

## Overview
The Receipt Management System is now available as a Python package `mcp-receipts` that can be installed and used across different environments.

## Installation

### Option 1: Install from Source
```bash
# Clone the repository
git clone <your-repo-url>
cd mcp-receipts

# Install in development mode
pip install -e .

# Or install normally
pip install .
```

### Option 2: Install from Wheel
```bash
# Build the package first
python -m build

# Install the wheel file
pip install dist/mcp_receipts-1.0.0-py3-none-any.whl
```

## Command-Line Tools

After installation, three commands are available:

### 1. receipts - CLI Tool
```bash
# Create a receipt
receipts create --payer "Alice" --payee "Bob" --amount 100 --currency ILS

# View recent receipts
receipts recent --limit 10

# Search receipts
receipts search --payer "Alice"

# Get help
receipts --help
```

### 2. receipts-server - MCP HTTP Server
```bash
# Start the MCP server on http://localhost:8000
receipts-server
```

### 3. receipts-web - Web UI
```bash
# Start the Web UI on http://localhost:8001
receipts-web
```

## Using the SDK in Your Code

```python
from decimal import Decimal
from src.sdk import ReceiptClient

# Use the SDK
with ReceiptClient() as client:
    receipt = client.create_receipt(
        payer_name="John Doe",
        payee_name="Acme Corp",
        amount=Decimal("100.00"),
        currency="ILS"
    )
    print(f"Created: {receipt['serial_number']}")
```

## Configuration

Set environment variables:

```bash
# Server configuration
export DB_URL=sqlite:///receipts.db
export VAT_RATE=0.17
export LOG_LEVEL=INFO

# SDK/CLI configuration
export MCP_SERVER_URL=http://localhost:8000

# Web UI configuration
export WEB_UI_HOST=127.0.0.1
export WEB_UI_PORT=8001
```

## Development Installation

For development with tests:

```bash
# Install with dev dependencies
pip install -e ".[dev]"

# Run tests
pytest

# Run specific test suite
pytest tests/test_sdk_client.py -v
```

## Package Contents

The package includes:
- **src/sdk/** - Python SDK for programmatic access
- **src/cli/** - Command-line interface
- **src/web/** - Web UI application with templates and CSS
- **src/mcp/** - MCP server components
- **src/services/** - Business logic
- **src/repositories/** - Data access layer
- **app.py** - MCP server entry point

## Distribution Files

After building:
- `dist/mcp_receipts-1.0.0.tar.gz` - Source distribution
- `dist/mcp_receipts-1.0.0-py3-none-any.whl` - Wheel distribution

## Uninstallation

```bash
pip uninstall mcp-receipts
```

## Verifying Installation

```bash
# Check if installed
pip show mcp-receipts

# Test CLI
receipts --help

# Test other commands
receipts-server --help
receipts-web --help
```

## Troubleshooting

**Issue: Commands not found**
- Make sure Python Scripts directory is in your PATH
- Or use: `python -m src.cli.main` instead of `receipts`

**Issue: Import errors**
- Reinstall: `pip install --force-reinstall -e .`

**Issue: Templates not found in Web UI**
- Check that MANIFEST.in includes template files
- Rebuild: `python -m build --no-isolation`
