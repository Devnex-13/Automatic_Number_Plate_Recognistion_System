import tkinter as tk
from tkinter import Image, ttk, filedialog, messagebox
import cv2
import easyocr
import sqlite3
import re
import time
from datetime import datetime
import imutils
import numpy as np

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('vehicles.db')
        self.conn.execute('''
        CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plate_number TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            location TEXT DEFAULT 'Nagpur');
        ''')
        self.conn.commit()

    def insert_detection(self, plate_number, vehicle_type, location="Nagpur"):
        self.conn.execute('INSERT INTO vehicles VALUES (NULL,?,?,?,?)', 
                         (plate_number, vehicle_type, datetime.now(), location))
        self.conn.commit()

    def get_all_records(self): 
        return self.conn.execute('SELECT * FROM vehicles ORDER BY timestamp DESC').fetchall()

    def clear_database(self):
        self.conn.execute('DELETE FROM vehicles')
        self.conn.execute('DELETE FROM sqlite_sequence WHERE name="vehicles"')
        self.conn.commit()

class PlateDetector:
    def __init__(self):
        self.reader = easyocr.Reader(['en'])
        self.last_detection = {}

    def adaptive_threshold(self, image):
        return cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)

    def canny_edge_detection(self, image):
        return cv2.Canny(image, 100, 200)

    def detect_plate(self, frame):
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        thresh = self.adaptive_threshold(gray)

        # Use morphological transformations to clean the image
        kernel = np.ones((3, 3), np.uint8)
        dilated = cv2.dilate(thresh, kernel, iterations=1)
        eroded = cv2.erode(dilated, kernel, iterations=1)

        contours, _ = cv2.findContours(eroded.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]

        plates = []
        for contour in contours:
            approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
            if len(approx) == 4:  # Number plate assumed to be rectangular
                x, y, w, h = cv2.boundingRect(approx)
                plate_roi = frame[y:y+h, x:x+w]
                plates.append((plate_roi, x, y, w, h))
        
        return plates

    def read_plate(self, plate_roi):
        result = self.reader.readtext(plate_roi)
        return result[0][1] if result else None

    def should_store_plate(self, plate_number):
        current_time = time.time()
        if plate_number in self.last_detection:
            last_time = self.last_detection[plate_number]
            if current_time - last_time < 60:
                return False  # Don't store plate if it's within the last 60 seconds
        self.last_detection[plate_number] = current_time
        return True

    def get_vehicle_type(self, w, h):
        # Replace this method with a pre-trained deep learning model for more accurate results
        area = w * h
        if area < 4000:
            return "Bike"
        elif area < 8000:
            return "Car"
        else:
            return "Truck"

class VehicleRecognitionGUI:
    def __init__(self, root):
        self.root = root
        self.database = Database()
        self.detector = PlateDetector()
        self.camera = None
        self.is_camera_running = False
        self.setup_gui()

    def setup_gui(self):
        self.control_frame = ttk.Frame(self.root, padding=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y)

        buttons = [
            ("Start Camera", self.start_camera), 
            ("Stop Camera", self.stop_camera),
            ("Start Video", self.start_video), 
            ("Insert Dataset", self.insert_dataset),
            ("View Database", self.show_database),
            ("Clear Database", self.clear_database),
            ("Exit", self.quit_application),
            ("Process Single Image", self.process_single_image)
        ]

        for text, command in buttons:
            ttk.Button(self.control_frame, text=text, command=command).pack(fill=tk.X, pady=5)

        self.status_label = ttk.Label(self.control_frame, text="Ready")
        self.status_label.pack(pady=10)

        self.display_frame = ttk.Frame(self.root)
        self.display_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.video_label = ttk.Label(self.display_frame)
        self.video_label.pack(padx=10, pady=10)

    def start_camera(self):
        if not self.is_camera_running:
            self.camera = cv2.VideoCapture(0)
            if self.camera.isOpened():
                self.is_camera_running = True
                self.update_frame()

    def stop_camera(self):
        self.is_camera_running = False
        if self.camera:
            self.camera.release()
        self.video_label.configure(image='')

    def start_video(self):
        video_path = filedialog.askopenfilename(filetypes=[("Video Files", "*.mp4 *.avi *.mov")])
        if video_path:
            self.camera = cv2.VideoCapture(video_path)
            if self.camera.isOpened():
                self.is_camera_running = True
                self.update_frame()

    def insert_dataset(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            for file_name in os.listdir(folder_path):
                if file_name.lower().endswith(('.jpg', '.jpeg', '.png')):
                    file_path = os.path.join(folder_path, file_name)
                    frame = cv2.imread(file_path)
                    plates = self.detector.detect_plate(frame)
                    for plate_roi, x, y, w, h in plates:
                        plate_text = self.detector.read_plate(plate_roi)
                        if plate_text and self.detector.should_store_plate(plate_text):
                            vehicle_type = self.detector.get_vehicle_type(w, h)
                            self.database.insert_detection(plate_text, vehicle_type)
            messagebox.showinfo("Dataset Insertion", "Dataset processed and stored in the database.")

    def show_database(self):
        win = tk.Toplevel(self.root)
        win.title("Database Records")
        tree = ttk.Treeview(win, columns=('ID', 'Plate', 'Type', 'Time', 'Location'), show='headings')
        for col in tree['columns']:
            tree.heading(col, text=col)
        for record in self.database.get_all_records():
            tree.insert('', tk.END, values=record)
        tree.pack(fill=tk.BOTH, expand=True)

    def clear_database(self):
        if messagebox.askyesno("Confirm", "Clear database?"):
            self.database.clear_database()

    def quit_application(self):
        if messagebox.askyesno("Quit", "Exit application?"):
            self.stop_camera()
            self.root.quit()

    def process_single_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png")])
        if file_path:
            frame = cv2.imread(file_path)
            plates = self.detector.detect_plate(frame)
            for plate_roi, x, y, w, h in plates:
                plate_text = self.detector.read_plate(plate_roi)
                if plate_text and self.detector.should_store_plate(plate_text):
                    vehicle_type = self.detector.get_vehicle_type(w, h)
                    self.database.insert_detection(plate_text, vehicle_type)
                    messagebox.showinfo("Detection", f"Plate: {plate_text}\nType: {vehicle_type}")

    def update_frame(self):
        if self.is_camera_running and self.camera:
            ret, frame = self.camera.read()
            if ret:
                plates = self.detector.detect_plate(frame)
                for plate_roi, x, y, w, h in plates:
                    plate_text = self.detector.read_plate(plate_roi)
                    if plate_text and self.detector.should_store_plate(plate_text):
                        vehicle_type = self.detector.get_vehicle_type(w, h)
                        self.database.insert_detection(plate_text, vehicle_type)
                        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
                        cv2.putText(frame, f"{plate_text} - {vehicle_type}", (x, y - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                photo = Image.PhotoImage(image=Image.fromarray(cv2.resize(frame, (800, 600))))
                self.video_label.configure(image=photo)
                self.video_label.image = photo

            if self.is_camera_running:
                self.root.after(10, self.update_frame)

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Vehicle Number Plate Recognition System")
    root.geometry("1200x800")
    app = VehicleRecognitionGUI(root)
    root.mainloop()