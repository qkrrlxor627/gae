import smbus2 as smbus
import time
import math

# =========================================================
# [1] 사용자 캘리브레이션 값 (User Offsets)
# 아까 구한 보정값을 적용해 영점을 잡습니다.
# =========================================================
AX_OFF = 248
AY_OFF = -23
AZ_OFF = -1799
GX_OFF = 607
GY_OFF = 291
GZ_OFF = 145

# =========================================================
# [2] MPU6050 센서 설정 (Setup)
# =========================================================
PWR_MGMT_1 = 0x6B
bus = smbus.SMBus(1)
address = 0x68

# 센서 잠 깨우기 (Sleep 모드 해제)
bus.write_byte_data(address, PWR_MGMT_1, 0)

# 2바이트(16비트) 데이터를 읽어서 정수로 변환하는 함수
def read_word_2c(reg):
    h = bus.read_byte_data(address, reg)
    l = bus.read_byte_data(address, reg+1)
    val = (h << 8) + l
    if (val >= 0x8000): return -((65535 - val) + 1)
    else: return val

# =========================================================
# [3] 변수 초기화
# =========================================================
roll = 0.0
pitch = 0.0
GYRO_WEIGHT = 0.96
ACCEL_WEIGHT = 1 - GYRO_WEIGHT

last_time = time.time()

print("----------------------------------------------------------")
print(" IMU Sensor Fusion Complete System Started")
print(" [Accel] 가속도 | [Gyro] 회전속도 | [Deg] 각도(도) | [Rad] 각도(라디안)")
print("----------------------------------------------------------")

try:
    while True:
        # --- [시간 계산] ---
        # 적분(Gyro 각도 계산)을 위해 이전 루프와의 시간 차이(dt)를 잽니다.
        current_time = time.time()
        dt = current_time - last_time
        last_time = current_time

        # --- [A] Raw 데이터 읽기 및 보정 (Offset 적용) ---
        # 센서에서 날것의 데이터를 읽고, 아까 구한 오차값(Offset)을 더해줍니다.
        ax_raw = read_word_2c(0x3B) + AX_OFF
        ay_raw = read_word_2c(0x3D) + AY_OFF
        az_raw = read_word_2c(0x3F) + AZ_OFF
        
        gx_raw = read_word_2c(0x43) + GX_OFF
        gy_raw = read_word_2c(0x45) + GY_OFF
        gz_raw = read_word_2c(0x47) + GZ_OFF

        # --- [B] 물리량 단위 변환 ---
        # 컴퓨터가 이해하는 숫자(LSB)를 사람이 이해하는 단위(g, deg/s)로 바꿉니다.
        
        # 1. 가속도(Accel): 중력(g) 단위로 변환 (1g = 16384)
        # -> 로봇이 '아래쪽'이 어디인지, 혹은 '충격'을 받았는지 알 수 있음
        Ax = ax_raw / 16384.0
        Ay = ay_raw / 16384.0
        Az = az_raw / 16384.0
        
        # 2. 자이로(Gyro): 초당 회전 각도(deg/s) 단위로 변환 (1d/s = 131)
        # -> 로봇이 '얼마나 빠르게 회전하고 있는지' 알 수 있음
        Gx = gx_raw / 131.0
        Gy = gy_raw / 131.0
        Gz = gz_raw / 131.0

        # --- [C] 각도 계산 (상보 필터 적용) ---
        
        # C-1. 가속도계만으로 계산한 각도 (정지 상태에서 정확함)
        # 삼각함수(atan2)를 이용해 중력 방향을 기준으로 기울기를 구합니다.
        roll_acc = math.atan2(Ay, Az) * 180 / math.pi
        pitch_acc = math.atan2(-Ax, math.sqrt(Ay*Ay + Az*Az)) * 180 / math.pi

        # C-2. 상보 필터 (Complementary Filter)
        # 자이로는 빠르지만 조금씩 틀어지고(Drift), 가속도계는 정확하지만 진동에 약합니다.
        # 이 둘을 96:4 비율로 섞어서 '빠르고 정확한' 각도를 만듭니다.
        # 공식: (0.96 * 자이로 예측값) + (0.04 * 가속도 측정값)
        # -> 추후 '적응형 필터' 적용
        roll = GYRO_WEIGHT * (roll + Gx * dt) + ACCEL_WEIGHT * roll_acc
        pitch = GYRO_WEIGHT * (pitch + Gy * dt) + ACCEL_WEIGHT * pitch_acc

        # --- [D] 라디안(Radian) 변환 ---
        # 로봇 제어 수학(역기구학)에서는 '도(Degree)' 대신 무조건 '라디안'을 씁니다.
        # 180도 = 3.14(PI) 라디안
        roll_rad = math.radians(roll)
        pitch_rad = math.radians(pitch)

        # =========================================================
        # [4] 데이터 출력 (사람이 보기 편하게 정리)
        # =========================================================
        # Ax, Ay, Az : 가속도 (1.00이 중력)
        # Roll, Pitch (Deg) : 우리가 보기 편한 각도 (도)
        # Roll, Pitch (Rad) : 나중에 로봇 코드에 넣을 각도 (라디안)
        
        print(f"Accel(g)[{Ax:.2f}, {Ay:.2f}, {Az:.2f}] | "
              f"Deg[{roll:5.1f}°, {pitch:5.1f}°] | "
              f"Rad[{roll_rad:5.3f}, {pitch_rad:5.3f}]")
        
        # 너무 빠르면 눈 아프니까 0.05초 대기 (20Hz)
        time.sleep(0.05)

except KeyboardInterrupt:
    print("\n시스템 종료.")