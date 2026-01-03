"""Demo entrypoint for the Receipt Management System."""
from decimal import Decimal
from datetime import datetime
import sys

from src.config import Config
from src.logging import setup_logger
from src.db import init_database, SerialNumberGenerator
from src.repositories import SQLiteReceiptRepository
from src.services import VATCalculator, ReceiptService


def main() -> int:
    """
    Run a demonstration of the receipt management system.

    Returns:
        Exit code (0 for success, 1 for error)
    """
    try:
        # Load configuration
        config = Config()

        # Setup logging
        logger = setup_logger(__name__, config.log_level)
        logger.info("Starting Receipt Management System Demo")
        logger.info(f"Database: {config.db_url}")
        logger.info(f"VAT Rate: {config.vat_rate}")

        # Initialize database
        db_path = config.get_sqlite_path()
        if not db_path:
            logger.error("Only SQLite databases are supported in Step 1")
            return 1

        init_database(db_path, logger)

        # Create components
        repository = SQLiteReceiptRepository(db_path, logger)
        serial_generator = SerialNumberGenerator(db_path, logger)
        vat_calculator = VATCalculator(config.vat_rate)
        service = ReceiptService(
            repository=repository,
            serial_generator=serial_generator,
            vat_calculator=vat_calculator,
            logger=logger,
        )

        # Create sample receipts
        logger.info("\n=== Creating Sample Receipts ===\n")

        receipt1 = service.create_receipt(
            payer_name="Acme Corporation",
            payee_name="Consulting Services Ltd",
            amount=Decimal("1000.00"),
            currency="USD",
            description="January consulting services",
            created_at=datetime(2026, 1, 3, 10, 30, 0),
        )

        logger.info(
            f"Receipt 1 Created:\n"
            f"  Serial: {receipt1.serial_number}\n"
            f"  From: {receipt1.payer_name}\n"
            f"  To: {receipt1.payee_name}\n"
            f"  Amount: {receipt1.amount} {receipt1.currency}\n"
            f"  VAT: {receipt1.vat_amount} {receipt1.currency}\n"
            f"  Total: {receipt1.total_amount} {receipt1.currency}\n"
            f"  Description: {receipt1.description}\n"
        )

        receipt2 = service.create_receipt(
            payer_name="Tech Startup Inc",
            payee_name="Cloud Services Provider",
            amount=Decimal("500.50"),
            currency="USD",
            description="Monthly cloud infrastructure",
            created_at=datetime(2026, 1, 3, 14, 15, 0),
        )

        logger.info(
            f"Receipt 2 Created:\n"
            f"  Serial: {receipt2.serial_number}\n"
            f"  From: {receipt2.payer_name}\n"
            f"  To: {receipt2.payee_name}\n"
            f"  Amount: {receipt2.amount} {receipt2.currency}\n"
            f"  VAT: {receipt2.vat_amount} {receipt2.currency}\n"
            f"  Total: {receipt2.total_amount} {receipt2.currency}\n"
            f"  Description: {receipt2.description}\n"
        )

        # Retrieve and display receipts
        logger.info("\n=== Retrieving Receipt by Serial ===\n")
        retrieved = repository.get_by_serial(receipt1.serial_number)
        logger.info(
            f"Retrieved: {retrieved.serial_number} - "
            f"{retrieved.payer_name} -> {retrieved.payee_name}"
        )

        # List all receipts
        logger.info("\n=== Listing All Receipts ===\n")
        all_receipts = repository.list()
        logger.info(f"Total receipts in system: {len(all_receipts)}")
        for receipt in all_receipts:
            logger.info(
                f"  {receipt.serial_number}: {receipt.payer_name} -> "
                f"{receipt.payee_name} = {receipt.total_amount} {receipt.currency}"
            )

        logger.info("\n=== Demo Completed Successfully ===")
        return 0

    except Exception as e:
        logger.error(f"Demo failed: {e}", exc_info=True)
        return 1


if __name__ == "__main__":
    sys.exit(main())
