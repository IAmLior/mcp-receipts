"""CLI output formatting utilities."""
from typing import Dict, Any, List
import sys


def format_receipt(receipt: Dict[str, Any], verbose: bool = False) -> str:
    """
    Format a receipt for console output.

    Args:
        receipt: Receipt dictionary
        verbose: Include all fields if True

    Returns:
        Formatted string
    """
    lines = []
    lines.append("=" * 60)
    lines.append(f"Receipt: {receipt.get('serial_number', 'N/A')}")
    lines.append("=" * 60)
    lines.append(f"ID:          {receipt.get('id', 'N/A')}")
    lines.append(f"Payer:       {receipt.get('payer_name', 'N/A')}")
    lines.append(f"Payee:       {receipt.get('payee_name', 'N/A')}")
    lines.append(f"Amount:      {receipt.get('amount', 'N/A')} {receipt.get('currency', '')}")
    lines.append(f"VAT:         {receipt.get('vat_amount', 'N/A')} {receipt.get('currency', '')}")
    lines.append(f"Total:       {receipt.get('total_amount', 'N/A')} {receipt.get('currency', '')}")
    
    description = receipt.get('description')
    if description:
        lines.append(f"Description: {description}")
    
    if verbose:
        lines.append(f"Created:     {receipt.get('created_at', 'N/A')}")
    
    lines.append("=" * 60)
    return "\n".join(lines)


def format_receipt_list(receipts: List[Dict[str, Any]]) -> str:
    """
    Format a list of receipts as a table.

    Args:
        receipts: List of receipt dictionaries

    Returns:
        Formatted string
    """
    if not receipts:
        return "No receipts found."

    lines = []
    lines.append("=" * 120)
    lines.append(
        f"{'Serial':<20} {'Payer':<20} {'Payee':<20} {'Amount':<15} {'Total':<15} {'Date':<20}"
    )
    lines.append("=" * 120)

    for receipt in receipts:
        serial = receipt.get('serial_number', 'N/A')[:19]
        payer = receipt.get('payer_name', 'N/A')[:19]
        payee = receipt.get('payee_name', 'N/A')[:19]
        amount_str = f"{receipt.get('amount', 'N/A')} {receipt.get('currency', '')}"[:14]
        total_str = f"{receipt.get('total_amount', 'N/A')} {receipt.get('currency', '')}"[:14]
        
        # Extract just the date part
        created_at = receipt.get('created_at', 'N/A')
        if 'T' in created_at:
            date_part = created_at.split('T')[0]
        else:
            date_part = created_at[:19]

        lines.append(
            f"{serial:<20} {payer:<20} {payee:<20} {amount_str:<15} {total_str:<15} {date_part:<20}"
        )

    lines.append("=" * 120)
    lines.append(f"Total: {len(receipts)} receipt(s)")
    return "\n".join(lines)


def print_success(message: str) -> None:
    """
    Print a success message.

    Args:
        message: Success message
    """
    print(f"✓ {message}")


def print_error(message: str) -> None:
    """
    Print an error message to stderr.

    Args:
        message: Error message
    """
    print(f"✗ Error: {message}", file=sys.stderr)


def print_warning(message: str) -> None:
    """
    Print a warning message.

    Args:
        message: Warning message
    """
    print(f"⚠ Warning: {message}")


def print_info(message: str) -> None:
    """
    Print an info message.

    Args:
        message: Info message
    """
    print(f"ℹ {message}")
