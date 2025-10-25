import cv2
import numpy as np

# Initialize the webcam (assuming it is the default camera with index 0)
cap = cv2.VideoCapture(0)

# Define the HSV range for the green crop rows
lower_green = np.array([40, 60, 40])  # Adjust these values as needed
upper_green = np.array([70, 255, 255])

# Camera specifications
sensor_width_mm = 4.4  # Sensor width in mm
fov_degrees = 60  # Field of view in degrees
sensor_resolution_width = 1280  # Sensor resolution width

# Calculate the conversion factor from pixels to millimeters
fov_radians = np.radians(fov_degrees)
focal_length_mm = (sensor_resolution_width / 2) / np.tan(fov_radians / 2)
pixels_per_mm = sensor_resolution_width / sensor_width_mm

def merge_overlapping_rectangles(rectangles):
    merged_rectangles = []

    while rectangles:
        r1 = rectangles.pop(0)
        merged = True

        while merged:
            merged = False
            temp_rectangles = []

            for r2 in rectangles:
                if intersection_over_union(r1, r2) > 0.5:  # Threshold for overlap
                    r1 = merge_rectangles(r1, r2)
                    merged = True
                else:
                    temp_rectangles.append(r2)

            rectangles = temp_rectangles

        merged_rectangles.append(r1)

    return merged_rectangles

def intersection_over_union(rect1, rect2):
    # Calculate intersection rectangle
    x1 = max(rect1[0], rect2[0])
    y1 = max(rect1[1], rect2[1])
    x2 = min(rect1[0] + rect1[2], rect2[0] + rect2[2])
    y2 = min(rect1[1] + rect1[3], rect2[1] + rect2[3])

    # Calculate areas of rectangles and intersection
    area_intersection = max(0, x2 - x1) * max(0, y2 - y1)
    area_rect1 = rect1[2] * rect1[3]
    area_rect2 = rect2[2] * rect2[3]

    # Calculate union area
    area_union = area_rect1 + area_rect2 - area_intersection

    # Calculate intersection over union
    iou = area_intersection / area_union if area_union > 0 else 0

    return iou

def merge_rectangles(rect1, rect2):
    x = min(rect1[0], rect2[0])
    y = min(rect1[1], rect2[1])
    width = max(rect1[0] + rect1[2], rect2[0] + rect2[2]) - x
    height = max(rect1[1] + rect1[3], rect2[1] + rect2[3]) - y
    return (x, y, width, height)

try:
    while True:
        # Capture frame from the webcam
        ret, frame = cap.read()
        if not ret:
            break

        # Convert the frame to HSV color space
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)

        # Create a mask to isolate green pixels
        mask = cv2.inRange(hsv, lower_green, upper_green)

        # Find contours in the mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Filter out small contours (noise)
        contours = [cnt for cnt in contours if cv2.contourArea(cnt) > 100]

        # Create rectangles for each contour
        rectangles = [cv2.boundingRect(cnt) for cnt in contours]

        # Merge overlapping or close rectangles
        merged_rectangles = merge_overlapping_rectangles(rectangles)

        # Draw merged rectangles on the original frame
        for rect in merged_rectangles:
            x, y, w, h = rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Display the frame
        cv2.imshow('Crop Row Detection', frame)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

