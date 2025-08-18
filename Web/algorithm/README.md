# 스마트 주차장 시스템

실제 시연 환경용 Flask 서버 기반 스마트 주차장 관리 시스템

## 🎯 시스템 구조

```
웹캠 → Flask 서버 → 알고리즘 → 웹소켓/JSON → 하드웨어 (리프트)
       ↕                      ↕
   Vue 프론트 ←→ 주차장 상태 관리
```

## 🚀 설치 및 실행

### 1. 의존성 설치
```bash
pip install -r requirements.txt
```

### 2. 서버 실행
```bash
# 개발 모드 (시뮬레이션)
python parking_server.py

# 실제 하드웨어 연결 모드
# parking_server.py에서 USE_SIMULATION = False로 변경 후 실행
```

### 3. 테스트 실행
```bash
# 기본 시나리오 테스트
python test_server.py

# 연속 테스트
python test_server.py continuous
```

## 📡 API 엔드포인트

### 기본 API

#### 주차장 상태 조회
```http
GET /api/status
```

#### 차량 입차 (웹캠에서 호출)
```http
POST /api/entry
Content-Type: application/json

{
  "license_plate": "12가3456"
}
```

#### 차량 출차 (Vue 프론트에서 호출)
```http
POST /api/exit
Content-Type: application/json

# 번호판으로 출차
{
  "license_plate": "12가3456"
}

# 또는 위치로 출차
{
  "position": [2, 3]
}
```

#### 시스템 초기화
```http
POST /api/reset
```

### 테스트용 API

```http
GET /api/test/entry/12가3456
GET /api/test/exit/12가3456
GET /api/test/visualize
```

## 🔌 웹소켓 이벤트

### 클라이언트 → 서버
- `connect`: 연결 요청
- `request_status`: 실시간 상태 요청

### 서버 → 클라이언트
- `connection_response`: 연결 확인
- `parking_status_update`: 주차장 상태 변경
- `hardware_status`: 하드웨어 연결 상태
- `hardware_message`: 하드웨어 메시지

## 🤖 하드웨어 통신

### 명령 형식 (JSON)
```json
{
  "timestamp": "2024-01-01T12:00:00",
  "command": "VEHICLE_ENTRY",
  "data": {
    "vehicle_id": "12가3456",
    "action": "entry",
    "path": [[0,0], [0,1], [1,1], [1,2]],
    "target_position": [1,2],
    "total_moves": 3
  }
}
```

### 명령 타입
- `VEHICLE_ENTRY`: 차량 입차
- `VEHICLE_EXIT`: 차량 출차
- `EMERGENCY_STOP`: 비상 정지
- `SYSTEM_RESET`: 시스템 리셋

## 🏗️ 프로젝트 구조

```
algorithm/
├── algorithm.py          # 기존 하드코딩 알고리즘
├── parking_server.py     # Flask 메인 서버
├── hardware_client.py    # 하드웨어 통신 클라이언트
├── test_server.py        # 테스트 스크립트
├── requirements.txt      # Python 의존성
└── README.md            # 이 문서
```

## ⚙️ 설정 변경

### parking_server.py
```python
# 하드웨어 통신 설정
HARDWARE_WEBSOCKET_URL = "ws://your-hardware-ip:8765"
USE_SIMULATION = False  # 실제 하드웨어 사용시 False

# 서버 설정
host='0.0.0.0'  # 외부 접근 허용
port=5000
```

### 번호판 형식 변경
```python
# parking_server.py의 validate_license_plate 함수 수정
pattern = r'^[0-9]{2,3}[가-힣][0-9]{4}$'  # 현재: 12가3456
```

## 🔍 주요 기능

### 1. 입차 처리
- 웹캠에서 번호판 인식 결과 수신
- 하드코딩된 우선순위 기반 주차 위치 배정
- 리프트 이동 경로 계산 및 하드웨어 전송

### 2. 출차 처리
- Vue 프론트에서 출차 요청 수신
- 직접 출차 vs 재배치 필요 판단
- 복잡한 출차 시나리오 자동 처리

### 3. 실시간 모니터링
- 웹소켓 기반 실시간 상태 업데이트
- 하드웨어 연결 상태 모니터링
- 에러 상황 자동 감지 및 처리

## 🐛 문제 해결

### 하드웨어 연결 실패
1. `HARDWARE_WEBSOCKET_URL` 확인
2. 하드웨어 시스템 가동 상태 확인
3. 방화벽 설정 확인

### 번호판 인식 실패
1. `validate_license_plate` 함수 패턴 확인
2. 웹캠 전송 데이터 형식 확인

### Vue 프론트 연결 실패
1. CORS 설정 확인
2. 포트 충돌 확인 (5000번 포트)

## 📝 로그 확인

```bash
# 실시간 로그 확인
tail -f parking_system.log

# 서버 콘솔에서도 로그 출력됨
```

## 🎮 시연 시나리오

### 시나리오 1: 기본 입차/출차
1. 웹캠에서 번호판 전송
2. 자동 주차 위치 배정
3. Vue에서 출차 버튼 클릭
4. 자동 출차 경로 실행

### 시나리오 2: 복잡한 출차
1. 여러 차량 입차로 만차 상태
2. 안쪽 차량 출차 요청
3. 자동 재배치 및 출차 실행

### 시나리오 3: 에러 처리
1. 잘못된 번호판 입력
2. 만차 상황 처리
3. 하드웨어 연결 실패 처리