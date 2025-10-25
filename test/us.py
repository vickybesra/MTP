import RPi.GPIO as GPIO
import time
import tkinter as tk

# Set up GPIO
GPIO.setmode(GPIO.BCM)

# Define GPIO pins for Ultrasonic Sensor
TRIG_PIN = 13  # Trigger pin of the ultrasonic sensor
ECHO_PIN = 26  # Echo pin of the ultrasonic sensor

# Define GPIO pins for Motor Driver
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

# Set up ultrasonic sensor pins
GPIO.setup(TRIG_PIN, GPIO.OUT)
GPIO.setup(ECHO_PIN, GPIO.IN)

# Set up motor control pins as output
motor_pins = [IN1, IN2, ENA, IN3, IN4, ENB, IN5, IN6, ENC, IN7, IN8, END]
for pin in motor_pins:
    GPIO.setup(pin, GPIO.OUT)

# Function to move the motors forward with reduced speed
def move_forward():
    # Increase the time the pins are low to reduce the speed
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
    # Adjust the time based on your motor speed requirement
    time.sleep(0.5)

# Function to move the motors backward with reduced speed
def move_backward():
    # Increase the time the pins are low to reduce the speed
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
    # Adjust the time based on your motor speed requirement
    time.sleep(0.5)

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
    time.sleep(0.2)
    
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
    time.sleep(0.2)
    
# Function to measure distance using the ultrasonic sensor
def get_distance():
    GPIO.output(TRIG_PIN, GPIO.HIGH)
    time.sleep(0.00001)
    GPIO.output(TRIG_PIN, GPIO.LOW)

    pulse_start = time.time()
    pulse_end = time.time()

    while GPIO.input(ECHO_PIN) == 0:
        pulse_start = time.time()

    while GPIO.input(ECHO_PIN) == 1:
        pulse_end = time.time()

    pulse_duration = pulse_end - pulse_start
    distance = (pulse_duration * 34300) / 2  # Speed of sound = 343 m/s

    return distance

# Function to update motor action based on distance
def update_motor_action():
    distance = get_distance()

    if distance <= 5:  # If obstacle is detected within 5 cm, move backward
        stop_motor()
        time.sleep(1)
        move_backward()
        time.sleep(1)
        stop_motor()
        time.sleep(1)
        turn_left()  # Take a left turn
        time.sleep(1)
        stop_motor()
        
    elif distance <= 10:  # If obstacle is detected within 10 cm, move backward for a short duration
        stop_motor()
        time.sleep(1)
        move_backward()
        time.sleep(0.5)  # Adjust the duration as needed
        stop_motor()
        
    elif distance <= 50:  # If obstacle is detected within 50 cm, take a left turn
        stop_motor()
        time.sleep(1)
        turn_left()
        time.sleep(1)
        stop_motor()
        
    else:  # Otherwise, move forward
        move_forward()

    # Schedule the next update after a short delay
    root.after(100, update_motor_action)

# Create Tkinter GUI
root = tk.Tk()
root.title("Motor Control")

# Create buttons
btn_forward = tk.Button(root, text="Forward", command=move_forward)
btn_backward = tk.Button(root, text="Backward", command=move_backward)
btn_right = tk.Button(root, text="Right", command=turn_right)
btn_left = tk.Button(root, text="Left", command=turn_left)
btn_stop = tk.Button(root, text="Stop", command=stop_motor)
btn_exit = tk.Button(root, text="Exit", command=root.destroy)

# Pack buttons into the GUI
btn_forward.pack(pady=10)
btn_backward.pack(pady=10)
btn_right.pack(pady=10)
btn_left.pack(pady=10)
btn_stop.pack(pady=10)
btn_exit.pack(pady=10)

# Start updating motor action based on distance
update_motor_action()

# Run Tkinter event loop
root.mainloop()

# Clean up GPIO on exit
GPIO.cleanup()

