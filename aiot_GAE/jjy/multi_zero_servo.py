from adafruit_servokit import ServoKit
import time

# PCA9685 (16채널)
kit = ServoKit(channels=16)

# ==========================================
# [수정] 현재 연결된 채널 번호 리스트
# 0, 1, 3, 4, 6, 12번 포트에 연결되어 있음
# ==========================================
targets = [0, 1, 3, 4, 6, 12]

print(f"--- 연결된 모터 {targets}번 테스트 (90 -> 0 -> 90) ---")

try:
    # 1. 초기 설정 (연결된 모터만 펄스폭 설정)
    print(">>> 설정 적용 중...")
    for i in targets:
        kit.servo[i].set_pulse_width_range(500, 2500)

    # 2. 90도 (중앙)로 이동
    print(">>> 1. 90도(중앙)로 이동")
    for i in targets:
        kit.servo[i].angle = 90
    time.sleep(2)

    # 3. 0도 (최소)로 이동
    print(">>> 2. 0도(최소)로 이동")
    for i in targets:
        kit.servo[i].angle = 0
    time.sleep(2)
    
    # 4. 다시 90도 (중앙)로 복귀
    print(">>> 3. 다시 90도로 복귀 및 고정")
    for i in targets:
        kit.servo[i].angle = 90
    time.sleep(1)
    
    print("\n테스트 완료!0, 1, 3, 4, 6, 12번 모터 확인 끝.")

except Exception as e:
    print(f"에러: {e}")