import RPi.GPIO as GPIO
import time
import matplotlib.pyplot as plt

# GPIO pins connected to the IR sensors
GPIO_PIN_FRONT = 18
GPIO_PIN_REAR = 5

# Number of sensor blinks per rotation
REVOLUTIONS_PER_ROTATION = 1

# Calibration factors for both sensors
CALIBRATION_FACTOR_FRONT = 0.227
CALIBRATION_FACTOR_REAR = 0.431

# Global variables for front wheel sensor
rev_count_front = 0
old_time_front = time.time()
rpm_values_front = []

# Global variables for rear wheel sensor
rev_count_rear = 0
old_time_rear = time.time()
rpm_values_rear = []

# Number of RPM values to average
NUM_VALUES_TO_AVERAGE = 5
rpm_values_to_average_front = []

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

def main():
    global rev_count_front, old_time_front, rpm_values_front
    global rev_count_rear, old_time_rear, rpm_values_rear
    global rpm_values_to_average_front

    GPIO.setmode(GPIO.BCM)
    GPIO.setup(GPIO_PIN_FRONT, GPIO.IN)
    GPIO.setup(GPIO_PIN_REAR, GPIO.IN)
    GPIO.add_event_detect(GPIO_PIN_FRONT, GPIO.RISING, callback=isr_front)
    GPIO.add_event_detect(GPIO_PIN_REAR, GPIO.RISING, callback=isr_rear)

    print("TACHOMETER")

    try:
        while True:
            time.sleep(1)
            # Calculate RPM for front wheel sensor
            old_time_front, rpm_front = calculate_rpm(rev_count_front, old_time_front, CALIBRATION_FACTOR_FRONT)
            rpm_values_to_average_front.append(rpm_front)
            if len(rpm_values_to_average_front) > NUM_VALUES_TO_AVERAGE:
                rpm_values_to_average_front = rpm_values_to_average_front[-NUM_VALUES_TO_AVERAGE:]
            avg_rpm_front = sum(rpm_values_to_average_front) / len(rpm_values_to_average_front)
            print("Front Wheel RPM:", avg_rpm_front)
            rpm_values_front.append(avg_rpm_front)
            rev_count_front = 0
            
            # Calculate RPM for rear wheel sensor
            old_time_rear, rpm_rear = calculate_rpm(rev_count_rear, old_time_rear, CALIBRATION_FACTOR_REAR)
            print("Rear Wheel RPM:", rpm_rear)
            rpm_values_rear.append(rpm_rear)
            rev_count_rear = 0
            
            # Plot the RPM graph for both sensors
            plt.plot(rpm_values_front, 'b-', label='Front Wheel')
            plt.plot(rpm_values_rear, 'r-', label='Rear Wheel')
            plt.xlabel('Time (s)')
            plt.ylabel('RPM')
            plt.title('RPM vs Time')
            plt.grid(True)
            plt.legend()
            plt.pause(1)  # Pause for 1 second
            plt.clf()     # Clear the plot for the next iteration
            
    except KeyboardInterrupt:
        GPIO.cleanup()
        print("Program terminated by user.")

if __name__ == "__main__":
    main()

