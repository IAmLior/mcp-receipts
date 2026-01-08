"""CLI main entry point for Receipt Management System."""
import argparse
import sys
from datetime import datetime
from decimal import Decimal, InvalidOperation

from src.sdk import ReceiptClient
from src.sdk.exceptions import (
    SDKError,
    ConnectionError as SDKConnectionError,
    NotFoundError,
    ValidationError as SDKValidationError,
)
from src.cli.formatting import (
    format_receipt,
    format_receipt_list,
    print_success,
    print_error,
    print_info,
)


def create_receipt_command(args: argparse.Namespace, client: ReceiptClient) -> int:
    """
    Handle 'create' subcommand.

    Args:
        args: Parsed arguments
        client: SDK client

    Returns:
        Exit code (0 for success)
    """
    try:
        # Parse amount
        try:
            amount = Decimal(args.amount)
        except InvalidOperation:
            print_error(f"Invalid amount: {args.amount}")
            return 1

        # Parse date if provided
        date = None
        if args.date:
            try:
                date = datetime.fromisoformat(args.date)
            except ValueError:
                print_error(f"Invalid date format: {args.date}. Use ISO 8601 format.")
                return 1

        # Create receipt
        receipt = client.create_receipt(
            payer_name=args.payer,
            payee_name=args.payee,
            amount=amount,
            currency=args.currency,
            description=args.description,
            date=date,
        )

        print_success("Receipt created successfully!")
        print(format_receipt(receipt, verbose=True))
        return 0

    except SDKValidationError as e:
        print_error(f"Validation error: {e}")
        return 1
    except SDKError as e:
        print_error(f"Failed to create receipt: {e}")
        return 1


def get_receipt_command(args: argparse.Namespace, client: ReceiptClient) -> int:
    """
    Handle 'get' subcommand.

    Args:
        args: Parsed arguments
        client: SDK client

    Returns:
        Exit code (0 for success)
    """
    try:
        if args.serial:
            receipt = client.get_by_serial(args.serial)
        elif args.id:
            receipt = client.get_receipt(args.id)
        else:
            print_error("Must provide either --id or --serial")
            return 1

        print(format_receipt(receipt, verbose=True))
        return 0

    except NotFoundError as e:
        print_error(f"Receipt not found: {e}")
        return 1
    except SDKError as e:
        print_error(f"Failed to get receipt: {e}")
        return 1


def search_receipts_command(args: argparse.Namespace, client: ReceiptClient) -> int:
    """
    Handle 'search' subcommand.

    Args:
        args: Parsed arguments
        client: SDK client

    Returns:
        Exit code (0 for success)
    """
    try:
        # Parse dates if provided
        start_date = None
        end_date = None

        if args.from_date:
            try:
                start_date = datetime.fromisoformat(args.from_date)
            except ValueError:
                print_error(f"Invalid from date: {args.from_date}")
                return 1

        if args.to_date:
            try:
                end_date = datetime.fromisoformat(args.to_date)
            except ValueError:
                print_error(f"Invalid to date: {args.to_date}")
                return 1

        # Search receipts
        receipts = client.search_receipts(
            payer_name=args.payer,
            payee_name=args.payee,
            start_date=start_date,
            end_date=end_date,
        )

        print(format_receipt_list(receipts))
        return 0

    except SDKError as e:
        print_error(f"Search failed: {e}")
        return 1


def recent_receipts_command(args: argparse.Namespace, client: ReceiptClient) -> int:
    """
    Handle 'recent' subcommand.

    Args:
        args: Parsed arguments
        client: SDK client

    Returns:
        Exit code (0 for success)
    """
    try:
        receipts = client.get_recent(limit=args.limit)
        print_info(f"Showing {len(receipts)} most recent receipt(s)")
        print(format_receipt_list(receipts))
        return 0

    except SDKError as e:
        print_error(f"Failed to get recent receipts: {e}")
        return 1


def update_receipt_command(args: argparse.Namespace, client: ReceiptClient) -> int:
    """
    Handle 'update' subcommand.

    Args:
        args: Parsed arguments
        client: SDK client

    Returns:
        Exit code (0 for success)
    """
    try:
        receipt = client.update_description(
            receipt_id=args.id,
            description=args.description,
        )

        print_success("Receipt updated successfully!")
        print(format_receipt(receipt, verbose=True))
        return 0

    except NotFoundError as e:
        print_error(f"Receipt not found: {e}")
        return 1
    except SDKError as e:
        print_error(f"Failed to update receipt: {e}")
        return 1


def delete_receipt_command(args: argparse.Namespace, client: ReceiptClient) -> int:
    """
    Handle 'delete' subcommand.

    Args:
        args: Parsed arguments
        client: SDK client

    Returns:
        Exit code (0 for success)
    """
    try:
        # Confirm deletion unless --force flag is set
        if not args.force:
            confirmation = input(
                f"Are you sure you want to delete receipt {args.id}? (y/N): "
            )
            if confirmation.lower() not in ['y', 'yes']:
                print_info("Deletion cancelled.")
                return 0

        success = client.delete_receipt(args.id)

        if success:
            print_success(f"Receipt {args.id} deleted successfully!")
            return 0
        else:
            print_error("Failed to delete receipt (unknown reason)")
            return 1

    except NotFoundError as e:
        print_error(f"Receipt not found: {e}")
        return 1
    except SDKError as e:
        print_error(f"Failed to delete receipt: {e}")
        return 1


def create_parser() -> argparse.ArgumentParser:
    """
    Create argument parser for CLI.

    Returns:
        Configured ArgumentParser
    """
    parser = argparse.ArgumentParser(
        prog="receipts",
        description="Receipt Management System CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Create a new receipt
  receipts create --payer "John Doe" --payee "Acme Corp" --amount 100 --currency ILS --desc "Consulting services"

  # Get a receipt by ID
  receipts get --id abc123...

  # Get a receipt by serial number
  receipts get --serial "RCP-2026-001"

  # Search receipts
  receipts search --payer "John Doe" --from 2026-01-01

  # Get recent receipts
  receipts recent --limit 10

  # Update receipt description
  receipts update --id abc123... --description "Updated description"

  # Delete a receipt
  receipts delete --id abc123... --force
        """,
    )

    parser.add_argument(
        "--server-url",
        default=None,
        help="MCP server URL (default: from MCP_SERVER_URL env or http://localhost:8000)",
    )

    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Create subcommand
    create_parser = subparsers.add_parser(
        "create", help="Create a new receipt"
    )
    create_parser.add_argument(
        "--payer", required=True, help="Payer name"
    )
    create_parser.add_argument(
        "--payee", required=True, help="Payee name"
    )
    create_parser.add_argument(
        "--amount", required=True, help="Amount (before VAT)"
    )
    create_parser.add_argument(
        "--currency", required=True, help="Currency code (e.g., USD, ILS)"
    )
    create_parser.add_argument(
        "--description", "--desc", help="Optional description"
    )
    create_parser.add_argument(
        "--date", help="Optional date (ISO 8601 format)"
    )

    # Get subcommand
    get_parser = subparsers.add_parser(
        "get", help="Get a receipt by ID or serial number"
    )
    get_group = get_parser.add_mutually_exclusive_group(required=True)
    get_group.add_argument("--id", help="Receipt UUID")
    get_group.add_argument("--serial", help="Receipt serial number")

    # Search subcommand
    search_parser = subparsers.add_parser(
        "search", help="Search receipts with filters"
    )
    search_parser.add_argument("--payer", help="Filter by payer name")
    search_parser.add_argument("--payee", help="Filter by payee name")
    search_parser.add_argument(
        "--from", "--from-date", dest="from_date", help="Filter by start date (ISO 8601)"
    )
    search_parser.add_argument(
        "--to", "--to-date", dest="to_date", help="Filter by end date (ISO 8601)"
    )

    # Recent subcommand
    recent_parser = subparsers.add_parser(
        "recent", help="Get recent receipts"
    )
    recent_parser.add_argument(
        "--limit", type=int, default=10, help="Number of receipts to show (default: 10)"
    )

    # Update subcommand
    update_parser = subparsers.add_parser(
        "update", help="Update receipt description"
    )
    update_parser.add_argument("--id", required=True, help="Receipt UUID")
    update_parser.add_argument(
        "--description", "--desc", required=True, help="New description"
    )

    # Delete subcommand
    delete_parser = subparsers.add_parser(
        "delete", help="Delete a receipt"
    )
    delete_parser.add_argument("--id", required=True, help="Receipt UUID")
    delete_parser.add_argument(
        "--force", "-f", action="store_true", help="Skip confirmation prompt"
    )

    return parser


def main() -> int:
    """
    Main CLI entry point.

    Returns:
        Exit code (0 for success)
    """
    parser = create_parser()
    args = parser.parse_args()

    # Check if a command was provided
    if not args.command:
        parser.print_help()
        return 1

    # Create SDK client
    try:
        client = ReceiptClient(base_url=args.server_url)
    except Exception as e:
        print_error(f"Failed to initialize client: {e}")
        return 1

    # Route to appropriate command handler
    try:
        if args.command == "create":
            return create_receipt_command(args, client)
        elif args.command == "get":
            return get_receipt_command(args, client)
        elif args.command == "search":
            return search_receipts_command(args, client)
        elif args.command == "recent":
            return recent_receipts_command(args, client)
        elif args.command == "update":
            return update_receipt_command(args, client)
        elif args.command == "delete":
            return delete_receipt_command(args, client)
        else:
            print_error(f"Unknown command: {args.command}")
            return 1

    except SDKConnectionError as e:
        print_error(f"Connection error: {e}")
        print_info("Make sure the MCP server is running.")
        return 1
    except KeyboardInterrupt:
        print_info("\nOperation cancelled by user.")
        return 130
    finally:
        client.close()


if __name__ == "__main__":
    sys.exit(main())
