import smbus2 as smbus
import time

# MPU6050 Registers
PWR_MGMT_1 = 0x6B
ACCEL_XOUT_H = 0x3B
GYRO_XOUT_H  = 0x43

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

print("---------------------------------------")
print(" MPU-6050 Calibration Starting... ")
print(" 센서를 절대 움직이지 마세요! (3초 대기)")
print("---------------------------------------")
time.sleep(3)

# 변수 초기화
ax_sum, ay_sum, az_sum = 0, 0, 0
gx_sum, gy_sum, gz_sum = 0, 0, 0
samples = 3000  # 샘플 개수 (많을수록 정확, VSLAM/보행용이므로 넉넉히)

print(f"Collecting {samples} samples...")

for i in range(samples):
    ax_sum += read_word_2c(ACCEL_XOUT_H)
    ay_sum += read_word_2c(0x3D)
    az_sum += read_word_2c(0x3F)
    
    gx_sum += read_word_2c(GYRO_XOUT_H)
    gy_sum += read_word_2c(0x45)
    gz_sum += read_word_2c(0x47)
    
    if i % 100 == 0:
        print(".", end="", flush=True)

print("\nCalculation complete!")

# 평균값 계산 (이게 현재 센서의 편향값입니다)
ax_avg = ax_sum // samples
ay_avg = ay_sum // samples
az_avg = az_sum // samples

gx_avg = gx_sum // samples
gy_avg = gy_sum // samples
gz_avg = gz_sum // samples

# 우리가 적용해야 할 Offset 계산
# Accel X, Y는 0이 되어야 하므로 (0 - 평균)
# Accel Z는 16384(1g)가 되어야 하므로 (16384 - 평균)
# Gyro는 모두 0이 되어야 함

ax_offset = 0 - ax_avg
ay_offset = 0 - ay_avg
az_offset = 16384 - az_avg 

gx_offset = 0 - gx_avg
gy_offset = 0 - gy_avg
gz_offset = 0 - gz_avg

print("\n======== [RESULT: OFFSETS] ========")
print(f"Accel Offsets: {ax_offset}, {ay_offset}, {az_offset}")
print(f"Gyro  Offsets: {gx_offset}, {gy_offset}, {gz_offset}")
print("===================================")
print("이 값을 복사해서 저장해두세요! 실제 코드에 적용해야 합니다.")