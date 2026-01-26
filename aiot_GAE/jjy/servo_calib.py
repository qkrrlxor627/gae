import time
from adafruit_servokit import ServoKit

# PCA9685 드라이버 초기화 (16채널)
kit = ServoKit(channels=16)

print("--- 서보모터 테스트 시작 ---")

# 1. 테스트 움직임 (잘 연결됐나 확인)
print("0도로 이동...")
kit.servo[0].angle = 0
time.sleep(1)

print("180도로 이동...")
kit.servo[0].angle = 180
time.sleep(1)

# 2. 조립을 위한 90도 정렬 (가장 중요!)
print("중립(90도)으로 이동합니다.")
kit.servo[0].angle = 90
time.sleep(1)

print("--- 설정 완료 ---")
print("이제 전원을 끄지 말고(혹은 모터 축을 돌리지 말고) 이 상태에서 다리 부품을 조립하세요.")