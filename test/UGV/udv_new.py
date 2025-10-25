import cv2
import time
import numpy as np
import RPi.GPIO as GPIO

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
    # Gradually reduce speed for left turn
    for i in range(50, 10, -5):  # Adjust the range and decrement value for desired speed reduction
        speed = i / 100.0
        GPIO.output(IN7, GPIO.HIGH)  # Front Left Wheel Forward
        GPIO.output(IN8, GPIO.LOW)   # Front Left Wheel Backward
        GPIO.output(END, GPIO.LOW)   # Front Left Wheel Enable
        GPIO.output(IN5, GPIO.HIGH)  # Rear Left Wheel Forward
        GPIO.output(IN6, GPIO.LOW)   # Rear Left Wheel Backward
        GPIO.output(ENC, GPIO.LOW)   # Rear Left Wheel Enable
        time.sleep(0.1)  # Adjust the sleep time for smooth speed transition

    # Slow down right side for left turn
    GPIO.output(IN3, GPIO.HIGH)  # Front Right Wheel Forward
    GPIO.output(IN4, GPIO.LOW)   # Front Right Wheel Backward
    GPIO.output(ENB, GPIO.HIGH)  # Front Right Wheel Enable
    GPIO.output(IN1, GPIO.HIGH)  # Rear Right Wheel Forward
    GPIO.output(IN2, GPIO.LOW)   # Rear Right Wheel Backward
    GPIO.output(ENA, GPIO.HIGH)  # Rear Right Wheel Enable

# Function to turn right
def turn_right():
    # Gradually reduce speed for right turn
    for i in range(50, 10, -5):  # Adjust the range and decrement value for desired speed reduction
        speed = i / 100.0
        GPIO.output(IN3, GPIO.HIGH)  # Front Right Wheel Forward
        GPIO.output(IN4, GPIO.LOW)   # Front Right Wheel Backward
        GPIO.output(ENB, GPIO.LOW)   # Front Right Wheel Enable
        GPIO.output(IN1, GPIO.HIGH)  # Rear Right Wheel Forward
        GPIO.output(IN2, GPIO.LOW)   # Rear Right Wheel Backward
        GPIO.output(ENA, GPIO.LOW)   # Rear Right Wheel Enable
        time.sleep(0.1)  # Adjust the sleep time for smooth speed transition

    # Slow down left side for right turn
    GPIO.output(IN7, GPIO.HIGH)  # Front Left Wheel Forward
    GPIO.output(IN8, GPIO.LOW)   # Front Left Wheel Backward
    GPIO.output(END, GPIO.HIGH)   # Front Left Wheel Enable
    GPIO.output(IN5, GPIO.HIGH)  # Rear Left Wheel Forward
    GPIO.output(IN6, GPIO.LOW)   # Rear Left Wheel Backward
    GPIO.output(ENC, GPIO.HIGH)   # Rear Left Wheel Enable


# Initialize the webcam (assuming it is the default camera with index 0)
cap = cv2.VideoCapture(0)

# Define the HSV range for the green crop rows
lower_green = np.array([40, 60, 40])  # Adjust these values as needed
upper_green = np.array([70, 255, 255])

# Function to detect crop rows based on color
def color_crop_row(image):
    # Convert the image to HSV color space
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Create a mask to isolate green pixels
    mask_green = cv2.inRange(hsv, lower_green, upper_green)

    # Apply the mask to the original image
    result = cv2.bitwise_and(image, image, mask=mask_green)

    return result, mask_green

# Define the width of the vehicle in centimeters
vehicle_width_cm = 16

try:
    while True:
        # Capture frame from the webcam
        ret, color_image = cap.read()
        if not ret:
            break

        # Step 1: Color-based Crop Row Detection
        crop_row_image, mask_green = color_crop_row(color_image)

        # Step 2: Determine if the vehicle should move forward, backward, or stop
        # If no green crop is detected in the center region, move forward
        start_col = (color_image.shape[1] - vehicle_width_cm * 10) // 2
        end_col = start_col + vehicle_width_cm * 10
        if np.sum(mask_green[:, start_col:end_col]) == 0:
            move_forward()
        else:
            # Take a turn (left or right) if green crop is detected in the center
            if np.sum(mask_green[:, start_col:end_col]) > 100:  # Adjust threshold as neededs
                turn_left()
            else:
                turn_right()

        # Display Crop Row Detection
        cv2.imshow("Crop Row Detection", color_image)

        # Display Color Mask Segmentation
        cv2.imshow("Color Mask Segmentation", mask_green)

        # Step 3: Convert to Grayscale
        gray_frame = cv2.cvtColor(crop_row_image, cv2.COLOR_BGR2GRAY)

        # Display Grayscale Image
        cv2.imshow("Grayscale Image", gray_frame)

        # Step 4: Apply Canny edge detection only to green crop rows
        edges = cv2.Canny(gray_frame, 50, 150, apertureSize=3)

        # Step 5: Find contours on the edges
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        # Draw contours on the color image
        cv2.drawContours(color_image, contours, -1, (0, 255, 0), 2)

        # Display Edges after Canny Edge Detection with Contours
        cv2.imshow("Canny Edges with Contours", color_image)

        # Break the loop if the 'Esc' key is pressed
        if cv2.waitKey(1) & 0xFF == 27:
            break

except KeyboardInterrupt:
    # Cleanup GPIO pins
    GPIO.cleanup()
    # Release the webcam
    cap.release()
    # Close all OpenCV windows
    cv2.destroyAllWindows()

finally:
    # Cleanup GPIO pins
    GPIO.cleanup()
    # Release the webcam
    cap.release()
    # Close all OpenCV windows
    cv2.destroyAllWindows()

