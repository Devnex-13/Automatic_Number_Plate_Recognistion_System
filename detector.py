import cv2
import numpy as np
import easyocr
import imutils
from datetime import datetime
import re

class PlateDetector:
    def __init__(self):
        self.reader = easyocr.Reader(['en'])
        self.last_detections = {}  # Store last detection times
        
    def preprocess_image(self, image):
        """Apply image preprocessing steps"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (5,5), 0)
        edged = cv2.Canny(blur, 50, 150)
        return edged

    def detect_vehicle_type(self, contour_area):
        """Classify vehicle based on plate contour area"""
        if contour_area < 4000:
            return "Bike"
        elif contour_area < 8000:
            return "Car"
        else:
            return "Truck"

    def find_plate_contours(self, edged):
        """Find potential license plate contours"""
        contours = cv2.findContours(edged.copy(), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        contours = imutils.grab_contours(contours)
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]
        
        plate_contour = None
        for contour in contours:
            perimeter = cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, 0.02 * perimeter, True)
            
            if len(approx) == 4:
                plate_contour = approx
                break
                
        return plate_contour

    def clean_plate_text(self, text):
        """Clean and validate plate text"""
        # Remove special characters and spaces
        cleaned = re.sub(r'[^A-Z0-9]', '', text.upper())
        # Validate if the cleaned text matches common plate patterns
        if len(cleaned) >= 5 and len(cleaned) <= 10:
            return cleaned
        return None

    def detect_plate(self, frame):
        """Main plate detection method"""
        height, width = frame.shape[:2]
        
        # Preprocess the image
        edged = self.preprocess_image(frame)
        
        # Find plate contours
        plate_contour = self.find_plate_contours(edged)
        
        if plate_contour is None:
            return None, None, None
            
        # Get the bounding box
        x, y, w, h = cv2.boundingRect(plate_contour)
        
        # Extract the plate region
        plate_region = frame[y:y+h, x:x+w]
        
        # Perform OCR
        results = self.reader.readtext(plate_region)
        
        if not results:
            return None, None, None
            
        # Get the text with highest confidence
        text = max(results, key=lambda x: x[2])[1]
        cleaned_text = self.clean_plate_text(text)
        
        if not cleaned_text:
            return None, None, None
            
        # Determine vehicle type
        vehicle_type = self.detect_vehicle_type(cv2.contourArea(plate_contour))
        
        # Check for duplicate detection
        current_time = datetime.now()
        if cleaned_text in self.last_detections:
            time_diff = (current_time - self.last_detections[cleaned_text]).total_seconds()
            if time_diff < 60:  # Less than 1 minute
                return None, None, None
                
        self.last_detections[cleaned_text] = current_time
        
        return cleaned_text, vehicle_type, (x,y,w,h)
