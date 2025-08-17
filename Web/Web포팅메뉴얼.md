# Web 포팅 매뉴얼 (백엔드 Flask + 프런트 Vue/Vite + Nginx + MySQL + Socket.IO)

## 0) 구성 개요

- **OS**: Ubuntu 22.04 LTS
- **DB**: MySQL **8.0.43**
- **Backend**: Python 3.x, Flask 3.1 + Flask-SocketIO 5.5 + eventlet 0.40  
  - 주요 파일: `app.py`, `models.py`, `resources/*`, `algo/*`, `requirements.txt`

  - DB URL(현재 코드): `mysql+pymysql://root:*******@localhost/smart_parking`

- **Frontend**: Vue 3 + Vite, dist 정적 빌드 산출물
- **Reverse Proxy**: Nginx (80 → 정적 파일, `/socket.io` 및 API는 8000으로 직접 접근 설계)
- **포트**  
  - 80/tcp : Nginx
  - 8000/tcp : Flask-SocketIO 서버 (Gunicorn+eventlet)
  - 3306/tcp : MySQL (내부만 개방 권장)

---

## 1) GitLab 소스 클론 이후 빌드 및 배포할 수 있도록 정리한 문서
### 1-1. 서버 준비
```bash
# 시스템 패키지 업데이트
sudo apt update && sudo apt -y upgrade

# 필수 패키지 설치
sudo apt install -y python3 python3-venv python3-pip build-essential \
                    nginx mysql-server git curl

# (선택) Node.js 20 LTS 설치 (프런트 빌드용)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt install -y nodejs
node -v && npm -v
```

**방화벽(UFW) 설정(필요 시)**

```bash
sudo ufw allow 80/tcp
sudo ufw allow 8000/tcp
# DB를 외부에 노출하지 않을 경우 생략 권장
# sudo ufw allow 3306/tcp
sudo ufw enable
sudo ufw status
```

---

### 1-2. 디렉터리 배치

```bash
sudo mkdir -p /home/ubuntu/exec
sudo chown -R $USER:$USER /home/ubuntu/exec
cd /home/ubuntu/exec

# GitLab에서 프로젝트 클론(예시)
git clone https://lab.ssafy.com/s13-webmobile3-sub1/S13P11A207.git .

# 결과 예시
# /Web/backend/  (app.py, models.py, resources/*, algo/*, requirements.txt ...)
# /Web/frontend/ (vite.config.js, package.json, src/* ...)
```

---

### 1-3. 백엔드(Flask/Socket.IO) 환경 구성

```bash
cd /Web/backend

# 가상환경
python3 -m venv .venv
source .venv/bin/activate

# 필수 파이썬 패키지 설치
pip install --upgrade pip
pip install -r requirements.txt
```

**실행(개발 확인용)**

```bash
# 개발 확인: 직접 실행 (콘솔 포그라운드)
# WebSocket을 위해 eventlet가 requirements에 포함되어 있습니다.
source venv/bin/activate
python app.py
# → http://0.0.0.0:8000
```

**운영 실행(Gunicorn + eventlet)**

```bash
# 권장: systemd 서비스로 데몬화 (아래 1-5 참고)
# 수동 실행 예:
source venv/bin/activate
gunicorn -k eventlet -w 1 -b 0.0.0.0:8000 app:app
#   - Socket.IO는 eventlet 워커로 구동
#   - 프로세스 1개(w=1)부터 시작 후 필요 시 scale
```

> `app.py` 내에서 `SocketIO(app, cors_allowed_origins="*")` 로 생성되어 있으므로  
> `gunicorn -k eventlet ... app:app` 로 기동해도 웹소켓 정상 동작합니다.

---

### 1-4. 데이터베이스 준비

```bash
# MySQL 접속
sudo mysql -u root

# DB/계정 생성 (예시. 운영 비밀번호/계정명으로 변경)
CREATE DATABASE smart_parking DEFAULT CHARACTER SET utf8mb4;
CREATE USER 'sp_user'@'localhost' IDENTIFIED BY '강력한비밀번호!';
GRANT ALL PRIVILEGES ON smart_parking.* TO 'sp_user'@'localhost';
FLUSH PRIVILEGES;
EXIT;
```

**스키마 생성 및 초기 데이터(사용자 제공 내용 반영)**

```sql
-- mysql 8.0.43 기준

USE smart_parking;

CREATE TABLE parking_spot (
    id INT AUTO_INCREMENT PRIMARY KEY,
    spot_code VARCHAR(10) NOT NULL UNIQUE,
    is_occupied BOOLEAN NOT NULL,
    x INT,
    y INT,
    robot BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE car (
    car_number VARCHAR(20) PRIMARY KEY,
    created_at DATETIME,
    current_spot_id INT,
    CONSTRAINT fk_car_spot FOREIGN KEY (current_spot_id) REFERENCES parking_spot(id)
);

CREATE TABLE car_log (
    id INT AUTO_INCREMENT PRIMARY KEY,
    car_number VARCHAR(20) NOT NULL,
    spot_id INT NOT NULL,
    action_type VARCHAR(10) NOT NULL,
    message VARCHAR(100),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_log_spot FOREIGN KEY (spot_id) REFERENCES parking_spot(id)
);

-- 초기 주차면(ENTRY/EXIT 포함) — 좌표/점유/로봇위치는 샘플
INSERT INTO parking_spot (id, spot_code, is_occupied, x, y, robot) VALUES
(1, 'A1', 0, 0, 1, 0),
(2, 'A2', 0, 0, 2, 0),
(3, 'A3', 0, 0, 3, 0),
(4, 'B1', 1, 1, 1, 0),
(5, 'B2', 1, 1, 2, 0),
(6, 'B3', 1, 1, 3, 0),
(7, 'C1', 0, 2, 1, 0),
(8, 'C2', 1, 2, 2, 0),
(9, 'C3', 0, 2, 3, 0),
(19, 'ENTRY', 0, 0, 0, 1),
(20, 'EXIT', 0, 2, 0, 0);
```

> **DB 연결 문자열 교체 권장**  
> `app.py` 의 `SQLALCHEMY_DATABASE_URI` 를 운영 계정으로 변경:
>
> ```python
> app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://sp_user:강력한비밀번호!@localhost/smart_parking'
> ```

---

### 1-5. 백엔드 systemd 서비스

`/etc/systemd/system/smart-parking.service`
```ini
[Unit]
Description=Smart Parking Flask-SocketIO (gunicorn+eventlet)
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/home/ubuntu/exec/backend
Environment="PYTHONUNBUFFERED=1"
EnvironmentFile=-/home/ubuntu/exec/backend/.env
ExecStart=/home/ubuntu/exec/backend/.venv/bin/gunicorn -k eventlet -w 1 -b 0.0.0.0:8000 app:app
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable smart-parking
sudo systemctl start smart-parking
sudo systemctl status smart-parking
```

---

### 1-6. 프런트엔드(Vite) 빌드

```bash
cd /home/ubuntu/exec/frontend

# 패키지 설치
npm ci  # (package-lock.json이 있으면 권장) / 없으면 npm install

# 빌드
npm run build
# 산출물: /home/ubuntu/exec/frontend/dist
```

> `vite.config.js` 기준:
> - `base: './'`
> - 개발 프록시: `/simulation -> http://i13a207.p.ssafy.io:8000`  
> - 실제 운영에서는 Nginx가 `/` 정적 제공, Socket.IO 및 API는 `http://i13a207.p.ssafy.io:8000` 로 직접 통신(프런트 코드에 8000 명시)

---

### 1-7. Nginx 설정(정적 호스팅)

사용자 제공 설정과 동일:

`/etc/nginx/sites-available/default`
```nginx
server {
    listen 80;
    server_name i13a207.p.ssafy.io 43.201.70.237;

    root /home/ubuntu/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }
}
```

Nginx 재시작:
```bash
sudo nginx -t
sudo systemctl restart nginx
```

---

### 1-8. 사용 런타임/버전 표

- **Python**: 3.x (시스템 설치 버전)  
- **Flask**: 3.1.1  
- **Flask-SocketIO**: 5.5.1 (eventlet 0.40.2)  
- **Flask-SQLAlchemy**: 3.1.1 / **SQLAlchemy**: 2.0.42  
- **PyMySQL**: 1.1.1  
- **gunicorn**: 23.0.0 (워커: `eventlet`)  
- **MySQL**: **8.0.43**  
- **Node.js**: 20 LTS (권장) / **Vite**: 프로젝트에 정의된 버전  
- **Nginx**: Ubuntu 리포지토리 기본

> 전체 Python 패키지 버전은 `backend/requirements.txt` 에 고정.

---

### 1-9. 배포 특이사항

- **CORS**: `app.py` 가 `ALLOWED_ORIGINS` 환경변수(쉼표 구분)를 읽어 지정 경로(`/*`)에 대해 `GET, POST, OPTIONS` 허용.  
- **Socket.IO**:  
  - 서버 포트 **8000**에서 WebSocket (`/socket.io`) 사용.  
  - 프런트에서는 `io('http://i13a207.p.ssafy.io:8000', { transports: ['websocket'] })` 로 직결.
- **로봇/브릿지(ros_plan_publisher)**:  
  - `resources/ros_plan_publisher.py` 가 **백그라운드 스레드**로 서버에 연결하여 `robot_plan` 이벤트를 `plan_created` 표준 스텝으로 변환/재전송.  
  - 접속 대상은 `SP_SERVER_URL`(기본: `http://localhost:8000`), 전송수단은 `SP_TRANSPORTS` 로 제어 가능.
- **정적 리소스 제공**: Nginx가 프런트 dist를 직접 제공. API/Socke.IO는 8000으로 통신하므로 **보안 그룹에서 8000 인바운드 허용** 필요.
- **DB 좌표 스냅**: `/robot/position` 은 `{spot_code}` 또는 `{x,y}` 둘 다 허용. `{x,y}` 가 오면 DB 좌표를 반올림 매핑해 스팟코드 추론.

---

## 2) 프로젝트에서 사용하는 외부 서비스 정보

> 본 프로젝트는 외부 OAuth, 포트클라우드, 제3자 SaaS 연동이 **없습니다**. 
> **필수 외부 리소스**는 아래와 같습니다.

- **DNS/도메인**: `i13a207.p.ssafy.io` (Nginx `server_name`)  
- **퍼블릭 IP**: `43.201.70.237` (Nginx `server_name` 에 포함)  
- **보안그룹/방화벽**  
  - 80/tcp : 전 세계(프런트 접근)  
  - 8000/tcp : 프런트/로봇 단말에서 접근 필요 (Socket.IO & API)  
  - 3306/tcp : **내부 전용 권장** (서버 내에서만 접근)  
- **환경변수**  
  - `ALLOWED_ORIGINS` : CORS 허용 원본 (쉼표 구분)  
  - `SP_SERVER_URL` : ros_plan_publisher가 붙을 서버 주소 (예: `http://i13a207.p.ssafy.io:8000`)  
  - `SP_TRANSPORTS` : `websocket,polling` 등 (옵션)

---

## 3) DB 덤프 파일 최신본

> 아래는 **덤프 파일 복원 표준 절차**입니다.

**복원(새 서버에서)**
```bash
mysql -u root -p smart_parking < /Web/smart_parking_20250817.sql
```

---

## 4) 시연 시나리오

### 4-1. 초기 상태 점검
1. `smart-parking` 서비스 기동 확인  
   ```bash
   systemctl status smart-parking
   ```
2. 프런트 접근: `http://i13a207.p.ssafy.io`  
   - 화면 상단 “이공칠모빌리티 오토파커 관리 시스템” 표시  
   - 좌측 “주차장 관리”, 오른쪽 “주차장 평면도” 표시

### 4-2. 로봇 위치/상태 실시간 연동
- (로봇/브릿지) 서버로 위치 보고:
  - **좌표 보고**
    ```bash
    curl -X POST http://i13a207.p.ssafy.io:8000/robot/position \
      -H 'Content-Type: application/json' \
      -d '{"x":0.0,"y":0.0}'
    ```
  - **스팟코드 보고**
    ```bash
    curl -X POST http://i13a207.p.ssafy.io:8000/robot/position \
      -H 'Content-Type: application/json' \
      -d '{"spot_code":"ENTRY"}'
    ```
- 프런트 상단 범례의 **로봇 현재 위치**가 실시간 반영되어야 합니다.

### 4-3. **입차** 시나리오(수동 플랜 사용)
1. (브릿지/인식기) 차량 감지 후 입차 API 호출
   ```bash
   curl -X POST http://i13a207.p.ssafy.io:8000/parking/detect \
     -H 'Content-Type: application/json' \
     -d '{"car_number":"12가3456","plan_key":"entry_b1"}'
   ```
   - 사용 가능 키: `entry_line1`, `entry_b1`, `entry_b3`, `entry_c2` (코드: `algo/manual_plans.py`)
2. 서버는 `plan_created` / `robot_plan` 소켓 이벤트를 브로드캐스트.  
   프런트에서 배너가 뜨고, **해당 스팟에 차량 표시**로 바뀝니다.

### 4-4. **이동** 시나리오(관리자 UI)
1. “선택된 차량 정보” 카드에서 **⚙️ 주차면 이동**  
2. 빈 칸 클릭 → 이동 요청 전송 (`/parking/move`)  
3. 소켓 `plan_created` 이벤트 수신 후, 이동 애니메이션/상태 반영

### 4-5. **출차** 시나리오(차량이 막혀있는 케이스 포함)
1. “선택된 차량 정보” 카드에서 **🚗 출차 요청** → API:
   ```bash
   POST /parking/exit
   { "car_number": "14바3100", "plan_key": "exit_line1" }
   ```
   
   - 서버가 `exit_committed` → `return_committed` 순으로 소켓 이벤트 발행.
2. 프런트 배너: “출차 진행중 → 출차 완료, 로봇 복귀중” 표시.

### 4-6. **시뮬레이터 모드**(A* 보조 UI)
1. 화면 우상단 토글로 “시뮬레이터 모드” 전환  
2. 3×3 퍼즐형 주차 시뮬레이션  
   - 셀 클릭 → 바로 출구 인접 시 `move_to_exit` 호출  
   - 그렇지 않으면 `rearrange_for_exit` 호출 → BFS 기반 재배치 시퀀스 실행  
3. 좌측 “📋 실행 계획”에서 스텝 진행 상황/로그 확인 가능

---

## 부록 A) 운영 점검/장애 대응

- **로그 보기**
  ```bash
  journalctl -u smart-parking -f
  ```
- **서비스 재시작**
  ```bash
  sudo systemctl restart smart-parking
  ```
- **Nginx 테스트 & 재시작**
  ```bash
  sudo nginx -t && sudo systemctl restart nginx
  ```
- **소켓 접속 에러 시**
  - 8000 포트 보안그룹/방화벽 확인
  - `SP_SERVER_URL` 이 실제 접근 가능한 주소인지 확인
  - 프런트 소켓 URL이 `http://i13a207.p.ssafy.io:8000` 로 맞는지 확인

---

## 부록 B) 파일/경로 체크리스트

- **백엔드**
  - `/home/ubuntu/exec/backend/app.py`
  - `/home/ubuntu/exec/backend/models.py`
  - `/home/ubuntu/exec/backend/resources/*.py` (parking/ros_plan_publisher/simulation)
  - `/home/ubuntu/exec/backend/algo/*.py`
  - `/home/ubuntu/exec/backend/requirements.txt`
  - `/etc/systemd/system/smart-parking.service`
  - (옵션) `/home/ubuntu/exec/backend/.env`
- **프런트**
  - `/home/ubuntu/exec/frontend/vite.config.js`
  - `/home/ubuntu/exec/frontend/src/*`
  - `/home/ubuntu/exec/frontend/dist/*` (빌드 산출)
  - `/etc/nginx/sites-available/default` (root 경로 확인)

---

## 부록 C) API 요약 (일부)

- `GET /parking/api/cars` / `GET /parking/api/spots` / `GET /parking/api/logs`
- `POST /parking/detect` `{car_number, plan_key}`
- `POST /parking/exit` `{car_number, plan_key}`
- `POST /parking/move` `{car_number, current_spot, target_spot}`
- `POST /robot/position` `{spot_code}` 또는 `{x,y}`
- `GET /robot/current` / `GET /robot/map` / `POST /robot/mark-spot`
- 시뮬레이터:  
  - `POST /simulation/move_to_exit`  
  - `POST /simulation/rearrange_for_exit`  
  - `POST /simulation/find_exit_path`  
  - `POST /simulation/check_exit_status`

> 모든 변경은 소켓 이벤트(`plan_created`, `robot_plan`, `state_changed`, `*_committed`)로 브로드캐스트되어 프런트의 상태가 동기화됩니다.

---

