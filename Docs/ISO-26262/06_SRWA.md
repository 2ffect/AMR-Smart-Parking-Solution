
# 소프트웨어 안전 요구사항 및 아키텍처 (SWRA)

## 문서 이력

| 날짜       | 버전 | 작성자 | 설명       |
|------------|------|--------|------------|
| 2025-07-26 | 1.0  | 김석현 | 최초 작성  |

---

## 목차
1. SWRA의 목적  
2. 입력 문서  
3. 기술 안전 요구사항 요약  
4. SW 아키텍처 개요  
5. 소프트웨어 안전 요구사항(SWR)  

---

## SWRA의 목적

**본 문서는 ISO 26262 Part 6에 따라 작성한다.**   
기술 안전 요구사항(TSR)으로부터 소프트웨어 안전 요구사항(Software Safety Requirements, SWR)을 도출하고 이를 아키텍처 상의 적절한 소프트웨어 모듈에 할당한다.

---

## 입력 문서

- FSC.md: 기능 안전 개념  

---

## 기술 안전 요구사항(TSR) 요약

| TSR ID   | 설명                                                             | ASIL | 할당 모듈          |
|----------|------------------------------------------------------------------|------|--------------------|
| TSR-001  | SLAM 위치 갱신 주기와 오차 한계 초과 감지 및 위치 오류 플래그 전송      | A    | SLAM SW 모듈       |
| TSR-002  | 위치 이상 감지 시 ROS2 주행 제어 노드가 모터 정지 명령 전송           | A    | ROS2 Driving Node |
| TSR-003  | 모터 무응답 시 Safety Supervisor가 강제 정지 수행                    | A    | Safety Supervisor |
| TSR-004  | 리프트 모듈은 ‘정지 상태’일 때만 PWM 명령 수신                         | QM   | Lift Control Node |
| TSR-005  | Safety Supervisor가 상태 플래그 실시간 모니터링 및 로그 기록           | A    | Safety Supervisor |
| TSR-006  | ROS2 주행 제어 노드는 watchdog 기반 상태 이상 감지 수행               | A    | ROS2 Driving Node |

---

## SW 아키텍처 개요

- **SLAM SW 모듈**: LiDAR, IMU, 엔코더 데이터 처리 및 위치 추정
- **ROS2 주행 제어 노드**: 경로 추종 제어, 모터 속도 명령 전송
- **Lift Control Node**: 정지 상태 확인 후 리프트 상승/하강 PWM 제어
- **Safety Supervisor**: 상태 모니터링, 비정상 상황 시 정지 및 플래그 처리

---

## 소프트웨어 안전 요구사항 (SWR)

### SWR-001: 위치 갱신 및 오류 플래그 생성
- **할당 모듈**: SLAM_SW_INPUT_PROCESSING  
- **요구사항**: SLAM 위치는 100ms 주기로 업데이트되어야 하며, 오차가 기준치를 초과하면 “slam_error_flag”를 생성해야 한다.  
- **ASIL**: A  
- **Safe State**: 로컬라이징 정지 및 재시도

---

### SWR-002: 위치 이상 정지 명령
- **할당 모듈**: ROS2_DRIVING_NODE  
- **요구사항**: slam_error_flag 수신 시 즉시 “motor_stop_cmd”를 발행해야 한다.  
- **ASIL**: A  
- **Safe State**: 모터 정지 및 ROS 경고 발행

---

### SWR-003: 모터 무응답 감지 및 정지
- **할당 모듈**: SAFETY_SUPERVISOR  
- **요구사항**: 모터 응답 타이머 200ms 초과 시, "emergency_stop" 명령을 전송  
- **ASIL**: A  
- **Safe State**: 정지 명령 수행, ROS 알림

---

### SWR-004: 리프트 작동 조건 확인
- **할당 모듈**: LIFT_CONTROL_LOGIC  
- **요구사항**: is_motion_state=False일 때만 PWM 명령을 실행  
- **ASIL**: QM  
- **Safe State**: 리프트 정지

---

### SWR-005: 상태 모니터링 및 로깅
- **할당 모듈**: SAFETY_SUPERVISOR  
- **요구사항**: 주기적으로 모든 safety_flag 상태 확인 후 로그 기록  
- **ASIL**: A  
- **Safe State**: 상태 유지, 로그 기록 지속

---

### SWR-006: ROS2 주행 루프 Watchdog
- **할당 모듈**: ROS2_DRIVING_NODE  
- **요구사항**: 100ms 주기로 제어 루프 상태를 확인하고 이상 시 fail-safe 전환  
- **ASIL**: A  
- **Safe State**: 주행 중단, 경고 전송

