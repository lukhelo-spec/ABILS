# qr_handler.py
import qrcode
import cv2
import os
import time
import json

CONFIG_FILE = "camera_config.json"

class QRHandler:
    def __init__(self, save_dir="assets/qr_codes"):
        self.save_dir = save_dir
        os.makedirs(save_dir, exist_ok=True)
        self.camera_config = self._load_camera_config()

    # ---------- CAMERA CONFIGURATION ----------
    def _load_camera_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    return json.load(f)
            except:
                pass
        return {}

    def _save_camera_config(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump(self.camera_config, f, indent=2)

    def detect_cameras(self, max_cameras=5):
        available = []
        for i in range(max_cameras):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, _ = cap.read()
                if ret:
                    available.append(i)
                cap.release()
        return available

    def get_camera_name(self, cam_index):
        key = str(cam_index)
        if key in self.camera_config:
            return self.camera_config[key].get("name", f"Camera {cam_index}")
        return f"Camera {cam_index}"

    def get_camera_location(self, cam_index):
        key = str(cam_index)
        if key in self.camera_config:
            return self.camera_config[key].get("location", "")
        return ""

    def set_camera_name(self, cam_index, name, location=""):
        key = str(cam_index)
        self.camera_config[key] = {"name": name, "location": location}
        self._save_camera_config()

    def remove_camera_config(self, cam_index):
        key = str(cam_index)
        if key in self.camera_config:
            del self.camera_config[key]
            self._save_camera_config()

    def get_all_camera_info(self):
        detected = self.detect_cameras()
        info = []
        for idx in detected:
            info.append({
                "index": idx,
                "name": self.get_camera_name(idx),
                "location": self.get_camera_location(idx),
            })
        return info

    def test_camera(self, cam_index):
        cap = cv2.VideoCapture(cam_index)
        if cap.isOpened():
            ret, frame = cap.read()
            cap.release()
            return ret
        return False

    # ---------- QR GENERATION ----------
    def generate_qr(self, book_id, title="", isbn=""):
        if not book_id:
            return False, None, "Invalid book ID."
        try:
            qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M,
                               box_size=10, border=4)
            data = f"{book_id}|{title}|{isbn}"
            qr.add_data(data)
            qr.make(fit=True)
            qr_image = qr.make_image(fill_color="black", back_color="white")
            filename = f"book_{book_id}_qr.png"
            filepath = os.path.join(self.save_dir, filename)
            qr_image.save(filepath)
            return True, filepath, "QR code saved."
        except Exception as e:
            return False, None, f"QR generation failed: {e}"

    def generate_qr_with_label(self, book_id, title="", author="", isbn="", category=""):
        if not book_id:
            return False, None, "Invalid book ID."
        try:
            from PIL import Image, ImageDraw, ImageFont
            qr = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M,
                               box_size=8, border=2)
            data = f"{book_id}|{title}|{isbn}"
            qr.add_data(data)
            qr.make(fit=True)
            qr_image = qr.make_image(fill_color="black", back_color="white")
            qr_pil = qr_image.get_image()
            label_height = 80
            canvas = Image.new("RGB", (qr_pil.width, qr_pil.height + label_height), "white")
            canvas.paste(qr_pil, (0, 0))
            draw = ImageDraw.Draw(canvas)
            try:
                font = ImageFont.truetype("arial.ttf", 13)
                font_small = ImageFont.truetype("arial.ttf", 10)
            except:
                font = ImageFont.load_default()
                font_small = ImageFont.load_default()
            display_title = title[:28] + "..." if len(title) > 28 else title
            display_author = author[:28] + "..." if len(author) > 28 else author
            y = qr_pil.height + 3
            draw.text((5, y), f"ID: {book_id} | {category}", fill="black", font=font)
            draw.text((5, y + 18), display_title, fill="black", font=font_small)
            draw.text((5, y + 33), f"By: {display_author}", fill="black", font=font_small)
            draw.text((5, y + 48), f"ISBN: {isbn or 'N/A'}", fill="black", font=font_small)
            filename = f"book_{book_id}_label.png"
            filepath = os.path.join(self.save_dir, filename)
            canvas.save(filepath)
            return True, filepath, "Label saved."
        except Exception as e:
            return False, None, f"Label generation failed: {e}"

    # ---------- STANDARD QR SCAN (any QR) ----------
    def scan_from_webcam(self, max_cycles=2, switch_interval=15, camera_indices=None):
        cap = None
        try:
            if camera_indices is None:
                camera_indices = self.detect_cameras()
            if not camera_indices:
                return False, None, "No cameras detected."
            total_cameras = len(camera_indices)
            total_switches = total_cameras * max_cycles
            detector = cv2.QRCodeDetector()
            current_idx = 0
            cycle_count = 0
            switch_count = 0
            while switch_count < total_switches:
                cam_id = camera_indices[current_idx]
                if cap is not None:
                    cap.release()
                cap = cv2.VideoCapture(cam_id)
                if not cap.isOpened():
                    current_idx = (current_idx + 1) % total_cameras
                    switch_count += 1
                    continue
                if current_idx == 0 and switch_count > 0:
                    cycle_count += 1
                cam_name = self.get_camera_name(cam_id)
                start_time = time.time()
                while time.time() - start_time < switch_interval:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    data, _, _ = detector.detectAndDecode(frame)
                    if data:
                        cap.release()
                        cv2.destroyAllWindows()
                        return True, data, f"Scanned on {cam_name}: {data}"
                    remaining = switch_interval - int(time.time() - start_time)
                    cv2.rectangle(frame, (0, 0), (frame.shape[1], 70), (0, 0, 0), -1)
                    cv2.putText(frame, f"{cam_name} | Cycle {cycle_count+1}/{max_cycles}",
                                (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    cv2.putText(frame, f"Switching in: {remaining}s | Press 'q' to quit",
                                (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                    cv2.imshow("QR Scanner", frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q') or key == 27:
                        cap.release()
                        cv2.destroyAllWindows()
                        return False, None, "Cancelled by user."
                current_idx = (current_idx + 1) % total_cameras
                switch_count += 1
            cap.release()
            cv2.destroyAllWindows()
            return False, None, "No QR code detected."
        except Exception as e:
            if cap:
                cap.release()
            cv2.destroyAllWindows()
            return False, None, f"Scan error: {e}"

    # ---------- TARGETED SCAN (look for SPECIFIC book) ----------
    def scan_for_specific_book(self, target_book_id, switch_interval=15, camera_indices=None):
        cap = None
        try:
            if camera_indices is None:
                camera_indices = self.detect_cameras()
            if not camera_indices:
                return False, "", "", "No cameras detected."
            detector = cv2.QRCodeDetector()
            target_str = str(target_book_id)
            for cam_id in camera_indices:
                cam_name = self.get_camera_name(cam_id)
                cam_location = self.get_camera_location(cam_id)
                if cap is not None:
                    cap.release()
                cap = cv2.VideoCapture(cam_id)
                if not cap.isOpened():
                    continue
                start_time = time.time()
                while time.time() - start_time < switch_interval:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    data, _, _ = detector.detectAndDecode(frame)
                    if data:
                        parts = data.split("|")
                        scanned_id = parts[0] if parts else ""
                        if scanned_id == target_str:
                            cap.release()
                            cv2.destroyAllWindows()
                            return True, cam_name, data, f"Book found on {cam_name}!"
                    elapsed = int(time.time() - start_time)
                    remaining = switch_interval - elapsed
                    cv2.rectangle(frame, (0, 0), (frame.shape[1], 100), (0, 0, 0), -1)
                    cv2.putText(frame, f"LOOKING FOR: Book ID {target_book_id}", (10, 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    cv2.putText(frame, f"Camera: {cam_name} ({cam_location})", (10, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                    cv2.putText(frame, f"Time remaining: {remaining}s | Press 'q' to skip", (10, 75),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 0), 2)
                    cv2.imshow("Targeted Book Scanner", frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q') or key == 27:
                        cap.release()
                        cv2.destroyAllWindows()
                        return False, "", "", "Scan cancelled by user."
            cap.release()
            cv2.destroyAllWindows()
            return False, "", "", f"Book ID {target_book_id} not found on any camera."
        except Exception as e:
            if cap:
                cap.release()
            cv2.destroyAllWindows()
            return False, "", "", f"Scan error: {e}"

    # ---------- AUTO INVENTORY SCAN (UNIQUE TITLES ONLY) ----------
    def auto_inventory_scan(self, scan_duration=30, camera_indices=None, progress_callback=None):
        """Scan all cameras. Returns (found_books, unique_found_ids, message).
        Counts each book ID only ONCE per camera — unique titles, not copies."""
        cap = None
        try:
            if camera_indices is None:
                camera_indices = self.detect_cameras()
            if not camera_indices:
                return {}, set(), "No cameras detected."
            detector = cv2.QRCodeDetector()
            found_books = {}       # {cam_name: set of unique book_ids}
            all_found_ids = set()  # All unique book IDs found across all cameras
            total_cameras = len(camera_indices)
            for i, cam_id in enumerate(camera_indices):
                cam_name = self.get_camera_name(cam_id)
                cam_location = self.get_camera_location(cam_id)
                if progress_callback:
                    progress_callback(f"Scanning {cam_name} ({cam_location})...", i, total_cameras)
                if cap is not None:
                    cap.release()
                cap = cv2.VideoCapture(cam_id)
                if not cap.isOpened():
                    found_books[cam_name] = set()
                    continue
                found_books[cam_name] = set()
                start_time = time.time()
                while time.time() - start_time < scan_duration:
                    ret, frame = cap.read()
                    if not ret:
                        break
                    data, _, _ = detector.detectAndDecode(frame)
                    if data:
                        parts = data.split("|")
                        book_id = int(parts[0]) if parts and parts[0].isdigit() else None
                        if book_id:
                            found_books[cam_name].add(book_id)
                            all_found_ids.add(book_id)
                    elapsed = int(time.time() - start_time)
                    remaining = scan_duration - elapsed
                    cv2.rectangle(frame, (0, 0), (frame.shape[1], 90), (0, 0, 0), -1)
                    cv2.putText(frame, f"INVENTORY: {cam_name} ({cam_location})", (10, 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
                    cv2.putText(frame, f"Time remaining: {remaining}s", (10, 50),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 0), 2)
                    cv2.putText(frame, f"Unique titles found: {len(found_books[cam_name])}", (10, 75),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
                    cv2.putText(frame, f"Press 'q' to skip this camera", (10, 90),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.4, (200, 200, 200), 1)
                    cv2.imshow("Auto Inventory Scanner", frame)
                    key = cv2.waitKey(1) & 0xFF
                    if key == ord('q') or key == 27:
                        break
            cap.release()
            cv2.destroyAllWindows()
            if progress_callback:
                progress_callback("Inventory complete!", total_cameras, total_cameras)
            return found_books, all_found_ids, "Inventory scan complete."
        except Exception as e:
            if cap:
                cap.release()
            cv2.destroyAllWindows()
            return {}, set(), f"Inventory error: {e}"

    # ---------- UTILITY ----------
    def scan_from_image(self, image_path):
        if not os.path.exists(image_path):
            return False, None, "Image not found."
        try:
            detector = cv2.QRCodeDetector()
            img = cv2.imread(image_path)
            data, _, _ = detector.detectAndDecode(img)
            if data:
                return True, data, f"QR data: {data}"
            return False, None, "No QR code found."
        except Exception as e:
            return False, None, f"Error: {e}"

    def parse_qr_data(self, data):
        parts = data.split("|")
        book_id = int(parts[0]) if parts and parts[0].isdigit() else None
        title = parts[1] if len(parts) > 1 else ""
        isbn = parts[2] if len(parts) > 2 else ""
        return book_id, title, isbn

    def get_qr_path(self, book_id):
        return os.path.join(self.save_dir, f"book_{book_id}_qr.png")

    def get_label_path(self, book_id):
        return os.path.join(self.save_dir, f"book_{book_id}_label.png")

    def qr_exists(self, book_id):
        return os.path.exists(self.get_qr_path(book_id))

    def delete_qr(self, book_id):
        deleted = []
        for p in [self.get_qr_path(book_id), self.get_label_path(book_id)]:
            if os.path.exists(p):
                os.remove(p)
                deleted.append(p)
        return deleted