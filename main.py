# main.py
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.image import Image
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserIconView
from kivy.clock import Clock, mainthread
from kivy.core.image import Image as CoreImage
from kivy.base import EventLoop

from threading import Thread, Lock
from io import BytesIO
import cv2
import atexit

from utils.detector import detect_license_plate
from utils.file_logger import log_entry, read_log_entries


MIN_PLATE_LENGTH = 8


class LicensePlateApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', **kwargs)

        # --- IMAGE AREA ---
        self.image = Image(allow_stretch=True, keep_ratio=True, size_hint=(1, 0.8))

        # --- LABEL ---
        self.label = Label(
            text="No license plate detected yet.",
            size_hint=(1, 0.1),
            halign="center", valign="middle"
        )
        self.label.bind(size=self.label.setter('text_size'))

        # --- BUTTONS ---
        self.buttons_layout = BoxLayout(size_hint=(1, 0.1), spacing=5)
        self.choose_btn = Button(text="Choose Image", size_hint=(None, 1), width=120)
        self.camera_btn = Button(text="Use Camera", size_hint=(None, 1), width=120)
        self.capture_btn = Button(text="Capture", disabled=True, size_hint=(None, 1), width=120)
        self.logs_btn = Button(text="Show Logs", size_hint=(None, 1), width=120)

        self.choose_btn.bind(on_press=self.open_filechooser)
        self.camera_btn.bind(on_press=self.start_camera)
        self.capture_btn.bind(on_press=self.capture_frame)
        self.logs_btn.bind(on_press=self.show_logs)

        self.buttons_layout.add_widget(self.choose_btn)
        self.buttons_layout.add_widget(self.camera_btn)
        self.buttons_layout.add_widget(self.capture_btn)
        self.buttons_layout.add_widget(self.logs_btn)

        # --- ADD WIDGETS ---
        self.add_widget(self.image)
        self.add_widget(self.label)
        self.add_widget(self.buttons_layout)

        # --- CAMERA ---
        self.capture = None
        self.frame = None
        self.camera_running = False
        self.camera_thread = None
        self.lock = Lock()

        EventLoop.window.bind(on_close=self.on_app_close)
        atexit.register(self.stop_camera)

    # -----------------------------
    # CAMERA MANAGEMENT
    # -----------------------------
    def stop_camera(self):
        self.camera_running = False
        self.capture_btn.disabled = True
        with self.lock:
            if self.capture and self.capture.isOpened():
                self.capture.release()
                self.capture = None

    def start_camera(self, instance):
        self.restore_ui()
        self.stop_camera()
        self.capture = cv2.VideoCapture(0)
        if not self.capture or not self.capture.isOpened():
            self.label_update("Error: Could not access camera.")
            return
        self.camera_running = True
        self.capture_btn.disabled = False
        self.camera_thread = Thread(target=self.camera_loop, daemon=True)
        self.camera_thread.start()

    def camera_loop(self):
        while self.camera_running:
            ret, frame = self.capture.read()
            if not ret:
                continue
            with self.lock:
                self.frame = frame
            Clock.schedule_once(self.prepare_texture, 0)

    @mainthread
    def prepare_texture(self, dt):
        with self.lock:
            if self.frame is None:
                return
            frame_rgb = cv2.cvtColor(self.frame, cv2.COLOR_BGR2RGB)
            frame_resized = cv2.resize(frame_rgb, (960, 540))
            flipped = cv2.flip(frame_resized, 0)
            texture = CoreImage(bytes=flipped.tobytes(), size=(flipped.shape[1], flipped.shape[0]), colorfmt='rgb').texture
            self.image.texture = texture

    def capture_frame(self, instance):
        with self.lock:
            if self.frame is None:
                self.label_update("No frame to capture.")
                return
            cv2.imwrite("captured_frame.jpg", self.frame)
        Clock.schedule_once(lambda dt: self.display_and_detect("captured_frame.jpg"), 0)

    # -----------------------------
    # IMAGE SELECTION
    # -----------------------------
    def open_filechooser(self, instance):
        self.stop_camera()
        self.clear_widgets()
        self.chooser = FileChooserIconView(size_hint=(1, 0.9))
        self.chooser.bind(on_submit=self.load_image)
        self.add_widget(self.chooser)
        back_btn = Button(text="Back", size_hint=(1, 0.1))
        back_btn.bind(on_press=lambda x: self.restore_ui())
        self.add_widget(back_btn)

    def load_image(self, chooser, selection, touch):
        if selection:
            image_path = selection[0]
            self.chooser.unbind(on_submit=self.load_image)
            self.restore_ui()
            Clock.schedule_once(lambda dt: self.display_and_detect(image_path), 0)

    # -----------------------------
    # DETECTION
    # -----------------------------
    def display_and_detect(self, image_path):
        def process_image():
            try:
                annotated_img, detected_plates = detect_license_plate(image_path)

                # FILTER plates by MIN_PLATE_LENGTH
                filtered_plates = [
                    (txt, score, bbox) for (txt, score, bbox) in detected_plates
                    if isinstance(txt, str) and len(txt.strip()) >= MIN_PLATE_LENGTH
                ]

                # Log only filtered plates
                if filtered_plates:
                    for plate_text, score, bbox in filtered_plates:
                        try:
                            log_entry(plate_text.strip())
                        except Exception as e:
                            print(f"[WARN] Logging failed for {plate_text}: {e}")

                display_img = cv2.resize(annotated_img, (960, 540))
                display_img = cv2.cvtColor(display_img, cv2.COLOR_BGR2RGB)
                success, buffer = cv2.imencode('.png', display_img)
                if not success:
                    raise ValueError("Failed to encode image")
                data = BytesIO(buffer.tobytes())
                Clock.schedule_once(lambda dt: self.update_ui(data, filtered_plates), 0)
            except Exception as e:
                print(f"[ERROR] Detection failed: {e}")
                Clock.schedule_once(lambda dt: self.label_update("Detection failed."), 0)

        Thread(target=process_image, daemon=True).start()

    @mainthread
    def update_ui(self, data, detected_plates):
        try:
            core_img = CoreImage(data, ext='png')
            self.image.texture = core_img.texture
            if detected_plates:
                labels = [f"{txt} ({score:.2f})" for txt, score, bbox in detected_plates]
                self.label.text = "Detected: " + ", ".join(labels)
            else:
                self.label.text = "No plates detected"
        except Exception as e:
            print(f"[ERROR] UI update failed: {e}")

    def label_update(self, text):
        self.label.text = text

    def restore_ui(self):
        # Re-add main UI
        self.clear_widgets()
        self.add_widget(self.image)
        self.add_widget(self.label)
        self.add_widget(self.buttons_layout)

    # -----------------------------
    # LOGS
    # -----------------------------
    def show_logs(self, instance):
        from kivy.uix.scrollview import ScrollView
        from kivy.uix.gridlayout import GridLayout

        self.stop_camera()
        self.clear_widgets()
        # read_log_entries() should already contain only logged entries.
        log_entries = read_log_entries()
        scroll = ScrollView(size_hint=(1, 1))
        layout = GridLayout(cols=1, size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))
        for entry in log_entries:
            layout.add_widget(Label(text=entry, size_hint_y=None, height=30))
        scroll.add_widget(layout)
        self.add_widget(scroll)

        back_btn = Button(text="Back", size_hint=(1, 0.1))
        back_btn.bind(on_press=lambda x: self.restore_ui())
        self.add_widget(back_btn)

    # -----------------------------
    # APP CLOSE
    # -----------------------------
    def on_app_close(self, *args):
        self.stop_camera()
        return False


class LPApp(App):
    def build(self):
        return LicensePlateApp()


if __name__ == "__main__":
    LPApp().run()

