# Documentation Directory

This directory contains detailed documentation for the Receipt Management System project.

## Main Documentation

📖 **[Main README](../README.md)** - Comprehensive project documentation with all features, setup instructions, API references, and examples.

## Supplementary Documentation

### Installation & Distribution
- **[INSTALLATION.md](INSTALLATION.md)** - Detailed package installation guide with troubleshooting
- **[PACKAGING_SUMMARY.md](PACKAGING_SUMMARY.md)** - Python package implementation details and distribution

### Development Steps

The project evolved through five distinct steps, each documented separately:

#### Step 1: Core Backend Foundation
- **[STEP1_SUMMARY.md](STEP1_SUMMARY.md)** - Domain models, repository pattern, SQLite persistence (51 tests)

#### Step 2: MCP Tools Layer
- **[STEP2_SUMMARY.md](STEP2_SUMMARY.md)** - MCP server with 4 tools, STDIO transport (83 tests)
- **[STEP2_QUICKREF.md](STEP2_QUICKREF.md)** - Quick reference for MCP tools usage

#### Step 3: Resources & Prompts
- **[STEP3_SUMMARY.md](STEP3_SUMMARY.md)** - Resources, prompts, and extended tools (112 tests)
- **[STEP3_QUICKREF.md](STEP3_QUICKREF.md)** - Quick reference for resources and prompts

#### Step 4: Transport Layer
- **[STEP4_SUMMARY.md](STEP4_SUMMARY.md)** - Transport abstraction with HTTP and STDIO (145 tests)
- **[STEP4_QUICKREF.md](STEP4_QUICKREF.md)** - Quick reference for HTTP API with curl/PowerShell examples
- **[STEP4_COMPLETE.md](STEP4_COMPLETE.md)** - Complete implementation details for transport layer

#### Step 5: SDK, CLI, and Web UI
- **[STEP5_SUMMARY.md](STEP5_SUMMARY.md)** - Python SDK, CLI tool, and Web UI (200+ tests)
- **[STEP5_QUICKREF.md](STEP5_QUICKREF.md)** - Quick reference for SDK, CLI, and Web UI usage
- **[STEP5_COMPLETE.md](STEP5_COMPLETE.md)** - Complete implementation details for SDK, CLI, and Web UI

### Development Workflow
- **[WORKTREES.md](WORKTREES.md)** - Git worktrees structure and development workflow

## Screenshots

The `screenshots/` directory contains Web UI screenshots:
- `home-page.png` - Recent receipts table view
- `create-receipt.png` - Receipt creation form
- `receipt-details.png` - Detailed receipt view with VAT breakdown

## Quick Navigation

### For New Users
Start with the [Main README](../README.md) which contains:
- Architecture overview
- Quick start guide
- All features and capabilities
- Complete API reference

### For Developers
1. Read [STEP1_SUMMARY.md](STEP1_SUMMARY.md) - Understand the core architecture
2. Read [STEP2-5_SUMMARY.md](STEP2_SUMMARY.md) - See how features were added progressively
3. Check [WORKTREES.md](WORKTREES.md) - Learn about the development structure

### For Integration
1. [INSTALLATION.md](INSTALLATION.md) - How to install and configure
2. [STEP5_QUICKREF.md](STEP5_QUICKREF.md) - SDK and CLI quick reference
3. [STEP4_QUICKREF.md](STEP4_QUICKREF.md) - HTTP API quick reference

### For Distribution
- [PACKAGING_SUMMARY.md](PACKAGING_SUMMARY.md) - How the package is built and distributed

## Document Organization

All detailed step-by-step documentation has been moved to this `/docs` directory. The main README.md at the project root contains a comprehensive, unified documentation that incorporates the key information from all these files.

This organization:
- ✅ Keeps the project root clean
- ✅ Provides comprehensive main documentation
- ✅ Preserves detailed historical documentation
- ✅ Makes navigation easy for different user types
