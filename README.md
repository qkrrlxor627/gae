# SSARA - 시각장애인을 위한 안내용 4족 로봇 + 로봇개를 연동된 보호자용 시각장애인 모니터링앱

> 4족 보행 로봇이 시각장애인의 보행을 돕고, 보호자는 스마트폰으로 어디서든 시각장애인의 안정을 모니터링할 수 있는 통합 돌봄 플랫폼입니다.

<p>
  <img alt="ROS2" src="https://img.shields.io/badge/ROS2-Humble-22314E?logo=ros&logoColor=white">
  <img alt="Spring Boot" src="https://img.shields.io/badge/Spring%20Boot-4.0.1-6DB33F?logo=springboot&logoColor=white">
  <img alt="Vue" src="https://img.shields.io/badge/Vue-3.5-4FC08D?logo=vuedotjs&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white">
  <img alt="Jetson" src="https://img.shields.io/badge/Jetson-Orin%20Nano-76B900?logo=nvidia&logoColor=white">
  <img alt="Isaac Lab" src="https://img.shields.io/badge/Isaac%20Lab-2.3.0-76B900?logo=nvidia&logoColor=white">
</p>

---

## 📖 프로젝트 소개

- **안내견 복지 문제:** 모든 안내견이 안내견의 삶을 원하지 않으며, 훈련 탈락견이나 은퇴견의 복지 문제가 대두됨. 이를 로봇으로 대체하여 윤리적 문제 해결.
- **사회적 약자 케어:** 시각장애인의 보행 보조뿐만 아니라, 독거 어르신의 낙상 감지, 일정 관리, 말동무 등 능동적인 케어 필요.
- **기술적 도전:** 2족 보행의 불안정성을 보완하고, 바퀴형 로봇이 갈 수 없는 불규칙한 지형(연석, 계단 등)을 극복하기 위해 **4족 보행** 채택.

강화학습으로 학습시킨 보행 정책을 실제 로봇에 이식(sim2real)하는 것부터 웹 대시보드까지, **로봇 제어 · AI · 백엔드 · 프론트엔드**를 하나로 묶은 풀스택 프로젝트입니다.

> SSAFY 14기 팀 프로젝트 (팀 C101) · 원 저장소: SSAFY GitLab

---

## ✨ 주요 기능

### 🤖 로봇 자율 주행
- **VSLAM 실내 지도 작성** — RTAB-Map + Orbbec Astra Pro(RGB-D)로 3D 지도 생성
- **강화학습 보행** — Isaac Lab에서 평지/험지 보행 정책을 학습해 ONNX로 내보내고 실기 이식
- **좌표 기반 이동** — 지도에서 목적지를 찍으면 로봇이 자율 주행으로 이동
- **IMU 상태 추정** — MPU6050 기반 자세 추정 및 캘리브레이션

### 👁️ 인지 & 이상 감지
- **YOLOv8 객체 인식** — 반려견 추적, 신호등·정지선 인식
- **이상 상황 감지** — 낙상·장시간 부재 등을 판단해 활동 로그 기록 및 푸시 알림
- **실시간 영상 스트리밍** — MJPEG 카메라 스트림을 앱에서 바로 시청, 사진 촬영·녹화 지원

### 🗣️ AI 음성 비서
- **온디바이스 STT** — Whisper(tiny/base/small) 로컬 추론, 환각 필터링 적용
- **자연어 명령** — GMS(OpenAI Proxy)로 대화 처리, 음성으로 로봇 제어 및 장소 검색
- **TTS 응답** — 캐시 기반 음성 합성, espeak 폴백

### 📱 보호자 앱 (PWA)
- **홈 대시보드** — 로봇 온라인 상태, 배터리, 카메라, 위치를 한 화면에
- **위치 확인** — VSLAM 그리드맵 ↔ 카카오맵 토글, 역지오코딩으로 주소 표시
- **핵심 기록** — 촬영 사진·녹화 영상·이상 감지 이력 조회
- **FCM 푸시 알림** — 이상 감지 시 보호자에게 즉시 전송
- **부가 기능** — 건강관리, 커뮤니티, 메모, 공지사항

---

## 🏗 시스템 아키텍처

```
┌─────────────────────┐     ┌──────────────────┐     ┌─────────────────────┐     ┌──────────────────┐
│   로봇 (Jetson)     │     │  Mosquitto MQTT  │     │  Spring Backend     │     │  Frontend (Vue)  │
│   ROS2 Humble       │     │   1883 / 9001    │     │   :8080             │     │   :5173 (PWA)    │
└─────────────────────┘     └──────────────────┘     └─────────────────────┘     └──────────────────┘

  ROS2 Node ──publish──▶ MQTT tcp://1883 ──subscribe──▶ MqttService.java ──broadcast──▶ STOMP WebSocket
                          robot/pose                    Spring Integration             /topic/robot/*
                          robot/status
                          robot/activity

                        MQTT ws://9001 ─────────────────────────────────────────────▶ Frontend 직접 구독
                          robot/pose (저지연)                                          /gae/* (AI 비서)

  ROS2 Node ◀─subscribe── MQTT ◀──publish── MqttGateway ◀──REST API──────────────── Frontend 명령 전송
                          robot/cmd/vel                                               /api/robot/*
                          robot/cmd/nav
```

**메시지 채널**

| 구분 | 채널 | 용도 |
| --- | --- | --- |
| MQTT (로봇 → 서버) | `robot/pose` `robot/status` `robot/battery` `robot/activity` `robot/map` `robot/summary` | 위치·상태·배터리·이벤트·지도 |
| MQTT (서버 → 로봇) | `robot/cmd/vel` `robot/cmd/move` `robot/cmd/nav` | 속도·이동·목적지 명령 |
| MQTT (AI 비서) | `/gae/voice_to_web` `/gae/web_to_voice` `/gae/voice_to_map` `/gae/map_to_voice` | 음성 ↔ 웹 ↔ 지도 연동 |
| STOMP (서버 → 앱) | `/topic/robot/*` | 웹소켓 실시간 브로드캐스트 |

---

## 🛠 기술 스택

| 영역 | 스택 |
| --- | --- |
| **Robot** | ROS2 Humble · Python 3.10 · RTAB-Map · YOLOv8 · Whisper · Docker (`gae-system:v2.6`) |
| **Simulation / RL** | NVIDIA Isaac Sim 5.1.0 · Isaac Lab 2.3.0 · PyTorch · ONNX |
| **Backend** | Java 17 · Spring Boot 4.0.1 · Spring Security · JPA · PostgreSQL 15 · Spring Integration MQTT (Paho) · JWT · Firebase Admin SDK |
| **Frontend** | Vue 3.5 · Vite 7 · Pinia · Tailwind CSS 4 · mqtt.js · @stomp/stompjs · vite-plugin-pwa · Firebase |
| **Infra** | Docker · Docker Compose · Eclipse Mosquitto · Nginx |
| **Hardware** | NVIDIA Jetson Orin Nano · Orbbec Astra Pro (RGB-D) · MPU6050 IMU · DS3218MG 서보 ×12 · HC-SR04 · SpotMicro 프레임 |

---

## 📂 저장소 구조

```
.
├── gae_ws/              # ROS2 워크스페이스 — 로봇 본체 소프트웨어
│   ├── src/gae_hardware/    # IMU 드라이버·노드, 서보 기본 자세
│   ├── src/gae_control/     # IMU 상태 추정, sim2real 실행
│   ├── src/gae_perception/  # YOLO 추론, 낙상 판단, VSLAM 좌표 브릿지, 뎁스 변환
│   ├── src/gae_interface/   # Whisper STT, AI 음성 비서, MQTT 브릿지
│   ├── src/gae_msgs/        # 커스텀 메시지 정의
│   └── src/gae_bringup/     # 통합 launch 파일
│
├── rl_ws/               # 강화학습 워크스페이스 (Isaac Lab)
│   ├── docs/                # 학습·sim2real·하드웨어 문서
│   ├── scripts/             # 학습·재생·컨테이너 실행 스크립트
│   └── data/                # URDF/USD 로봇 에셋
│
├── backend/             # Spring Boot API 서버
│   └── src/main/java/com/gae/server/
│       ├── api/             # auth · member · robot · activity · notification · mqtt · proxy
│       ├── domain/          # 엔티티 및 리포지토리
│       └── global/          # 보안·JWT·설정·예외·스케줄러
│
├── frontend/            # Vue 3 PWA 보호자 앱
│   └── src/{views,components,stores,router}
│
├── aiot_GAE/            # YOLO 데이터셋, 시뮬레이션 보행 실험
├── dummies_ros2/        # ROS2 학습용 예제 워크스페이스
├── mosquitto/config/    # MQTT 브로커 설정
└── exec/porting.md      # 📘 포팅 매뉴얼 (환경변수·배포·시연 시나리오 전체)
```

---

## 🚀 시작하기

> 환경 변수, 외부 서비스 키 발급, 배포 주의사항 등 **자세한 내용은 [`exec/porting.md`](exec/porting.md)** 를 참고하세요.

### 1. Backend

```bash
cd backend
docker compose up -d                 # PostgreSQL 15
cp .env.example .env                 # DB 비밀번호, JWT 시크릿, Firebase 키 입력
./gradlew bootRun                    # → http://localhost:8080
```

### 2. Frontend

```bash
cd frontend
cp .env.example .env                 # API URL, MQTT IP, Firebase / Kakao / GMS 키 입력
npm ci
npm run dev                          # → http://localhost:5173
```

### 3. MQTT 브로커

```bash
docker run -d --name mosquitto -p 1883:1883 -p 9001:9001 \
  -v $(pwd)/mosquitto/config/mosquitto.conf:/mosquitto/config/mosquitto.conf \
  eclipse-mosquitto
```

### 4. 로봇 (Jetson)

```bash
cd gae_ws
./connect.sh                         # Docker 개발 컨테이너 접속
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release
source install/setup.bash
./camera_start.sh                    # 카메라 + ROS2 노드 실행
```

### 필요한 외부 서비스 키

| 서비스 | 용도 |
| --- | --- |
| Firebase (FCM) | 이상 감지 푸시 알림 |
| Kakao Map API | 로봇 위치 지도 표시, 역지오코딩 |
| GMS (SSAFY OpenAI Proxy) | AI 비서 자연어 처리 |
| Gmail SMTP | 이메일 인증, 비밀번호 재설정 |

---

## 👥 팀 구성

| 이름 | 담당 |
| --- | --- |
| **정지용** | ROS2 로봇 시스템 총괄 — 인지·제어 노드, VSLAM, Docker 개발 환경 구축 |
| **김태연** | AI 인지 & 음성 — YOLO 데이터셋·추론, Whisper STT, AI 음성 비서 |
| **박기택** | 웹 풀스택 — Spring Boot API 서버, Vue PWA 앱, MQTT/STOMP 연동 |
| **김경한** | 강화학습 보행 — Isaac Lab 학습 파이프라인, 정책 최적화, sim2real |
| **오충민** | 시뮬레이션 보행 환경 구성 및 검증 |
| **이수영** | 로봇 하드웨어 — 프레임 설계(STL), 센서 연동 |

---

## 📚 문서

| 문서 | 내용 |
| --- | --- |
| [`exec/porting.md`](exec/porting.md) | 포팅 매뉴얼 — 빌드·배포·환경변수·DB·시연 시나리오 |
| [`gae_ws/README.md`](gae_ws/README.md) | ROS2 통합 개발 환경 가이드 (Docker 기반) |
| [`rl_ws/README.md`](rl_ws/README.md) | 강화학습 파이프라인 개요 |
| [`rl_ws/docs/`](rl_ws/docs/) | Isaac Lab 학습, sim2real, 하드웨어 상세 문서 |
| [`gae_ws/docs/IKcontrol_workflow.md`](gae_ws/docs/IKcontrol_workflow.md) | 역기구학 제어 워크플로 |

---

## 📝 참고

- 저장소 용량 관리를 위해 100MB를 초과하는 산출물(VSLAM 포인트 클라우드 `.ply`, TensorBoard 로그)은 이관 과정에서 히스토리에서 제외했습니다. SLAM 실행 시 `gae_ws/src/gae_perception/config/maps/` 에 다시 생성됩니다.
