# printer.py
import os
import platform
import subprocess
import tempfile
import shutil


class PrinterHandler:
    """
    Handles printing of QR code labels for the library system.
    Supports Windows, macOS, and Linux.
    """

    def __init__(self):
        self.system = platform.system()
        self.temp_dir = tempfile.gettempdir()

    # ─── List Available Printers ─────────────────────

    def list_printers(self):
        """
        Return a list of available printer names.
        """
        try:
            if self.system == "Windows":
                import win32print
                printers = []
                for printer in win32print.EnumPrinters(
                    win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS
                ):
                    printers.append(printer[2])  # printer[2] = printer name
                return printers

            elif self.system == "Darwin":  # macOS
                result = subprocess.run(
                    ["lpstat", "-p", "-d"],
                    capture_output=True, text=True
                )
                printers = []
                for line in result.stdout.splitlines():
                    if "printer" in line.lower():
                        name = line.split()[1]
                        printers.append(name)
                return printers

            else:  # Linux
                result = subprocess.run(
                    ["lpstat", "-p", "-d"],
                    capture_output=True, text=True
                )
                printers = []
                for line in result.stdout.splitlines():
                    if "printer" in line.lower():
                        name = line.split()[1]
                        printers.append(name)
                return printers

        except ImportError:
            print("⚠️  win32print not available. Install: pip install pywin32")
            return []
        except Exception as e:
            print(f"⚠️  Could not list printers: {e}")
            return []

    def get_default_printer(self):
        """
        Get the name of the default printer.
        """
        try:
            if self.system == "Windows":
                import win32print
                return win32print.GetDefaultPrinter()

            elif self.system == "Darwin" or self.system == "Linux":
                result = subprocess.run(
                    ["lpstat", "-d"],
                    capture_output=True, text=True
                )
                if result.stdout:
                    # Output format: "system default destination: PRINTER_NAME"
                    parts = result.stdout.strip().split(": ")
                    if len(parts) > 1:
                        return parts[1]
            return None

        except Exception as e:
            print(f"⚠️  Could not get default printer: {e}")
            return None

    # ─── Print Image ─────────────────────────────────

    def print_image(self, image_path, printer_name=None, copies=1):
        """
        Print an image file.

        Args:
            image_path: Path to the image file.
            printer_name: Printer to use. Uses default if None.
            copies: Number of copies to print.

        Returns: (success: bool, message: str)
        """
        if not os.path.exists(image_path):
            return False, f"Image not found: {image_path}"

        # Resolve to absolute path
        image_path = os.path.abspath(image_path)

        try:
            if self.system == "Windows":
                return self._print_windows(image_path, printer_name, copies)
            elif self.system == "Darwin":
                return self._print_macos(image_path, printer_name, copies)
            else:
                return self._print_linux(image_path, printer_name, copies)

        except Exception as e:
            return False, f"Printing failed: {e}"

    def _print_windows(self, image_path, printer_name, copies):
        """Print on Windows using win32print and Pillow."""
        try:
            import win32print
            import win32ui
            from PIL import Image, ImageWin

            # ── Get printer ───────────────────────────
            if printer_name is None:
                printer_name = win32print.GetDefaultPrinter()

            if not printer_name:
                return False, "No printer specified and no default printer found."

            print(f"🖨️  Printing to: {printer_name}")

            # ── Open printer ──────────────────────────
            hprinter = win32print.OpenPrinter(printer_name)
            printer_info = win32print.GetPrinter(hprinter, 2)
            hdc = win32ui.CreateDC()
            hdc.CreatePrinterDC(printer_name)
            hdc.StartDoc(image_path)

            # ── Load image ────────────────────────────
            img = Image.open(image_path)
            img_width, img_height = img.size

            # Get printer page dimensions
            printable_area = hdc.GetDeviceCaps(110), hdc.GetDeviceCaps(111)  # HORZRES, VERTRES
            printer_dpi = hdc.GetDeviceCaps(88), hdc.GetDeviceCaps(90)  # LOGPIXELSX, LOGPIXELSY

            # Scale image to fit printable area
            max_width = printable_area[0]
            max_height = printable_area[1]

            scale = min(max_width / img_width, max_height / img_height)
            scaled_width = int(img_width * scale)
            scaled_height = int(img_height * scale)

            # ── Print each copy ───────────────────────
            for i in range(copies):
                hdc.StartPage()
                dib = ImageWin.Dib(img)
                dib.draw(
                    hdc.GetHandleOutput(),
                    (0, 0, scaled_width, scaled_height)
                )
                hdc.EndPage()

            hdc.EndDoc()
            hdc.DeleteDC()
            win32print.ClosePrinter(hprinter)

            return True, f"Printed {copies} copy(s) to '{printer_name}'"

        except ImportError:
            return self._print_fallback(image_path)

    def _print_macos(self, image_path, printer_name, copies):
        """Print on macOS using lp command."""
        try:
            cmd = ["lp"]

            if printer_name:
                cmd.extend(["-d", printer_name])

            cmd.extend(["-n", str(copies)])
            cmd.append(image_path)

            result = subprocess.run(cmd, capture_output=True, text=True)

            if result.returncode == 0:
                return True, f"Printed {copies} copy(s) successfully."
            else:
                return False, f"Print error: {result.stderr.strip()}"

        except FileNotFoundError:
            return self._print_fallback(image_path)

    def _print_linux(self, image_path, printer_name, copies):
        """Print on Linux using lp command."""
        return self._print_macos(image_path, printer_name, copies)

    def _print_fallback(self, image_path):
        """
        Fallback: open image in default viewer so user can print manually.
        """
        try:
            if self.system == "Windows":
                os.startfile(image_path)
            elif self.system == "Darwin":
                subprocess.run(["open", image_path])
            else:
                subprocess.run(["xdg-open", image_path])

            return True, (
                "Image opened in default viewer. "
                "Use File → Print to print manually."
            )
        except Exception as e:
            return False, f"Could not open image: {e}"

    # ─── Print Book Label ────────────────────────────

    def print_book_label(self, book_id, title="", author="",
                         qr_handler=None, printer_name=None, copies=1):
        """
        Generate and print a label for a book.

        Args:
            book_id: The book's ID.
            title: Book title (for label text).
            author: Book author (for label text).
            qr_handler: QRHandler instance. Creates one if None.
            printer_name: Target printer. Uses default if None.
            copies: Number of copies.

        Returns: (success: bool, message: str, label_path: str)
        """
        # ── Use provided QR handler or create one ─────
        if qr_handler is None:
            from qr_handler import QRHandler
            qr_handler = QRHandler()

        # ── Generate label ────────────────────────────
        success, label_path, msg = qr_handler.generate_qr_with_label(
            book_id, title, author
        )

        if not success:
            return False, msg, None

        # ── Print ─────────────────────────────────────
        success, print_msg = self.print_image(label_path, printer_name, copies)

        return success, print_msg, label_path

    # ─── Print Multiple Labels ────────────────────────

    def print_batch_labels(self, books, qr_handler=None, printer_name=None):
        """
        Print labels for multiple books at once.

        Args:
            books: List of (book_id, title, author) tuples.
            qr_handler: QRHandler instance.
            printer_name: Target printer.

        Returns: (success: bool, message: str)
        """
        if not books:
            return False, "No books provided."

        if qr_handler is None:
            from qr_handler import QRHandler
            qr_handler = QRHandler()

        printed = 0
        failed = 0

        for book_id, title, author in books:
            success, msg, _ = self.print_book_label(
                book_id, title, author,
                qr_handler=qr_handler,
                printer_name=printer_name,
                copies=1
            )
            if success:
                printed += 1
            else:
                failed += 1
                print(f"   ⚠️  Failed: {msg}")

        return True, f"Printed {printed} labels. {failed} failed."


# ─── Test ────────────────────────────────────────────
if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(__file__))

    from qr_handler import QRHandler

    printer = PrinterHandler()
    qr = QRHandler()

    print("=== Printer Handler Test ===\n")

    # ── List printers ────────────────────────────────
    print("1. Available printers:")
    printers = printer.list_printers()
    if printers:
        for p in printers:
            print(f"   🖨️  {p}")
    else:
        print("   (No printers found — will use fallback)")

    # ── Default printer ──────────────────────────────
    print(f"\n2. Default printer: {printer.get_default_printer() or 'None'}")

    # ── Generate a test label ────────────────────────
    print("\n3. Generating test label...")
    success, label_path, msg = printer.print_book_label(
        book_id=99,
        title="Test Book",
        author="Test Author",
        qr_handler=qr
    )
    print(f"   {msg}")
    print(f"   Label saved to: {label_path}")

    # ── Cleanup ──────────────────────────────────────
    print("\n4. Cleaning up...")
    deleted = qr.delete_qr(99)
    for f in deleted:
        print(f"   Deleted: {f}")

    print("\n✅ Printer Handler test complete!")