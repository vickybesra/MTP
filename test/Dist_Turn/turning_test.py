import cv2
import numpy as np
import RPi.GPIO as GPIO
import time
import math

# Set up GPIO
GPIO.setmode(GPIO.BCM)

# Define GPIO pins
# Front Left Wheel:   GPIO pins IN7, IN8, END
# Front Right Wheel:  GPIO pins IN3, IN4, ENB
# Rear Left Wheel:    GPIO pins IN5, IN6, ENC
# Rear Right Wheel:   GPIO pins IN1, IN2, ENA
IN1 = 22
IN2 = 23
ENA = 12

IN3 = 24
IN4 = 25
ENB = 6

IN5 = 19
IN6 = 20
ENC = 17

IN7 = 21
IN8 = 16
END = 4

# Set up motor control pins as output
motor_pins = [IN1, IN2, ENA, IN3, IN4, ENB, IN5, IN6, ENC, IN7, IN8, END]
for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)

# Function to move the motors forward
def move_forward():
    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)
    GPIO.output(ENA, GPIO.HIGH)

    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)
    GPIO.output(ENB, GPIO.HIGH)

    GPIO.output(IN5, GPIO.HIGH)
    GPIO.output(IN6, GPIO.LOW)
    GPIO.output(ENC, GPIO.HIGH)

    GPIO.output(IN7, GPIO.HIGH)
    GPIO.output(IN8, GPIO.LOW)
    GPIO.output(END, GPIO.HIGH)

# Function to move the motors backward
def move_backward():
    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)
    GPIO.output(ENA, GPIO.HIGH)

    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)
    GPIO.output(ENB, GPIO.HIGH)

    GPIO.output(IN5, GPIO.LOW)
    GPIO.output(IN6, GPIO.HIGH)
    GPIO.output(ENC, GPIO.HIGH)

    GPIO.output(IN7, GPIO.LOW)
    GPIO.output(IN8, GPIO.HIGH)
    GPIO.output(END, GPIO.HIGH)

# Function to stop the motors
def stop_motor():
    for pin in motor_pins:
        GPIO.output(pin, GPIO.LOW)

# Function to turn left
def turn_left():
    # Speed up left side for left turn
    GPIO.output(IN7, GPIO.HIGH)  # Front Left Wheel Forward
    GPIO.output(IN8, GPIO.LOW)   # Front Left Wheel Backward
    GPIO.output(END, GPIO.LOW)   # Front Left Wheel Enable

    GPIO.output(IN5, GPIO.HIGH)  # Rear Left Wheel Forward
    GPIO.output(IN6, GPIO.LOW)   # Rear Left Wheel Backward
    GPIO.output(ENC, GPIO.LOW)   # Rear Left Wheel Enable

    # Slow down right side for left turn
    GPIO.output(IN3, GPIO.HIGH)  # Front Right Wheel Forward
    GPIO.output(IN4, GPIO.LOW)   # Front Right Wheel Backward
    GPIO.output(ENB, GPIO.HIGH)  # Front Right Wheel Enable

    GPIO.output(IN1, GPIO.HIGH)  # Rear Right Wheel Forward
    GPIO.output(IN2, GPIO.LOW)   # Rear Right Wheel Backward
    GPIO.output(ENA, GPIO.HIGH)  # Rear Right Wheel Enable

# Function to turn right
def turn_right():
    # Speed up right side for right turn
    GPIO.output(IN3, GPIO.HIGH)  # Front Right Wheel Forward
    GPIO.output(IN4, GPIO.LOW)   # Front Right Wheel Backward
    GPIO.output(ENB, GPIO.LOW)   # Front Right Wheel Enable

    GPIO.output(IN1, GPIO.HIGH)  # Rear Right Wheel Forward
    GPIO.output(IN2, GPIO.LOW)   # Rear Right Wheel Backward
    GPIO.output(ENA, GPIO.LOW)   # Rear Right Wheel Enable

    # Slow down left side for right turn
    GPIO.output(IN7, GPIO.HIGH)  # Front Left Wheel Forward
    GPIO.output(IN8, GPIO.LOW)   # Front Left Wheel Backward
    GPIO.output(END, GPIO.HIGH)   # Front Left Wheel Enable

    GPIO.output(IN5, GPIO.HIGH)  # Rear Left Wheel Forward
    GPIO.output(IN6, GPIO.LOW)   # Rear Left Wheel Backward
    GPIO.output(ENC, GPIO.HIGH)   # Rear Left Wheel Enable

# Function to calculate differential speeds for turning
def calculate_differential_speeds(turning_diameter, direction):
    wheelbase = 12  # in cm
    wheel_radius = 3.5  # in cm
    motor_rated_speed = 100  # in RPM

    linear_velocity = (motor_rated_speed * 2 * math.pi * wheel_radius) / 60  # in cm/s

    if turning_diameter == 0:
        raise ValueError("Turning diameter cannot be zero.")
    
    turning_radius = turning_diameter / 2
    angular_velocity = linear_velocity / turning_radius  # in rad/s

    if direction == 'left':
        left_speed = angular_velocity * (turning_radius + (wheelbase / 2))  # in cm/s
        right_speed = angular_velocity * (turning_radius - (wheelbase / 2))  # in cm/s
    elif direction == 'right':
        left_speed = angular_velocity * (turning_radius - (wheelbase / 2))  # in cm/s
        right_speed = angular_velocity * (turning_radius + (wheelbase / 2))  # in cm/s
    else:
        raise ValueError("Invalid direction. Choose 'left' or 'right'.")

    return left_speed, right_speed

# Function to take turn
def take_turn(row_distance_mm):
    # Set turning diameter as the average row distance
    turning_diameter = row_distance_mm
    
    # Get direction based on the detected row
    direction = 'left'  # Example: Assume always turn left
    
    # Calculate differential speeds for turning
    left_speed, right_speed = calculate_differential_speeds(turning_diameter, direction)
    
    # Control the motors based on the differential speeds
    if direction == 'left':
        turn_left()
    elif direction == 'right':
        turn_right()

    # Print the calculated speeds
    print("Left wheel speed:", left_speed, "cm/s")
    print("Right wheel speed:", right_speed)

    # Wait for a short duration for the turn to complete
    time.sleep(2)  # Adjust as needed

    # Stop the motors after the turn
    stop_motor()

# Initialize the webcam (assuming it is the default camera with index 0)
cap = cv2.VideoCapture(0)

# Define the HSV range for the green crop rows
lower_green = np.array([40, 60, 40])  # Adjust these values as needed
upper_green = np.array([70, 255, 255])

# Known Pixel-to-Length Ratio
pixel_to_length_ratio = 0.72  # 1 pixel corresponds to 0.25 millimeters

try:
    last_row_distance_mm = 0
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

        # Draw contours and centroids on the original frame
        for cnt in contours:
            # Calculate centroid of the contour
            M = cv2.moments(cnt)
            if M["m00"] != 0:
                cX = int(M["m10"] / M["m00"])
                cY = int(M["m01"] / M["m00"])
                cv2.drawContours(frame, [cnt], -1, (0, 255, 0), 2)
                cv2.circle(frame, (cX, cY), 5, (0, 0, 255), -1)

        # Sort centroids by Y-coordinate
        centroids = sorted([(int(M["m10"] / M["m00"]), int(M["m01"] / M["m00"])) for M in [cv2.moments(cnt) for cnt in contours]], key=lambda x: x[1])

        # Draw horizontal lines between centroids of adjacent rows
        for i in range(len(centroids) - 1):
            if centroids[i][1] < centroids[i+1][1]:  # Ensuring the order of rows
                cv2.line(frame, (centroids[i][0], centroids[i][1] + (centroids[i+1][1] - centroids[i][1]) // 2), 
                         (centroids[i+1][0], centroids[i+1][1] - (centroids[i+1][1] - centroids[i][1]) // 2), 
                         (255, 0, 0), 2)

        # Check if there are at least two rows detected
        if len(centroids) >= 2:
            # Calculate the distance between the top and bottom rows in pixels
            row_distance_px = centroids[-1][1] - centroids[0][1]
            
            # Convert row distance from pixels to millimeters using the Pixel-to-Length Ratio
            row_distance_mm = row_distance_px * pixel_to_length_ratio

            # Display the distance between the rows
            print(f"Row Distance: {row_distance_mm:.2f} mm")

            # If the vehicle was previously turning, stop turning and move forward
            if last_row_distance_mm == 0:
                move_forward()

            # Store the current row distance for the next iteration
            last_row_distance_mm = row_distance_mm

        # If no rows are detected, indicating the end of the row, take a turn
        else:
            if last_row_distance_mm != 0:
                take_turn(last_row_distance_mm)
                last_row_distance_mm = 0  # Reset the last row distance

        # Display the frame
        cv2.imshow('Crop Row Detection', frame)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

finally:
    # Release the webcam and close all OpenCV windows
    cap.release()
    cv2.destroyAllWindows()

    # Clean up GPIO on exit
    GPIO.cleanup()



