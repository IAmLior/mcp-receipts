"""Tests for VAT calculator."""
from decimal import Decimal
import pytest

from src.services import VATCalculator


class TestVATCalculator:
    """Test VAT calculation logic."""

    def test_calculate_vat_17_percent(self):
        """Test VAT calculation with 17% rate."""
        calculator = VATCalculator(Decimal("0.17"))
        amount = Decimal("100.00")

        vat = calculator.calculate_vat(amount)

        assert vat == Decimal("17.00")

    def test_calculate_vat_20_percent(self):
        """Test VAT calculation with 20% rate."""
        calculator = VATCalculator(Decimal("0.20"))
        amount = Decimal("50.00")

        vat = calculator.calculate_vat(amount)

        assert vat == Decimal("10.00")

    def test_calculate_vat_rounding(self):
        """Test VAT calculation with rounding."""
        calculator = VATCalculator(Decimal("0.17"))
        amount = Decimal("10.01")

        vat = calculator.calculate_vat(amount)

        # 10.01 * 0.17 = 1.7017, rounded to 1.70
        assert vat == Decimal("1.70")

    def test_calculate_total(self):
        """Test total calculation including VAT."""
        calculator = VATCalculator(Decimal("0.17"))
        amount = Decimal("100.00")

        total = calculator.calculate_total(amount)

        assert total == Decimal("117.00")

    def test_calculate_total_with_rounding(self):
        """Test total calculation with rounding."""
        calculator = VATCalculator(Decimal("0.17"))
        amount = Decimal("10.01")

        total = calculator.calculate_total(amount)

        # 10.01 + 1.70 = 11.71
        assert total == Decimal("11.71")

    def test_zero_vat_rate(self):
        """Test calculator with zero VAT rate."""
        calculator = VATCalculator(Decimal("0"))
        amount = Decimal("100.00")

        vat = calculator.calculate_vat(amount)
        total = calculator.calculate_total(amount)

        assert vat == Decimal("0.00")
        assert total == Decimal("100.00")

    def test_negative_vat_rate_raises_error(self):
        """Test that negative VAT rate raises error."""
        with pytest.raises(ValueError, match="VAT rate cannot be negative"):
            VATCalculator(Decimal("-0.1"))

    def test_negative_amount_raises_error(self):
        """Test that negative amount raises error."""
        calculator = VATCalculator(Decimal("0.17"))

        with pytest.raises(ValueError, match="Amount cannot be negative"):
            calculator.calculate_vat(Decimal("-10.00"))

    def test_high_vat_rate(self):
        """Test calculator with high VAT rate."""
        calculator = VATCalculator(Decimal("0.50"))
        amount = Decimal("100.00")

        vat = calculator.calculate_vat(amount)
        total = calculator.calculate_total(amount)

        assert vat == Decimal("50.00")
        assert total == Decimal("150.00")
