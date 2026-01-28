import smbus2 as smbus
import time

# ---------------------------------------------------------
# [사용자 보정값 적용] 아까 구한 값을 여기에 넣었습니다.
# ---------------------------------------------------------
AX_OFF = 248
AY_OFF = -23
AZ_OFF = -1799

GX_OFF = 607
GY_OFF = 291
GZ_OFF = 145
# ---------------------------------------------------------

# MPU6050 Registers
PWR_MGMT_1 = 0x6B
ACCEL_XOUT_H = 0x3B

# Setup
bus = smbus.SMBus(1)
address = 0x68
bus.write_byte_data(address, PWR_MGMT_1, 0)

def read_word_2c(reg):
    h = bus.read_byte_data(address, reg)
    l = bus.read_byte_data(address, reg+1)
    val = (h << 8) + l
    if (val >= 0x8000):
        return -((65535 - val) + 1)
    else:
        return val

print("Start reading Calibrated Data...")
print("Look at Az (Should be approx 1.00 g)")

try:
    while True:
        # 1. Raw 데이터 읽기
        acc_x_raw = read_word_2c(0x3B)
        acc_y_raw = read_word_2c(0x3D)
        acc_z_raw = read_word_2c(0x3F)
        
        gyro_x_raw = read_word_2c(0x43)
        gyro_y_raw = read_word_2c(0x45)
        gyro_z_raw = read_word_2c(0x47)
        
        # 2. 보정값(Offset) 더하기
        acc_x_cal = acc_x_raw + AX_OFF
        acc_y_cal = acc_y_raw + AY_OFF
        acc_z_cal = acc_z_raw + AZ_OFF
        
        gyro_x_cal = gyro_x_raw + GX_OFF
        gyro_y_cal = gyro_y_raw + GY_OFF
        gyro_z_cal = gyro_z_raw + GZ_OFF
        
        # 3. 물리량으로 변환 (Scale Factor 나누기)
        # Accel: 16384 LSB = 1g
        # Gyro:  131 LSB = 1 deg/s
        
        Ax = acc_x_cal / 16384.0
        Ay = acc_y_cal / 16384.0
        Az = acc_z_cal / 16384.0
        
        Gx = gyro_x_cal / 131.0
        Gy = gyro_y_cal / 131.0
        Gz = gyro_z_cal / 131.0
        
        # 4. 출력 (소수점 2자리까지)
        print(f"Accel(g) [X:{Ax:.2f} Y:{Ay:.2f} Z:{Az:.2f}]  |  Gyro(d/s) [X:{Gx:.2f} Y:{Gy:.2f} Z:{Gz:.2f}]")
        
        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nStopped.")