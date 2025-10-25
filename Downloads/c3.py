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
        valid_contours = 0
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 100:  # Ignore small contours
                cv2.drawContours(color_image, [contour], -1, (0, 255, 0), 2)

                # Calculate the minimum enclosing rectangle for each contour
                rect = cv2.minAreaRect(contour)
                box = cv2.boxPoints(rect)
                box = np.int0(box)

                # Calculate the center of the rectangle
                center_rect = (box[0] + box[2]) // 2
                center_line += center_rect[0]
                valid_contours += 1

        # Calculate the midpoint between rows using valid contours
        if valid_contours > 0:
            center_line //= valid_contours

        # Step 6: Error Calculation
        setpoint = color_image.shape[1] // 2
        error = center_line - setpoint

        # Step 7: Control Loop (Proportional Control)
        Kp = 0.1  # Proportional gain
        velocity = Kp * error

        # Draw the centerline in red
        color_image = cv2.line(color_image, (center_line, 0), (center_line, color_image.shape[0]), (0, 0, 255), 2)

        # Display the images
        cv2.imshow("Color Mask Segmentation", mask_green)
        cv2.imshow("Crop Row Detection", color_image)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Stop the RealSense pipeline and close all OpenCV windows
    pipeline.stop()
    cv2.destroyAllWindows()

