from adafruit_servokit import ServoKit
import time

# PCA9685 (16채널)
kit = ServoKit(channels=16)

# ==========================================
# [중요] 데이터시트 스펙 적용 (4-2번 항목)
# ==========================================
# 모터에게 "너는 500~2500 사이의 신호를 받는 녀석이야"라고 알려줌
kit.servo[0].set_pulse_width_range(500, 2500)

print("--- DS3218MG (180도 버전) 0점 조절 ---")

try:
    # 1. 9도 (최소 위치) 확인
    print(">>> 90도로 이동 (Pulse: 1500)")
    kit.servo[0].angle = 90
    time.sleep(2)

    # 2. 0도 (중앙) 이동 -> 조립할 때 기준점!
    # 데이터시트 4-3번 Neutral position 1500과 일치하는지 확인
    print(">>> 0도(중앙)로 이동 (Pulse: 500)")
    kit.servo[0].angle = 0
    time.sleep(2)
    
    # 3. 0도로 복귀 후 종료
    print(">>> 90도로 복귀 및 고정")
    kit.servo[0].angle = 90
    time.sleep(1)
    
    print("설정 완료. 전원을 끄고 조립하세요.")

except Exception as e:
    print(f"에러: {e}")