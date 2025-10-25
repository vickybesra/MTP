import time
import matplotlib.pyplot as plt
from mpu6050 import mpu6050

# Initialize MPU6050
sensor = mpu6050(0x68)  # I2C address of MPU6050, default is 0x68

# Set up the matplotlib plot
plt.ion()  # Turn on interactive mode
fig, ax = plt.subplots(2, 1)

# Create lists to store sensor data
timestamps = []
accel_data = {'x': [], 'y': [], 'z': []}
gyro_data = {'x': [], 'y': [], 'z': []}

start_time = time.time()  # Start time for timestamp

try:
    while True:
        # Read accelerometer and gyroscope data
        accel = sensor.get_accel_data()
        gyro = sensor.get_rotation_data()

        # Calculate elapsed time
        current_time = time.time()
        elapsed_time = current_time - start_time

        # Store data
        timestamps.append(elapsed_time)
        accel_data['x'].append(accel['x'])
        accel_data['y'].append(accel['y'])
        accel_data['z'].append(accel['z'])
        gyro_data['x'].append(gyro['x'])
        gyro_data['y'].append(gyro['y'])
        gyro_data['z'].append(gyro['z'])

        # Display data
        formatted_time = time.strftime("%H:%M:%S", time.gmtime(elapsed_time))
        print(f"Elapsed Time: {formatted_time} | Accelerometer: {accel} | Gyroscope: {gyro}")

        # Update matplotlib plot
        ax[0].clear()
        ax[0].plot(timestamps, accel_data['x'], label='X')
        ax[0].plot(timestamps, accel_data['y'], label='Y')
        ax[0].plot(timestamps, accel_data['z'], label='Z')
        ax[0].set_title('Acceleration Data')
        ax[0].set_xlabel('Elapsed Time (s)')
        ax[0].set_ylabel('Acceleration (g)')
        ax[0].legend()

        ax[1].clear()
        ax[1].plot(timestamps, gyro_data['x'], label='X')
        ax[1].plot(timestamps, gyro_data['y'], label='Y')
        ax[1].plot(timestamps, gyro_data['z'], label='Z')
        ax[1].set_title('Gyroscope Data')
        ax[1].set_xlabel('Elapsed Time (s)')
        ax[1].set_ylabel('Angular Velocity (deg/s)')
        ax[1].legend()

        plt.tight_layout()
        plt.draw()
        plt.pause(0.1)

except KeyboardInterrupt:
    pass

finally:
    plt.ioff()  # Turn off interactive mode
    plt.show()

