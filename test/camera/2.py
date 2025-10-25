import cv2
import numpy as np

# Function to detect crop rows and stable centerline
def detect_crop_rows_hough(image):
    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Apply Canny edge detection
    edges = cv2.Canny(gray, 50, 150)

    # Apply Hough Transform to detect lines
    lines = cv2.HoughLines(edges, 1, np.pi / 180, threshold=100)

    # Check if lines were detected
    if lines is not None:
        # Filter lines based on slope or other criteria
        filtered_lines = [line[0] for line in lines if 0.5 < np.degrees(line[0][1]) < 1.0]
    else:
        # If no lines are detected, set filtered_lines to an empty list
        filtered_lines = []

    # Calculate the stable centerline between two rows
    if filtered_lines:
        # Extract the y-coordinates of the detected lines
        y_coordinates = np.array([line[1] for line in filtered_lines])

        # Calculate the mean y-coordinate as the centerline
        centerline_y = int(np.mean(y_coordinates))
    else:
        # If no lines are detected, set centerline_y to None
        centerline_y = None

    # Draw detected crop rows
    for rho, theta in filtered_lines:
        a = np.cos(theta)
        b = np.sin(theta)
        x0 = a * rho
        y0 = b * rho
        x1 = int(x0 + 1000 * (-b))
        y1 = int(y0 + 1000 * (a))
        x2 = int(x0 - 1000 * (-b))
        y2 = int(y0 - 1000 * (a))
        cv2.line(image, (x1, y1), (x2, y2), (0, 255, 0), 2)

    # Draw the stable centerline
    if centerline_y is not None:
        cv2.line(image, (0, centerline_y), (image.shape[1], centerline_y), (0, 0, 255), 2)

    return image

# Capture video from webcam
cap = cv2.VideoCapture(0)

try:
    while True:
        # Read a frame from the webcam
        ret, frame = cap.read()
        if not ret:
            break

        # Detect crop rows and stable centerline
        result = detect_crop_rows_hough(frame)

        # Display the result
        cv2.imshow("Crop Row Detection (Hough Transform)", result)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam
    cap.release()
    cv2.destroyAllWindows()



