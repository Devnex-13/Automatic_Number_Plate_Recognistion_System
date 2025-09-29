import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import cv2, numpy as np, easyocr, imutils, os, sqlite3, re
from PIL import Image, ImageTk
from datetime import datetime

class Database:
    def __init__(self):
        self.conn = sqlite3.connect('vehicles.db')
        self.conn.execute('''CREATE TABLE IF NOT EXISTS vehicles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            plate_number TEXT NOT NULL,
            vehicle_type TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            location TEXT DEFAULT 'Nagpur')''')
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
        self.reader = easyocr.Reader(['en'], gpu=True)
        self.last_detections = {}
        
    def detect_plate(self, frame):
        try:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            bfilter = cv2.bilateralFilter(gray, 11, 17, 17)
            edged = cv2.Canny(bfilter, 30, 200)
            keypoints = cv2.findContours(edged.copy(), cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
            contours = imutils.grab_contours(keypoints)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]
            
            for contour in contours:
                approx = cv2.approxPolyDP(contour, 0.018 * cv2.arcLength(contour, True), True)
                if len(approx) == 4:
                    x, y, w, h = cv2.boundingRect(approx)
                    plate_roi = frame[y:y+h, x:x+w]
                    results = self.reader.readtext(plate_roi)
                    
                    for (_, text, conf) in results:
                        if conf > 0.65:
                            plate_text = re.sub(r'[^A-Z0-9]', '', text.upper())
                            if 5 <= len(plate_text) <= 10:
                                current_time = datetime.now()
                                if plate_text in self.last_detections:
                                    if (current_time - self.last_detections[plate_text]).total_seconds() < 60:
                                        return None, None, None
                                self.last_detections[plate_text] = current_time
                                vehicle_type = "Bike" if w*h < 4000 else "Car" if w*h < 8000 else "Truck"
                                return plate_text, vehicle_type, (x,y,w,h)
            return None, None, None
        except Exception as e:
            print(f"Error in plate detection: {e}")
            return None, None, None

class VehicleRecognitionGUI:
    def __init__(self, root):
        self.root = root
        self.detector = PlateDetector()
        self.database = Database()
        self.camera = None
        self.is_camera_running = False
        self.setup_gui()

    def setup_gui(self):
        self.control_frame = ttk.Frame(self.root, padding=10)
        self.control_frame.pack(side=tk.LEFT, fill=tk.Y)
        self.display_frame = ttk.Frame(self.root)
        self.display_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.video_label = ttk.Label(self.display_frame)
        self.video_label.pack(padx=10, pady=10)
        
        buttons = [("Start Camera", self.start_camera), ("Stop Camera", self.stop_camera),
                  ("Process Image", self.process_single_image), ("View Database", self.show_database),
                  ("Clear Database", self.clear_database), ("Exit", self.quit_application)]
        
        for text, command in buttons:
            ttk.Button(self.control_frame, text=text, command=command).pack(fill=tk.X, pady=5)
        
        self.status_label = ttk.Label(self.control_frame, text="Ready")
        self.status_label.pack(pady=10)

    def update_frame(self):
        if self.is_camera_running and self.camera:
            ret, frame = self.camera.read()
            if ret:
                plate_text, vehicle_type, bbox = self.detector.detect_plate(frame)
                if all([plate_text, vehicle_type, bbox]):
                    x,y,w,h = bbox
                    cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
                    cv2.putText(frame, f"{plate_text}-{vehicle_type}", (x,y-10), 
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,255,0), 2)
                    self.database.insert_detection(plate_text, vehicle_type)
                
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                photo = ImageTk.PhotoImage(image=Image.fromarray(cv2.resize(frame, (800,600))))
                self.video_label.configure(image=photo)
                self.video_label.image = photo
                
            if self.is_camera_running:
                self.root.after(10, self.update_frame)

    def show_database(self):
        win = tk.Toplevel(self.root)
        win.title("Database Records")
        tree = ttk.Treeview(win, columns=('ID','Plate','Type','Time','Location'), show='headings')
        for col in tree['columns']:
            tree.heading(col, text=col)
        for record in self.database.get_all_records():
            tree.insert('', tk.END, values=record)
        tree.pack(fill=tk.BOTH, expand=True)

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

    def process_single_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Images","*.jpg *.jpeg *.png")])
        if file_path:
            frame = cv2.imread(file_path)
            if frame is not None:
                plate_text, vehicle_type, bbox = self.detector.detect_plate(frame)
                if all([plate_text, vehicle_type, bbox]):
                    self.database.insert_detection(plate_text, vehicle_type)
                    messagebox.showinfo("Detection", f"Plate: {plate_text}\nType: {vehicle_type}")

    def clear_database(self):
        if messagebox.askyesno("Confirm", "Clear database?"):
            self.database.clear_database()

    def quit_application(self):
        if messagebox.askyesno("Quit", "Exit application?"):
            self.stop_camera()
            self.root.quit()

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Vehicle Number Plate Recognition")
    root.geometry("1200x800")
    app = VehicleRecognitionGUI(root)
    root.mainloop()