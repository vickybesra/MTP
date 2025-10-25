import cv2
import numpy as np

# Initialize the webcam (assuming it is the default camera with index 0)
cap = cv2.VideoCapture(0)

# Define the refined HSV range for the green crop rows
lower_green = np.array([40, 60, 40])  # Adjust these values as needed
upper_green = np.array([70, 255, 255])

def color_crop_row(image):
    # Convert the image to HSV color space
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Create a mask to isolate green pixels
    mask_green = cv2.inRange(hsv, lower_green, upper_green)

    return mask_green

try:
    while True:
        # Capture frame from the webcam
        ret, color_image = cap.read()
        if not ret:
            break

        # Step 1: Color-based Crop Row Detection
        mask_green = color_crop_row(color_image)

        # Step 2: Apply Canny edge detection
        edges = cv2.Canny(mask_green, 50, 150, apertureSize=3)

        # Step 3: Apply Hough Transform to detect lines between the rows
        hough_lines = cv2.HoughLines(edges, 1, np.pi / 180, 100, min_theta=np.pi / 4, max_theta=3 * np.pi / 4)

        # Draw the detected lines on the original image
        if hough_lines is not None:
            for line in hough_lines:
                rho, theta = line[0]
                a = np.cos(theta)
                b = np.sin(theta)
                x0 = a * rho
                y0 = b * rho
                x1 = int(x0 + 1000 * (-b))
                y1 = int(y0 + 1000 * (a))
                x2 = int(x0 - 1000 * (-b))
                y2 = int(y0 - 1000 * (a))
                cv2.line(color_image, (x1, y1), (x2, y2), (255, 0, 0), 2)

        # Draw straight lines on the crop rows
        contours, _ = cv2.findContours(mask_green, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Ignore small contours
                cv2.drawContours(color_image, [contour], -1, (0, 255, 0), 2)

        # Display Crop Row Detection
        cv2.imshow("Crop Row Detection", color_image)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()



