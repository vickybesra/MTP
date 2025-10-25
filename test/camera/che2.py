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

    # Apply the mask to the original image
    result = cv2.bitwise_and(image, image, mask=mask_green)

    return result, mask_green

try:
    while True:
        # Capture frame from the webcam
        ret, color_image = cap.read()
        if not ret:
            break

        # Step 1: Color-based Crop Row Detection
        crop_row_image, color_mask_segmentation = color_crop_row(color_image)

        # Display Color Mask Segmentation
        cv2.imshow("Color Mask Segmentation", color_mask_segmentation)

        # Step 2: Convert to Grayscale
        gray_frame = cv2.cvtColor(crop_row_image, cv2.COLOR_BGR2GRAY)

        # Display Grayscale Image
        cv2.imshow("Grayscale Image", gray_frame)

        # Step 3: Apply Thresholding
        _, thresholded = cv2.threshold(gray_frame, 40, 255, cv2.THRESH_BINARY)

        # Display Thresholded Image
        cv2.imshow("Thresholded Image", thresholded)

        # Step 4: Find Contours
        contours, _ = cv2.findContours(thresholded, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Step 5: Draw Contours and Calculate Centerline
        center_lines = []
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Ignore small contours
                # Draw only one line per contour (row)
                x, y, w, h = cv2.boundingRect(contour)
                center_lines.append((x + x + w) // 2)

        # Draw centerline between rows
        if len(center_lines) >= 2:
            avg_center_line = sum(center_lines) // len(center_lines)
            color_image = cv2.line(color_image, (avg_center_line, 0), (avg_center_line, color_image.shape[0]), (0, 0, 255), 2)

        # Display the Crop Row Detection with Centerline
        cv2.imshow("Crop Row Detection", color_image)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

