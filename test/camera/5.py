import cv2
import numpy as np

# Initialize the webcam (assuming it is the default camera with index 0)
cap = cv2.VideoCapture(0)

# Define the HSV range for the green crop rows
lower_green = np.array([40, 60, 40])  # Adjust these values as needed
upper_green = np.array([70, 255, 255])

def color_crop_row(image):
    # Convert the image to HSV color space
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Create a mask to isolate green pixels
    mask_green = cv2.inRange(hsv, lower_green, upper_green)

    # Apply the mask to the original image
    result = cv2.bitwise_and(image, image, mask=mask_green)

    # Convert the color-segmented image to grayscale
    gray_result = cv2.cvtColor(result, cv2.COLOR_BGR2GRAY)

    return result, mask_green, gray_result

def calculate_error(center_line, image_width):
    setpoint = image_width // 2
    return center_line - setpoint

def proportional_control(error, Kp):
    return Kp * error

def hough_transform_and_visualization(edges, color_image):
    # Apply Hough Transform to detect lines between the rows
    hough_lines = cv2.HoughLines(edges, 1, np.pi / 180, 100, min_theta=np.pi / 4, max_theta=3 * np.pi / 4)

    # Draw the detected lines on the original image in blue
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

    return color_image

try:
    while True:
        # Capture frame from the webcam
        ret, color_image = cap.read()
        if not ret:
            break

        # Color-based Crop Row Detection
        crop_row_image, _, gray_segmentation = color_crop_row(color_image)

        # Edge Detection using Canny
        _, edges = cv2.threshold(gray_segmentation, 40, 255, cv2.THRESH_BINARY)
        edges = cv2.Canny(edges, 50, 150, apertureSize=3)

        # Visualization using Hough Transform
        result_image = hough_transform_and_visualization(edges, color_image)

        # Display the result
        cv2.imshow("Crop Row Detection", result_image)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

