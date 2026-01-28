import smbus2 as smbus  # smbus2를 불러오지만 이름은 smbus로 씁니다
import time

# MPU6050 Registers
PWR_MGMT_1   = 0x6B
ACCEL_XOUT_H = 0x3B

bus = smbus.SMBus(1) # RPi 5 uses bus 1
address = 0x68       # Device address

# 센서 깨우기 (Sleep 모드 해제)
bus.write_byte_data(address, PWR_MGMT_1, 0)

def read_word_2c(reg):
    h = bus.read_byte_data(address, reg)
    l = bus.read_byte_data(address, reg+1)
    val = (h << 8) + l
    if (val >= 0x8000):
        return -((65535 - val) + 1)
    else:
        return val

print("Start reading MPU-6050...")
try:
    while True:
        acc_x = read_word_2c(0x3B)
        acc_y = read_word_2c(0x3D)
        acc_z = read_word_2c(0x3F)
        
        gyro_x = read_word_2c(0x43)
        gyro_y = read_word_2c(0x45)
        gyro_z = read_word_2c(0x47)
        
        # 보기 좋게 출력 (Raw 값)
        print(f"Ax:{acc_x:5d} Ay:{acc_y:5d} Az:{acc_z:5d} | Gx:{gyro_x:5d} Gy:{gyro_y:5d} Gz:{gyro_z:5d}")
        time.sleep(0.1)
except KeyboardInterrupt:
    print("\nStopped.")