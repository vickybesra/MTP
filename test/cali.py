import RPi.GPIO as GPIO
import tkinter as tk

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

# Create Tkinter GUI
root = tk.Tk()
root.title("Wheel Calibration")

# Function to move the specified wheel forward
def move_forward(pin1, pin2, en_pin):
    GPIO.output(pin1, GPIO.HIGH)
    GPIO.output(pin2, GPIO.LOW)
    GPIO.output(en_pin, GPIO.HIGH)

# Function to move the specified wheel backward
def move_backward(pin1, pin2, en_pin):
    GPIO.output(pin1, GPIO.LOW)
    GPIO.output(pin2, GPIO.HIGH)
    GPIO.output(en_pin, GPIO.HIGH)

# Function to stop the specified wheel
def stop_wheel(en_pin):
    GPIO.output(en_pin, GPIO.LOW)

# Create buttons for each wheel
btn_front_left_forward = tk.Button(root, text="Front Left Forward")
btn_front_left_backward = tk.Button(root, text="Front Left Backward")
btn_front_left_stop = tk.Button(root, text="Front Left Stop")

btn_front_right_forward = tk.Button(root, text="Front Right Forward")
btn_front_right_backward = tk.Button(root, text="Front Right Backward")
btn_front_right_stop = tk.Button(root, text="Front Right Stop")

btn_rear_left_forward = tk.Button(root, text="Rear Left Forward")
btn_rear_left_backward = tk.Button(root, text="Rear Left Backward")
btn_rear_left_stop = tk.Button(root, text="Rear Left Stop")

btn_rear_right_forward = tk.Button(root, text="Rear Right Forward")
btn_rear_right_backward = tk.Button(root, text="Rear Right Backward")
btn_rear_right_stop = tk.Button(root, text="Rear Right Stop")

# Pack buttons into the GUI
btn_front_left_forward.grid(row=0, column=0)
btn_front_left_backward.grid(row=1, column=0)
btn_front_left_stop.grid(row=2, column=0)

btn_front_right_forward.grid(row=0, column=1)
btn_front_right_backward.grid(row=1, column=1)
btn_front_right_stop.grid(row=2, column=1)

btn_rear_left_forward.grid(row=0, column=2)
btn_rear_left_backward.grid(row=1, column=2)
btn_rear_left_stop.grid(row=2, column=2)

btn_rear_right_forward.grid(row=0, column=3)
btn_rear_right_backward.grid(row=1, column=3)
btn_rear_right_stop.grid(row=2, column=3)

# Bind functions to button events for each wheel
btn_front_left_forward.config(command=lambda: move_forward(IN7, IN8, END))
btn_front_left_backward.config(command=lambda: move_backward(IN7, IN8, END))
btn_front_left_stop.config(command=lambda: stop_wheel(END))

btn_front_right_forward.config(command=lambda: move_forward(IN3, IN4, ENB))
btn_front_right_backward.config(command=lambda: move_backward(IN3, IN4, ENB))
btn_front_right_stop.config(command=lambda: stop_wheel(ENB))

btn_rear_left_forward.config(command=lambda: move_forward(IN5, IN6, ENC))
btn_rear_left_backward.config(command=lambda: move_backward(IN5, IN6, ENC))
btn_rear_left_stop.config(command=lambda: stop_wheel(ENC))

btn_rear_right_forward.config(command=lambda: move_forward(IN1, IN2, ENA))
btn_rear_right_backward.config(command=lambda: move_backward(IN1, IN2, ENA))
btn_rear_right_stop.config(command=lambda: stop_wheel(ENA))

# Run Tkinter event loop
root.mainloop()

# Clean up GPIO on exit
GPIO.cleanup()

