import RPi.GPIO as GPIO
import time
import matplotlib.pyplot as plt

# GPIO pins for sensors
GPIO_PIN_FRONT = 18
GPIO_PIN_REAR = 5

# Number of sensor blinks per rotation
REVOLUTIONS_PER_ROTATION = 1

# Calibration factors
CALIBRATION_FACTOR_FRONT = 0.2206
CALIBRATION_FACTOR_REAR = 0.3756
# Variables for front wheel
rev_count_front = 0
old_time_front = time.time()
rpm_values_front = []

# Variables for rear wheel
rev_count_rear = 0
old_time_rear = time.time()
rpm_values_rear = []

def isr_front(channel):
    global rev_count_front
    rev_count_front += 1

def isr_rear(channel):
    global rev_count_rear
    rev_count_rear += 1

def calculate_rpm(rev_count, old_time, calibration_factor):
    current_time = time.time()
    time_diff = current_time - old_time
    rotations = rev_count / REVOLUTIONS_PER_ROTATION
    rpm = (rotations / time_diff) * 60 * calibration_factor
    return current_time, rpm

def update_plot():
    plt.clf()
    plt.plot(rpm_values_front, 'b-', label='Front Wheel RPM')
    plt.plot(rpm_values_rear, 'r-', label='Rear Wheel RPM')
    plt.title('Front and Rear Wheel RPM vs Time')
    plt.xlabel('Time (s)')
    plt.ylabel('RPM')
    plt.legend()
    plt.grid(True)
    plt.pause(0.01)

def main():
    global rev_count_front, old_time_front, rpm_values_front
    global rev_count_rear, old_time_rear, rpm_values_rear

    GPIO.setmode(GPIO.BCM)

    # Setup GPIO pins
    GPIO.setup(GPIO_PIN_FRONT, GPIO.IN)
    GPIO.setup(GPIO_PIN_REAR, GPIO.IN)

    # Add event detection
    GPIO.add_event_detect(GPIO_PIN_FRONT, GPIO.RISING, callback=isr_front)
    GPIO.add_event_detect(GPIO_PIN_REAR, GPIO.RISING, callback=isr_rear)

    print("Collecting RPM data...")

    try:
        while True:
            # Calculate front wheel RPM
            old_time_front, rpm_front = calculate_rpm(rev_count_front, old_time_front, CALIBRATION_FACTOR_FRONT)
            rpm_values_front.append(rpm_front)
            rev_count_front = 0

            # Calculate rear wheel RPM
            old_time_rear, rpm_rear = calculate_rpm(rev_count_rear, old_time_rear, CALIBRATION_FACTOR_REAR)
            rpm_values_rear.append(rpm_rear)
            rev_count_rear = 0

            print(f"Front Wheel RPM: {rpm_front:.2f} | Rear Wheel RPM: {rpm_rear:.2f}")

            update_plot()
            time.sleep(1)

    except KeyboardInterrupt:
        GPIO.cleanup()
        print("Program terminated by user.")

if __name__ == "__main__":
    plt.figure(figsize=(12, 6))
    main()

