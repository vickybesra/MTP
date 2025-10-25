import tkinter as tk
import RPi.GPIO as GPIO

# Suppress GPIO warnings
GPIO.setwarnings(False)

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

# Set up PWM for enable pins
PWM_FREQUENCY = 1000  # Hz
LEFT_PWM = GPIO.PWM(ENA, PWM_FREQUENCY)
RIGHT_PWM = GPIO.PWM(ENB, PWM_FREQUENCY)
REAR_LEFT_PWM = GPIO.PWM(ENC, PWM_FREQUENCY)
REAR_RIGHT_PWM = GPIO.PWM(END, PWM_FREQUENCY)
LEFT_PWM.start(0)
RIGHT_PWM.start(0)
REAR_LEFT_PWM.start(0)
REAR_RIGHT_PWM.start(0)

# Function to move the motors forward with a specified speed
def move_forward(speed):
    LEFT_PWM.ChangeDutyCycle(speed)
    RIGHT_PWM.ChangeDutyCycle(speed)
    REAR_LEFT_PWM.ChangeDutyCycle(speed)
    REAR_RIGHT_PWM.ChangeDutyCycle(speed)

    GPIO.output(IN1, GPIO.HIGH)
    GPIO.output(IN2, GPIO.LOW)

    GPIO.output(IN3, GPIO.HIGH)
    GPIO.output(IN4, GPIO.LOW)

    GPIO.output(IN5, GPIO.HIGH)
    GPIO.output(IN6, GPIO.LOW)

    GPIO.output(IN7, GPIO.HIGH)
    GPIO.output(IN8, GPIO.LOW)

# Function to move the motors backward with a specified speed
def move_backward(speed):
    LEFT_PWM.ChangeDutyCycle(speed)
    RIGHT_PWM.ChangeDutyCycle(speed)
    REAR_LEFT_PWM.ChangeDutyCycle(speed)
    REAR_RIGHT_PWM.ChangeDutyCycle(speed)

    GPIO.output(IN1, GPIO.LOW)
    GPIO.output(IN2, GPIO.HIGH)

    GPIO.output(IN3, GPIO.LOW)
    GPIO.output(IN4, GPIO.HIGH)

    GPIO.output(IN5, GPIO.LOW)
    GPIO.output(IN6, GPIO.HIGH)

    GPIO.output(IN7, GPIO.LOW)
    GPIO.output(IN8, GPIO.HIGH)

# Function to stop the motors
def stop_motor():
    for pin in motor_pins:
        GPIO.output(pin, GPIO.LOW)
    LEFT_PWM.ChangeDutyCycle(0)
    RIGHT_PWM.ChangeDutyCycle(0)
    REAR_LEFT_PWM.ChangeDutyCycle(0)
    REAR_RIGHT_PWM.ChangeDutyCycle(0)

# Function to turn right with a specified speed
def turn_right(speed):
    LEFT_PWM.ChangeDutyCycle(speed)
    REAR_LEFT_PWM.ChangeDutyCycle(speed)

    RIGHT_PWM.ChangeDutyCycle(speed * 0.5)  # Slow down right side
    REAR_RIGHT_PWM.ChangeDutyCycle(speed * 0.5)

    GPIO.output(IN7, GPIO.HIGH)  # Front Left Wheel Forward
    GPIO.output(IN8, GPIO.LOW)   # Front Left Wheel Backward
    GPIO.output(END, GPIO.LOW)    # Front Left Wheel Enable

    GPIO.output(IN5, GPIO.HIGH)  # Rear Left Wheel Forward
    GPIO.output(IN6, GPIO.LOW)   # Rear Left Wheel Backward
    GPIO.output(ENC, GPIO.LOW)    # Rear Left Wheel Enable

    GPIO.output(IN3, GPIO.LOW)   # Front Right Wheel Forward
    GPIO.output(IN4, GPIO.HIGH)  # Front Right Wheel Backward
    GPIO.output(ENB, GPIO.HIGH)  # Front Right Wheel Enable

    GPIO.output(IN1, GPIO.LOW)   # Rear Right Wheel Forward
    GPIO.output(IN2, GPIO.HIGH)  # Rear Right Wheel Backward
    GPIO.output(ENA, GPIO.LOW)   # Rear Right Wheel Enable

# Function to turn left with a specified speed
def turn_left(speed):
    RIGHT_PWM.ChangeDutyCycle(speed)
    REAR_RIGHT_PWM.ChangeDutyCycle(speed)

    LEFT_PWM.ChangeDutyCycle(speed * 0.5)  # Slow down left side
    REAR_LEFT_PWM.ChangeDutyCycle(speed * 0.5)

    GPIO.output(IN3, GPIO.HIGH)  # Front Right Wheel Forward
    GPIO.output(IN4, GPIO.LOW)   # Front Right Wheel Backward
    GPIO.output(ENB, GPIO.LOW)    # Front Right Wheel Enable

    GPIO.output(IN1, GPIO.HIGH)  # Rear Right Wheel Forward
    GPIO.output(IN2, GPIO.LOW)   # Rear Right Wheel Backward
    GPIO.output(ENA, GPIO.LOW)    # Rear Right Wheel Enable

    GPIO.output(IN7, GPIO.LOW)   # Front Left Wheel Forward
    GPIO.output(IN8, GPIO.HIGH)  # Front Left Wheel Backward
    GPIO.output(END, GPIO.HIGH)   # Front Left Wheel Enable

    GPIO.output(IN5, GPIO.LOW)   # Rear Left Wheel Forward
    GPIO.output(IN6, GPIO.HIGH)  # Rear Left Wheel Backward
    GPIO.output(ENC, GPIO.HIGH)   # Rear Left Wheel Enable


# Create Tkinter GUI
root = tk.Tk()
root.title("Motor Control")

# Create label and entry for speed
speed_label = tk.Label(root, text="Speed (0-100):")
speed_label.pack()
speed_entry = tk.Entry(root)
speed_entry.pack()

# Function to handle button press
def on_button_press(action):
    speed = int(speed_entry.get())
    if action == "forward":
        move_forward(speed)
    elif action == "backward":
        move_backward(speed)
    elif action == "left":
        turn_left(speed)
    elif action == "right":
        turn_right(speed)

# Function to handle button release
def on_button_release(event):
    stop_motor()

# Create buttons for different actions
forward_button = tk.Button(root, text="Forward")
forward_button.bind("<ButtonPress>", lambda event: on_button_press("forward"))
forward_button.bind("<ButtonRelease>", on_button_release)
forward_button.pack()

backward_button = tk.Button(root, text="Backward")
backward_button.bind("<ButtonPress>", lambda event: on_button_press("backward"))
backward_button.bind("<ButtonRelease>", on_button_release)
backward_button.pack()

left_button = tk.Button(root, text="Left")
left_button.bind("<ButtonPress>", lambda event: on_button_press("left"))
left_button.bind("<ButtonRelease>", on_button_release)
left_button.pack()

right_button = tk.Button(root, text="Right")
right_button.bind("<ButtonPress>", lambda event: on_button_press("right"))
right_button.bind("<ButtonRelease>", on_button_release)
right_button.pack()

# Run Tkinter event loop
root.mainloop()

# Clean up GPIO on exit
GPIO.cleanup()



