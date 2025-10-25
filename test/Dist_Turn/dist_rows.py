import cv2
import numpy as np

# Initialize the webcam (assuming it is the default camera with index 0)
cap = cv2.VideoCapture(0)

# Define the HSV range for the green crop rows
lower_green = np.array([40, 60, 40])  # Adjust these values as needed
upper_green = np.array([70, 255, 255])

# Known Pixel-to-Length Ratio
pixel_to_length_ratio = 1.78  # 1 pixel corresponds to 1.78 millimeters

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

        # Sort centroids by Y-coordinate
        centroids = sorted([(int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"])) for M in [cv2.moments(cnt) for cnt in contours]], key=lambda x: x[1])

        # Draw contours and centroids on the original frame
        for cnt in contours:
            # Calculate centroid of the contour
            M = cv2.moments(cnt)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                cv2.circle(frame, (cX, cY), 5, (0, 0, 255), -1)

                # Draw vertical lines on each row (in yellow color)
                cv2.line(frame, (cX, 0), (cX, frame.shape[0]), (0, 255, 255), 2)

        # Draw horizontal lines between centroids of adjacent rows
        for i in range(len(centroids) - 1):
            if centroids[i][1] < centroids[i+1][1]:  # Ensuring the order of rows
                cv2.line(frame, (centroids[i][0], centroids[i][1] + (centroids[i+1][1] - centroids[i][1]) // 2), 
                         (centroids[i+1][0], centroids[i+1][1] - (centroids[i+1][1] - centroids[i][1]) // 2), 
                         (255, 0, 0), 2)

        # Draw a horizontal line between the midpoints of the top and bottom rows (for distance measurement)
        if len(centroids) >= 2:
            top_row_midpoint = (centroids[0][0], centroids[0][1] + (centroids[1][1] - centroids[0][1]) // 2)
            bottom_row_midpoint = (centroids[-2][0], centroids[-2][1] + (centroids[-1][1] - centroids[-2][1]) // 2)
            cv2.line(frame, top_row_midpoint, bottom_row_midpoint, (0, 255, 0), 2)

            # Calculate the distance between the top and bottom rows in pixels
            row_distance_px = centroids[-1][1] - centroids[0][1]
            
            # Convert row distance from pixels to millimeters using the Pixel-to-Length Ratio
            row_distance_mm = row_distance_px / pixel_to_length_ratio

            # Display the distance between the rows
            cv2.putText(frame, f"Row Distance: {row_distance_mm:.2f} mm", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

        # Display the frame
        cv2.imshow('Crop Row Detection', frame)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()


