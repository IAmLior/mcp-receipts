"""VAT calculator service."""
from decimal import Decimal, ROUND_HALF_UP


class VATCalculator:
    """Calculator for VAT (Value Added Tax) computations."""

    def __init__(self, vat_rate: Decimal) -> None:
        """
        Initialize VAT calculator.

        Args:
            vat_rate: VAT rate as decimal (e.g., 0.17 for 17%)
        """
        if vat_rate < 0:
            raise ValueError("VAT rate cannot be negative")
        self._vat_rate = vat_rate

    def calculate_vat(self, amount: Decimal) -> Decimal:
        """
        Calculate VAT amount from base amount.

        Args:
            amount: Base amount before VAT

        Returns:
            VAT amount (rounded to 2 decimal places)
        """
        if amount < 0:
            raise ValueError("Amount cannot be negative")

        vat_amount = amount * self._vat_rate
        # Round to 2 decimal places (standard for currency)
        return vat_amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def calculate_total(self, amount: Decimal) -> Decimal:
        """
        Calculate total amount including VAT.

        Args:
            amount: Base amount before VAT

        Returns:
            Total amount (amount + VAT, rounded to 2 decimal places)
        """
        vat = self.calculate_vat(amount)
        total = amount + vat
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
