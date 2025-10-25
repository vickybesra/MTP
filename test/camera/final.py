import cv2
import numpy as np

# Initialize variables for storing centerline coordinates
center_line_history = []

def detect_crop_rows(image):
    global center_line_history
    
    # Convert the image to HSV color space
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Define a refined range for green color in HSV
    lower_green = np.array([40, 60, 40])
    upper_green = np.array([70, 255, 255])

    # Create a mask to isolate green pixels
    mask_green = cv2.inRange(hsv, lower_green, upper_green)

    # Apply morphological operations to clean up the mask
    kernel = np.ones((5, 5), np.uint8)
    mask_green = cv2.morphologyEx(mask_green, cv2.MORPH_OPEN, kernel)
    mask_green = cv2.morphologyEx(mask_green, cv2.MORPH_CLOSE, kernel)

    # Find contours in the mask
    contours, _ = cv2.findContours(mask_green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Draw contours and calculate centerline
    center_line = None
    if len(contours) >= 2:  # If two or more rows are detected
        # Initialize a list to store centerline positions for the current frame
        center_line_positions = []
        
        for contour in contours:
            # Filter contours based on area to remove noise
            area = cv2.contourArea(contour)
            if area > 100:
                # Calculate bounding box
                x, y, w, h = cv2.boundingRect(contour)
                center_line_position = (x + x + w) // 2
                center_line_positions.append(center_line_position)
                
                # Draw contour
                cv2.drawContours(image, [contour], -1, (0, 255, 0), 2)
                
        # Calculate the centerline as the average position of the detected rows
        center_line = int(np.mean(center_line_positions))
        
        # Store the centerline position in history
        center_line_history.append(center_line)
        
        # If history exceeds 10 frames, remove the oldest entry
        if len(center_line_history) > 10:
            center_line_history.pop(0)
    
    elif len(center_line_history) > 0:  # If only one row is detected or no row is detected
        # Use the average centerline from history
        center_line = int(np.mean(center_line_history))
        
    return image, center_line

# Initialize webcam
cap = cv2.VideoCapture(0)

# Check if the webcam is opened successfully
if not cap.isOpened():
    print("Error: Couldn't open webcam.")
    exit()

try:
    while True:
        # Capture frame-by-frame
        ret, frame = cap.read()

        # If frame is not captured properly, continue to the next iteration
        if not ret:
            continue

        # Detect crop rows and centerline
        result, center_line = detect_crop_rows(frame)

        # Draw centerline if it's detected
        if center_line is not None:
            cv2.line(result, (center_line, 0), (center_line, result.shape[0]), (0, 0, 255), 2)

        # Display the resulting frame
        cv2.imshow('Crop Row Detection', result)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

