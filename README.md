### SSAFY 13th AIoT Project


<!-- no toc -->
# <img src="Docs/readmeimg/이공칠모빌리티 로고2.png" alt="logo" width="100" style="vertical-align: middle;" /> <span style="font-size: 2.5rem; vertical-align: middle;">AMR 기반 스마트 주차장</span>


본 프로젝트는 무인운반 로봇을 활용해 차량을 자동으로 주차·이송함으로써 공간 활용도를 극대화하고 주차 효율과 안전성을 동시에 향상시키는 시스템입니다. <br>
사람 개입 없이 정밀하게 차량을 배치하며, 주차 시간 단축과 사용자 편의성을 높입니다. <br>
이를 통해 도심 주차난 해결과 스마트시티 인프라 확장을 동시에 실현하고자 합니다.

---
<!-- no toc -->
### 목차
1. [팀원 정보 및 업무 분담 내역](#팀원-정보-및-업무-분담-내역)
2. [AMR 기반 스마트 주차장 프로젝트 개요](#프로젝트-개요)
3. [프로젝트 기술 정보](#프로젝트-기술-정보)
4. [디자인 목업 및 데이터 베이스 모델링(ERD)](#디자인-목업-및-데이터-베이스-모델링erd)
5. [@@@ 알고리즘에 대한 기술적 설명](#ai-및-알고리즘에-대한-기술적-설명)
6. [서비스 대표 기능들에 대한 설명](#서비스-대표-기능들에-대한-설명)
7. [기타](#기타)

<br>

## 팀원 정보 및 업무 분담 내역
- 프로젝트 기간 : 2025/7/14 ~ 2025/8/22 (약 40일)

| 이름         | 역할                                                                                                                          |
|--------------|--------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 김석현 (팀장) | **Embedded** / **H/W 제어 및 설계** |
| 김재희 (팀원) | **FullStack** / **AI** |
| 이승원 (팀원) | **Embedded** / **H/W 설계 및 제작** |
| 백민재 (팀원) | **Embedded** / **H/W 제어 및 설계** |
| 김서현 (팀원) | **AI** / **FullStack** |
| 강무엽 (팀원) | **Embedded** / **H/W 제어 및 설계** |

<br>

## 프로젝트 개요
### 프로젝트 배경
도심 인구 밀집과 차량 수 증가로 인해 주차 공간 부족, 비효율적인 공간 활용, 접촉 사고 등 다양한 문제가 만성적으로 발생하고 있습니다. 특히 주차 공간을 찾기 위해 평균 10분 이상을 소비하고, 주차 중 사고로 인해 발생하는 사회적 비용은 연간 3조 원에 달하는 것으로 추산됩니다. 기존의 수동 또는 기계식 주차 시스템은 공간 효율성과 사용자 편의 측면에서 한계를 보이며, 근본적인 해결책이 되기 어렵습니다.

이러한 문제를 해결하기 위한 대안으로 AMR(Autonomous Mobile Robot) 기반의 스마트 주차 시스템이 주목받고 있습니다. 
AGV는 무인 운반 기능을 바탕으로 차량을 자동으로 이송·배치할 수 있으며, 공간 활용의 극대화와 안전성 확보에 강점을 가지고 있어 미래형 주차장의 핵심 기술로 부상하고 있습니다.

### 프로젝트 목적
본 프로젝트는 AMR 기술을 활용한 스마트 주차장 시스템을 구축하여 다음과 같은 목적을 달성하고자 합니다.
1. **도심 주차 문제의 근본적 해결** : AMR 기반 자동 주차 시스템을 통해 시간 낭비, 주차 스트레스, 불법 주차 문제를 최소화합니다.
2. **공간 활용도 극대화** : 정밀한 차량 배치를 통해 동일 면적에서 수용 가능한 차량 대수를 증가시킵니다.
3. **안전하고 효율적인 주차 환경 제공** : 사람의 개입을 줄이고, 센서 및 제어기술을 통해 사고를 예방하며 사용자 편의성을 증진시킵니다.
4. **스마트 도시 인프라 연계** : 향후 자율주행 및 충전 인프라와 연동 가능한 스마트 모빌리티 허브 기반 조성을 목표로 합니다.

### 기대 효과
1. **공간 효율 증대** : 기존 주차 방식 대비 동일 면적에서 20~30% 이상의 수용 차량 수 증가 가능
2. **주차 시간 단축** : AMR 군집 제어 기술을 통한 입·출차 시간 단축 및 회전율 향상
3. **주차 사고 감소** : 사람 개입 최소화 및 자동 제어로 인해 접촉 사고, 문콕 등의 리스크 감소
4. **지속 가능한 운영비 절감** : 무인화 및 자동화를 통한 인건비, 운영비 절감
5. **사용자 만족도 향상** : 모바일 앱 연동 및 실시간 정보 제공 등으로 이용자의 편의성 및 만족도 제고
6. **스마트시티 인프라 확장성 확보** : 자율주행차와 연계 가능하며, 향후 충전, 예약, 정산 등 서비스 확장성 확보

--- 
## 프로젝트 기술 정보
### 💻 Frontend
- **Framework**: Vue 3, Vite
- **상태 관리**: Pinia
- **통신**: Axios, socket.io-client
- **UI/UX**: CSS + 자체 컴포넌트 설계
- **빌드**: `npm run build` → `/frontend/dist`

---

### 🖥 Backend
- **Framework**: Flask 3.1.1
- **실시간 처리**: Flask-SocketIO (eventlet 기반)
- **DB ORM**: SQLAlchemy + Flask-SQLAlchemy
- **Database**: MySQL 8.0.43
- **주요 모듈**:
  - `resources/parking.py`: 차량 입·출차, 이동 API
  - `resources/ros_plan_publisher.py`: 로봇 플랜 브리지
  - `resources/simulation.py`: 퍼즐 시뮬레이션 API
  - `algo/manual_plans.py`: 입·출차 플랜
  - `algo/planner.py`: 입차/출차 알고리즘 모듈
- **실행**:  
  ```bash
  gunicorn -k eventlet -w 1 -b 0.0.0.0:8000 app:app
  ```

### 🧪 기타
- **서버**: Ubuntu 22.04 LTS on AWS EC2
- **Reverse Proxy**: Nginx (80 정적파일, 8000 API/WebSocket 직접 연결)
- **배포**: systemd 서비스 등록
- **보안**: UFW 방화벽 (80, 8000 오픈)

---
### 🌐 사용된 내/외부 API
> 본 프로젝트는 외부 공공 API, OAuth 등은 사용하지 않음.  
> **프로젝트 자체 API** 및 **소켓 이벤트**는 아래와 같음:

| API/이벤트       | 설명                            | 경로/이벤트명            |
|------------------|---------------------------------|--------------------------|
| REST API         | 차량 입차                       | `POST /parking/detect`   |
| REST API         | 차량 출차                       | `POST /parking/exit`     |
| REST API         | 차량 이동                       | `POST /parking/move`     |
| REST API         | 로봇 위치 보고                  | `POST /robot/position`   |
| REST API         | 주차 현황 조회                  | `GET /parking/api/spots` |
| Socket.IO Event  | 플랜 생성 알림                  | `plan_created`           |
| Socket.IO Event  | 로봇 상태 갱신                  | `robot_plan`             |
| Socket.IO Event  | DB/차량 상태 변경 알림          | `state_changed`          |

### ⚙️ 로컬 실행 방법

#### 🔹 Frontend 
```bash
cd frontend
npm install
npm run dev   # http://localhost:5173
```

#### 🔹 Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py   # http://localhost:8000
```

### 📁 프로젝트 구조
<details>
<summary>프로젝트 구조 트리</summary>

<pre>
## 📁 웹 (Backend + Frontend) 폴더 구조
├── backend/
│   ├── app.py
│   ├── models.py
│   ├── resources/
│   │   ├── parking.py
│   │   ├── ros_plan_publisher.py
│   │   └── simulation.py
│   ├── algo/
│   │   ├── planner.py
│   │   └── manual_plans.py
│   ├── requirements.txt
│   └── ...
│
├── frontend/
│   ├── vite.config.js
│   ├── package.json
│   ├── src/
│   │   ├── main.js
│   │   ├── stores/
│   │   │   └── parkingStore.js
│   │   └── components/
│   │       ├── MainSubsection.vue
│   │       ├── SelectedCarBox.vue
│   │       └── ParkingGrid.vue
│   └── dist/ (빌드 결과물)
│
└── smart_parking.sql   # DB 덤프 파일 (최신본)
</pre>

</details>
<br>

## 데이터 베이스 모델링(ERD)
### 📊 ERD

[이공칠모빌리티 ERD](https://dbdiagram.io/d/이공칠모빌리티-ERD-688828c6cca18e685c25fbf3)

![A207_ERD](<Docs/readmeimg/이공칠모빌리티 ERD.png>)


## AI 및 알고리즘에 대한 기술적 설명


1. **A* 알고리즘**: 3*3 소규모, 고밀도 환경에서의 목표 차량 입/출차
    각 상태(노드)를 다음 평가 함수 f(n)으로 평가하여, 가장 유망한 경로를 우선적으로 탐색
    f(n)=g(n)+h(n)
    
    g(n) (실제 비용): 시작점부터 현재까지 이동한 실제 거리(로봇의 움직임 횟수).
    h(n) (휴리스틱 추정치): 현재 위치에서 목표까지의 예상 거리. **맨해튼 거리(Manhattan Distance)**를 사용하여 계산하며, 이는 알고리즘이 최적해를 찾는 것을 보장.

2. **Dynamic Zoning**: N * N, N * M의 확장된 환경에서의 목표 차량 입/출차
    그리드의 크기가 5 * 5 이상으로 확장되면 개별 차량의 경로 탐색이 아닌 **시스템 전체의 처리 용량과 공간 효율 관리** 가 주요 쟁점이 됨.
    => 모든 공간을 동일하게 취급하면 장기 주차 차량이 입구 근처를 막아 전체 시스템의 회전율을 떨어뜨리는 비효율 발생

    이를 해결하기 위해 **'Hot/Cold'** 개념을 도입한 Dynamic Zoning 전략 사용.
    
    - Hot Zone (단기/신속 구역)

        **목표**: 시간 효율(빠른 접근성) 극대화.

        **위치**: 입/출구와 인접한 구역.

        **운영 방식**: 입출차가 잦은 단기 주차 차량을 위해 의도적으로 약간의 여유 공간 유지. 차량을 배치할 때 다른 차의 이동을 최소화하는 방향과 위치를 우선적으로 고려.

    - Cold Zone (장기/고밀도 구역)

        **목표**: 공간 효율(높은 밀도) 극대화.

        **위치**: 주차장 안쪽 깊숙한 곳.

        **운영 방식**: 출차 빈도가 낮은 장기 주차 차량을 대상으로, '테트리스'처럼 빈틈없이 빽빽하게 배치하여 주차장의 총 수용 능력을 최대치로 끌어올림. 이 구역에서 차량을 출차시킬 때는 A* 알고리즘이 경로를 계산.

    - 주기적 최적화 (Defragmentation)

        시스템 유휴 시간(예: 심야)을 이용해 로봇이 스스로 주차장을 공간 재배치. Hot Zone에 예측보다 오래 머무는 차량을 Cold Zone으로 재배치하고, 흩어진 빈 공간들을 통합하여 다음 운영을 대비.


## 서비스 대표 기능들에 대한 설명

### 1. 1번 기능
<details>
<summary> 1번 기능 화면 보기</summary>

</details>

### 2. 2번 기능
<details>
<summary> 2번 기능 화면 보기 </summary>

</details>

### 3. 3번 기능
<details>
<summary> 3번 기능 화면 보기 </summary>

</details>

### 4. 4번 기능
<details>
<summary> 4번 기능 화면 보기 </summary>

</details>

## 기타
### Known Error

### Unknown Error

### 향후 계획

