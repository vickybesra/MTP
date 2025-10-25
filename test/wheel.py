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

# Function to turn the motors right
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
    GPIO.output(IN3, GPIO.LOW)   # Front Right Wheel Stop
    GPIO.output(IN4, GPIO.LOW)   # Front Right Wheel Stop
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

    GPIO.output(IN5, GPIO.LOW)   # Rear Left Wheel Stop
    GPIO.output(IN6, GPIO.LOW)   # Rear Left Wheel Stop
    GPIO.output(ENC, GPIO.HIGH)   # Rear Left Wheel Enable


# Create Tkinter GUI
root = tk.Tk()
root.title("Motor Control")

# Create buttons
btn_forward = tk.Button(root, text="Forward")
btn_backward = tk.Button(root, text="Backward")
btn_right = tk.Button(root, text="Right")
btn_left = tk.Button(root, text="Left")
btn_stop = tk.Button(root, text="Stop")
btn_exit = tk.Button(root, text="Exit")

# Pack buttons into the GUI
btn_forward.pack(pady=10)
btn_backward.pack(pady=10)
btn_right.pack(pady=10)
btn_left.pack(pady=10)
btn_stop.pack(pady=10)
btn_exit.pack(pady=10)

# Bind the functions to button events
btn_forward.bind('<ButtonPress>', move_forward)
btn_forward.bind('<ButtonRelease>', stop_motor)

btn_backward.bind('<ButtonPress>', move_backward)
btn_backward.bind('<ButtonRelease>', stop_motor)

btn_right.bind('<ButtonPress>', turn_right)
btn_right.bind('<ButtonRelease>', stop_motor)

btn_left.bind('<ButtonPress>', turn_left)
btn_left.bind('<ButtonRelease>', stop_motor)

btn_stop.bind('<ButtonPress>', stop_motor)

# Exit the GUI when the exit button is pressed
btn_exit.config(command=root.destroy)

# Run Tkinter event loop
root.mainloop()

# Clean up GPIO on exit
GPIO.cleanup()
