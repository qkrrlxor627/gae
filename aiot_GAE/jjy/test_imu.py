from mpu6050 import mpu6050
import time

# 센서 초기화 (주소 0x68)
sensor = mpu6050(0x68)

print("IMU 데이터 측정을 시작합니다. (Ctrl+C로 종료)")

try:
    while True:
        # 가속도 데이터 (m/s^2)
        accel_data = sensor.get_accel_data()
        # 자이로스코프 데이터 (deg/s)
        gyro_data = sensor.get_gyro_data()
        # 온도 데이터
        temp = sensor.get_temp()

        print(f"Accel: x={accel_data['x']:.2f}, y={accel_data['y']:.2f}, z={accel_data['z']:.2f}")
        print(f"Gyro:  x={gyro_data['x']:.2f}, y={gyro_data['y']:.2f}, z={gyro_data['z']:.2f}")
        print(f"Temp:  {temp:.2f} C")
        print("-" * 30)

        time.sleep(0.5)

except KeyboardInterrupt:
    print("\n측정을 종료합니다.")
    
#
# ------------------------------

# Accel: x=-5.46, y=-0.11, z=-7.34

# Gyro:  x=-4.88, y=-2.32, z=-1.20

# Temp:  27.97 C