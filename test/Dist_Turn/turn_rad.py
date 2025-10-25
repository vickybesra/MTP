import math
import tkinter as tk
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
    # Vehicle specifications
    wheelbase = 12  # in cm
    wheel_radius = 3.5  # in cm
    motor_rated_speed = 100  # in RPM
    
    # Calculate linear velocity
    linear_velocity = (motor_rated_speed * 2 * math.pi * wheel_radius) / 60  # in cm/s
    
    # Calculate angular velocity
    turning_radius = turning_diameter / 2
    angular_velocity = linear_velocity / turning_radius  # in rad/s
    
    # Calculate differential speeds based on direction
    if direction == 'left':
        left_speed = angular_velocity * (turning_radius + (wheelbase / 2))  # in cm/s
        right_speed = angular_velocity * (turning_radius - (wheelbase / 2))  # in cm/s
    elif direction == 'right':
        left_speed = angular_velocity * (turning_radius - (wheelbase / 2))  # in cm/s
        right_speed = angular_velocity * (turning_radius + (wheelbase / 2))  # in cm/s
    else:
        raise ValueError("Invalid direction. Choose 'left' or 'right'.")
    
    return left_speed, right_speed

# Function to handle turn button click
def on_turn_click():
    # Set turning diameter to 30 cm
    turning_diameter = 30
    
    # Get direction from radio button
    direction = direction_var.get()  
    
    # Calculate differential speeds for turning
    left_speed, right_speed = calculate_differential_speeds(turning_diameter, direction)
    
    # Print the calculated speeds
    print("Left wheel speed:", left_speed, "cm/s")
    print("Right wheel speed:", right_speed)

    # Control the motors based on the differential speeds
    if direction == 'left':
        turn_left()
    elif direction == 'right':
        turn_right()

# Create Tkinter GUI
root = tk.Tk()
root.title("Motor Control")

# Create label and entry for turning diameter
turning_label = tk.Label(root, text="Turning Diameter (cm):")
turning_label.pack()

# Create radio buttons for direction
direction_var = tk.StringVar(value='left')  # Default direction is left
left_radio = tk.Radiobutton(root, text='Left', variable=direction_var, value='left')
left_radio.pack()
right_radio = tk.Radiobutton(root, text='Right', variable=direction_var, value='right')
right_radio.pack()

# Create button to initiate turn
turn_button = tk.Button(root, text="Turn", command=on_turn_click)
turn_button.pack()

# Run Tkinter event loop
root.mainloop()

# Clean up GPIO on exit
GPIO.cleanup()

