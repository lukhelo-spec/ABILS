# main.py
"""
Automated Book Identification and Location System
Entry point — run this file to launch the application.
"""

import sys
import os

# Ensure we can import from the project directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import LibraryDB
from controllers import BookController
from qr_handler import QRHandler
from printer import PrinterHandler
from gui.main_window import MainWindow


def main():
    """Initialize all components and launch the GUI."""
    print("=" * 55)
    print("📚 Automated Book Identification and Location System")
    print("=" * 55)

    # ── Initialize database ───────────────────────────
    print("\n[1/4] Initializing database...")
    db = LibraryDB("library.db")

    # ── Initialize controller ─────────────────────────
    print("[2/4] Setting up controller...")
    controller = BookController("library.db")

    # ── Initialize QR handler ─────────────────────────
    print("[3/4] Setting up QR handler...")
    qr_handler = QRHandler("assets/qr_codes")

    # ── Initialize printer handler ────────────────────
    print("[4/4] Setting up printer handler...")
    printer_handler = PrinterHandler()

    # ── Show initial stats ────────────────────────────
    stats = controller.get_stats()
    print(f"\n📊 Current Library Stats:")
    print(f"   Titles: {stats['total_titles']}")
    print(f"   Total Copies: {stats['total_copies']}")
    print(f"   Available: {stats['available']}")
    print(f"   Checked Out: {stats['checked_out']}")
    print(f"\n{'=' * 55}")
    print("🚀 Launching application...\n")

    # ── Launch GUI ────────────────────────────────────
    app = MainWindow(controller, qr_handler, printer_handler)
    app.run()

    # ── Cleanup on exit ───────────────────────────────
    print("\n🛑 Shutting down...")
    controller.close()
    print("✅Thank You & Goodbye!")


if __name__ == "__main__":
    main()