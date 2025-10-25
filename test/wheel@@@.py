import RPi.GPIO as GPIO
import tkinter as tk

# Set up GPIO
GPIO.setmode(GPIO.BCM)

# Define GPIO pins
IN1 = 22
IN2 = 23
ENA = 12

IN3 = 24
IN4 = 25
ENB = 6

IN5 = 19
IN6 = 20
ENC = 17  # Changed from GPIO3 to GPIO17

IN7 = 21
IN8 = 16
END = 4

# Set up motor control pins as output
motor_pins = [IN1, IN2, ENA, IN3, IN4, ENB, IN5, IN6, ENC, IN7, IN8, END]
for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)

# Function to move the motors forward
def move_forward(event=None):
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
def move_backward(event=None):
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
def stop_motor(event=None):
    for pin in motor_pins:
        GPIO.output(pin, GPIO.LOW)

# Function to turn left
def turn_left(event=None):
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
def turn_right(event=None):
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


# Create Tkinter GUI
root = tk.Tk()
root.title("Motor Control")

# Function to move forward when up arrow key is pressed
def move_forward(event):
    move_forward()

# Function to move backward when down arrow key is pressed
def move_backward(event):
    move_backward()

# Function to turn left when left arrow key is pressed
def turn_left(event):
    turn_left()

# Function to turn right when right arrow key is pressed
def turn_right(event):
    turn_right()

# Function to stop the motor when 's' key is pressed
def stop_motor(event):
    stop_motor()

# Bind keys to corresponding functions
root.bind('<Up>', move_forward)
root.bind('<Down>', move_backward)
root.bind('<Left>', turn_left)
root.bind('<Right>', turn_right)
root.bind('s', stop_motor)

# Run Tkinter event loop
root.mainloop()

# Clean up GPIO on exit
GPIO.cleanup()

