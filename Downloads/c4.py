import cv2
import numpy as np
import pyrealsense2 as rs

# Configure the RealSense pipeline
pipeline = rs.pipeline()
config = rs.config()
config.enable_stream(rs.stream.color, 640, 480, rs.format.bgr8, 30)

# Start streaming with the configured pipeline
pipeline.start(config)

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
        # Wait for the next set of frames from the RealSense camera
        frames = pipeline.wait_for_frames()

        # Get the color frame
        color_frame = frames.get_color_frame()
        if not color_frame:
            continue

        # Convert the color frame to a NumPy array
        color_image = np.asanyarray(color_frame.get_data())

        # Step 1: Color-based Crop Row Detection
        crop_row_image, mask_green = color_crop_row(color_image)

        # Step 2: Convert to Grayscale
        gray_frame = cv2.cvtColor(crop_row_image, cv2.COLOR_BGR2GRAY)

        # Step 3: Apply Thresholding
        _, thresholded = cv2.threshold(gray_frame, 40, 255, cv2.THRESH_BINARY)

        # Step 4: Find Contours
        contours, _ = cv2.findContours(thresholded, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Step 5: Draw Contours and Calculate Centerline
        center_line = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Ignore small contours
                cv2.drawContours(color_image, [contour], -1, (0, 255, 0), 2)
                # Calculate the centerline using the bounding box
                x, y, w, h = cv2.boundingRect(contour)
                center_line += (x + x + w) // 2

        # Calculate the midpoint between rows
        if len(contours) > 0:
            center_line //= len(contours)

        # Step 6: Error Calculation
        setpoint = color_image.shape[1] // 2
        error = center_line - setpoint

        # Step 7: Control Loop (Proportional Control)
        Kp = 0.1  # Proportional gain
        velocity = Kp * error

        # Draw the mask segmentation
        cv2.imshow("Mask Segmentation", mask_green)

        # Draw the centerline in green
        green_row_segmentations_image = np.copy(crop_row_image)
        green_row_segmentations_image = cv2.line(green_row_segmentations_image, (center_line, 0), (center_line, green_row_segmentations_image.shape[0]), (0, 255, 0), 2)

        # Step 8: Apply Canny edge detection
        edges = cv2.Canny(thresholded, 50, 150, apertureSize=3)

        # Step 9: Apply Hough Transform to detect lines between the rows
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
                cv2.line(green_row_segmentations_image, (x1, y1), (x2, y2), (255, 0, 0), 2)

        # Display the images
        cv2.imshow("Crop Row Detection", color_image)
        cv2.imshow("Green Row Segmentations", green_row_segmentations_image)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Stop the RealSense pipeline and close all OpenCV windows
    pipeline.stop()
    cv2.destroyAllWindows()

