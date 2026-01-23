from gpiozero import DistanceSensor
from time import sleep

# 사용자님 연결 설정: Echo=GPIO 21, Trig=GPIO 26
sensor = DistanceSensor(echo=21, trigger=26)

print("거리 측정을 시작합니다... (Ctrl+C로 종료)")

try:
    while True:
        # 거리 측정 (미터 -> 센티미터 변환)
        distance = sensor.distance * 100
        print(f"현재 거리: {distance:.1f} cm")
        sleep(1)

except KeyboardInterrupt:
    print("\n측정을 종료합니다.")