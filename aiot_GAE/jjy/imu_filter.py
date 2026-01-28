import smbus2 as smbus
import time
import math

# ---------------------------------------------------------
# [사용자 보정값] 아까 구한 값을 그대로 유지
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
bus = smbus.SMBus(1)
address = 0x68
bus.write_byte_data(address, PWR_MGMT_1, 0)

def read_word_2c(reg):
    h = bus.read_byte_data(address, reg)
    l = bus.read_byte_data(address, reg+1)
    val = (h << 8) + l
    if (val >= 0x8000): return -((65535 - val) + 1)
    else: return val

def get_data():
    # 1. Raw Data 읽기
    ax = read_word_2c(0x3B) + AX_OFF
    ay = read_word_2c(0x3D) + AY_OFF
    az = read_word_2c(0x3F) + AZ_OFF
    gx = read_word_2c(0x43) + GX_OFF
    gy = read_word_2c(0x45) + GY_OFF
    gz = read_word_2c(0x47) + GZ_OFF

    # 2. 물리량 변환
    # Accel -> g 단위
    # Gyro  -> degree/sec 단위
    return (ax / 16384.0, ay / 16384.0, az / 16384.0, 
            gx / 131.0,   gy / 131.0,   gz / 131.0)

# --- 변수 초기화 ---
roll = 0.0
pitch = 0.0
last_time = time.time()

print("Start 4-Legged Robot Attitude Estimation...")
print("Try tilting the sensor!")

try:
    while True:
        # 현재 시간 측정 (dt 계산용)
        current_time = time.time()
        dt = current_time - last_time
        last_time = current_time

        # 데이터 읽기
        ax, ay, az, gx, gy, gz = get_data()

        # 1. 가속도계로 계산한 각도 (정지 상태에서 정확)
        # Roll: X축 회전 (좌우 기울기) / Pitch: Y축 회전 (앞뒤 기울기)
        # atan2를 사용하여 -180 ~ 180도 표현
        roll_acc = math.atan2(ay, az) * 180 / math.pi
        pitch_acc = math.atan2(-ax, math.sqrt(ay*ay + az*az)) * 180 / math.pi

        # 2. 상보 필터 (Complementary Filter) 적용
        # 각도 = (0.96 * 자이로 기반 각도) + (0.04 * 가속도 기반 각도)
        # 비율은 로봇 진동 특성에 따라 조절 (보통 0.90 ~ 0.98 사용)
        
        # 자이로 적분: 현재 각도 += 회전속도 * 시간
        roll = 0.96 * (roll + gx * dt) + 0.04 * roll_acc
        pitch = 0.96 * (pitch + gy * dt) + 0.04 * pitch_acc

        # 출력 (소수점 1자리)
        print(f"Roll: {roll:6.1f}°  |  Pitch: {pitch:6.1f}°")
        
        # 너무 빠르면 보기 힘드니 약간 대기 (실제 로봇에선 없애거나 줄임)
        time.sleep(0.01)

except KeyboardInterrupt:
    print("\nStopped.")