"""
Torsional Vibration Measurement System
-------------------------------------
Reads gyroscope (and accelerometer) data from Arduino via Serial
and computes torsional vibration of a rotating shaft.

Sensor example: MPU6050
Author: ChatGPT

How to use:
1. Install libraries:
   pip install pyserial numpy matplotlib
2. Set correct SERIAL_PORT below
3. Run: python torsional_vibration_arduino.py
"""

import serial
import numpy as np
import matplotlib.pyplot as plt
from collections import deque

# =============================
# USER SETTINGS
# =============================
SERIAL_PORT = 'COM3'      # Change to '/dev/ttyUSB0' or '/dev/ttyACM0' for Linux
BAUD_RATE = 115200
WINDOW_SIZE = 500         # Number of samples shown in plot

# =============================
# SERIAL INITIALIZATION
# =============================
ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
print("Connected to", SERIAL_PORT)

# =============================
# DATA BUFFERS
# =============================
time_buffer = deque(maxlen=WINDOW_SIZE)
gyro_z_buffer = deque(maxlen=WINDOW_SIZE)
theta_buffer = deque(maxlen=WINDOW_SIZE)

prev_time = None
theta = 0.0   # torsional angle (rad)

# =============================
# PLOT SETUP
# =============================
plt.ion()
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))

line_gyro, = ax1.plot([], [], label='Angular Velocity ωz (rad/s)')
line_theta, = ax2.plot([], [], label='Torsional Angle θ (rad)', color='r')

ax1.set_ylabel('Angular Velocity (rad/s)')
ax2.set_ylabel('Angular Displacement (rad)')
ax2.set_xlabel('Time (s)')

ax1.legend()
ax2.legend()

# =============================
# MAIN LOOP
# =============================
try:
    while True:
        raw_line = ser.readline().decode('utf-8').strip()
        if not raw_line:
            continue

        # Expected format:
        # time_ms,gyro_z,acc_x,acc_y,acc_z
        parts = raw_line.split(',')
        if len(parts) != 5:
            continue

        time_ms = float(parts[0])
        gyro_z = float(parts[1])

        time_s = time_ms / 1000.0

        if prev_time is not None:
            dt = time_s - prev_time
            theta += gyro_z * dt  # θ = ∫ ω dt

        prev_time = time_s

        time_buffer.append(time_s)
        gyro_z_buffer.append(gyro_z)
        theta_buffer.append(theta)

        # Update plots
        line_gyro.set_data(time_buffer, gyro_z_buffer)
        line_theta.set_data(time_buffer, theta_buffer)

        ax1.relim(); ax1.autoscale_view()
        ax2.relim(); ax2.autoscale_view()

        plt.pause(0.01)

except KeyboardInterrupt:
    print("\nProgram stopped by user")

finally:
    ser.close()
    print("Serial port closed")
