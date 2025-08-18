### SSAFY 13th AIoT Project


<!-- no toc -->
# <img src="./readmeimg/이공칠모빌리티_로고2.png" alt="logo" width="100" style="vertical-align: middle;" /> <span style="font-size: 2.5rem; vertical-align: middle;">AMR 기반 스마트 주차장</span>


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

## 팀 정보
**프로젝트 기간 : 2025/7/14-2025/8/18 (36일)**

|이름|역할|
|:--|:--|
| 김석현 (팀장) | **Embedded** / **H/W 제어 및 설계** |
| 김재희 (팀원) | **FullStack** / **AI** |
| 이승원 (팀원) | **Embedded** |
| 백민재 (팀원) | **Embedded** / **H/W 제어 및 설계** |
| 김서현 (팀원) | **Algorithm** / **FullStack** |
| 강무엽 (팀원) | **Embedded** / **H/W 제어 및 설계** |


<br>

## 프로젝트 개요
### 🤔 문제 정의 (The Problem)
도심의 인구 밀집과 차량 증가는 만성적인 주차 문제로 이어지고 있습니다. 이로 인해 우리는 매일 심각한 사회적 비용을 치르고 있습니다.

- ⏰ 시간 낭비: 주차 공간을 찾기 위해 평균 10분 이상의 불필요한 시간이 소요됩니다.

- 📉 공간 비효율: 기존 주차 시스템은 제한된 공간을 비효율적으로 사용하여 수용 능력이 한계에 도달했습니다.

- 💥 안전 문제: 주차 중 발생하는 접촉 사고, '문콕' 등으로 인한 사회적 비용이 연간 3조 원에 달합니다.

- 😩 사용자 스트레스: 비좁은 주차 공간, 사고 위험 등은 운전자에게 높은 스트레스 요인으로 작용합니다.

기존의 수동 및 기계식 주차 시스템은 이러한 문제들을 근본적으로 해결하기 어렵습니다.

### 💡 우리의 해결책 (The Solution)
본 프로젝트는 AMR(Autonomous Mobile Robot) 기술을 통해 위 문제들을 해결하는 차세대 스마트 주차 시스템을 제안합니다. AMR은 차량을 스스로 운반하고 최적의 위치에 배치하여, 사람의 개입 없이 완벽한 자동 주차를 구현합니다.

#### 핵심 목표
1. **완전 자동화**: 입차부터 출차까지 사람의 개입이 없는(unmanned) 주차 프로세스를 구축합니다.

2. **공간 효율 극대화**: 정밀 제어 및 배치 알고리즘을 통해 동일 면적 대비 주차 가능 대수를 획기적으로 늘립니다.

3. **압도적인 편의성**: 사용자는 지정된 입차 구역에 차를 세우기만 하면, 이후 모든 과정은 시스템이 알아서 처리합니다.

4. **스마트시티 연동**: 미래 자율주행차, 전기차 충전 인프라와 연계 가능한 확장형 스마트 모빌리티 허브의 기반을 마련합니다.

### 기대 효과
|구분|상세 내용|
|:--|:--|
|**공간 효율 증대**| 기존 주차 방식 대비 동일 면적에서 20~30% 이상의 수용 차량 수 증가 가능
|**주차 시간 단축**| AMR 군집 제어 기술을 통한 입·출차 시간 단축 및 회전율 향상
|**주차 사고 감소**| 사람 개입 최소화 및 자동 제어로 인해 접촉 사고, 문콕 등의 리스크 감소
|**지속 가능한 운영비 절감**| 무인화 및 자동화를 통한 인건비, 운영비 절감
|**사용자 만족도 향상**| 모바일 앱 연동 및 실시간 정보 제공 등으로 이용자의 편의성 및 만족도 제고
|**스마트시티 인프라 확장성 확보**| 자율주행차와 연계 가능하며, 향후 충전, 예약, 정산 등 서비스 확장성 확보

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
<!-- no toc -->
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
| **REST API**         | 차량 입차                       | `POST /parking/detect`   |
|          | 차량 출차                       | `POST /parking/exit`     |
|          | 차량 이동                       | `POST /parking/move`     |
|          | 로봇 위치 보고                  | `POST /robot/position`   |
|          | 주차 현황 조회                  | `GET /parking/api/spots` |
| **Socket.IO Event**  | 플랜 생성 알림                  | `plan_created`           |
|   | 로봇 상태 갱신                  | `robot_plan`             |
|   | DB/차량 상태 변경 알림          | `state_changed`          |

| API 이름                | 설명                                 | 환경변수 키           |
|-------------------------|--------------------------------------|

<!-- no toc -->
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

<!-- no toc -->
### 📁 프로젝트 구조
<details>
<summary>프로젝트 구조 트리</summary>
<pre>
```
Web/
├── algorithm/
│   ├── venv/
│   ├── hardware_client.py
│   ├── test_server.py
│   ├── README.md
│   ├── parking_server.py
│   ├── requirements.txt
│   ├── testt.py
│   └── algorithm.py
├── backend/
│   ├── flask-server/
│   │   ├── algo/
│   │   │   ├── __init__.py
│   │   │   ├── maual_plans.py
│   │   │   └── planner.py
│   │   ├── resources/
│   │   │   ├── __init__.py
│   │   │   ├── ec2_robot.py
│   │   │   ├── ros_plan_publisher.py
│   │   │   ├── parking.py
│   │   │   └── simulation.py
│   │   ├── app.py
│   │   ├── models.py
│   │   └── .gitignore
│   ├── requirements.txt
│   └── .gitignore
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Frame.vue
│   │   │   ├── SimulatorMainSubsection.vue
│   │   │   ├── SimulatorAsideSubsection.vue
│   │   │   ├── AsideSubsection.vue
│   │   │   ├── ClockBox.vue
│   │   │   ├── SelectedCarBox.vue
│   │   │   └── MainSubsection.vue
│   │   ├── views/
│   │   │   ├── HomeView.vue
│   │   │   └── AboutView.vue
│   │   ├── router/
│   │   │   └── index.js
│   │   ├── stores/
│   │   │   ├── parkingStore.js
│   │   │   └── LogStore.js
│   │   ├── App.vue
│   │   └── main.js
│   ├── public/
│   ├── node_modules/
│   ├── dist/
│   ├── .vscode/
│   ├── eslint.config.js
│   ├── desktop.ini
│   ├── .gitattributes
│   ├── package.json
│   ├── package-lock.json
│   ├── .gitignore
│   ├── .prettierrc.json
│   ├── .editorconfig
│   ├── vite.config.js
│   ├── index.html
│   ├── jsconfig.json
│   └── README.md
├── entry_test.py
├── exit_test.py
├── robot_test.py
├── web.md
├── package-lock.json
├── move_test.py
└── test_post.py
```
</pre>

<pre>
## 📁 임베디드 폴더 구조

```
src/
├── my_robot/                          # 로봇 기본 설정 및 URDF 모델
│   ├── config/
│   │   ├── ekf.yaml                   # 확장 칼만 필터 설정
│   │   └── imu_filter.yaml            # IMU 필터 설정
│   ├── launch/
│   │   └── robot_bringup.launch.py    # 로봇 구동 런치 파일
│   ├── my_robot/
│   │   └── __init__.py
│   ├── urdf/
│   │   └── robot.urdf                 # 로봇 3D 모델
│   ├── package.xml
│   ├── setup.py
│   └── setup.cfg
│
├── my_robot_slam/                     # SLAM, 위치 추정, 웹 기반 지도 뷰어
│   ├── config/
│   │   ├── ekf.yaml                   # 위치 추정 설정
│   │   ├── imu_filter.yaml            # IMU 필터 설정
│   │   ├── laser_filter.yaml          # 라이다 필터 설정
│   │   └── robot_slam.lua             # SLAM 설정
│   ├── include/
│   │   └── my_robot_slam/
│   ├── launch/
│   │   ├── imu_rf2o_fusion.launch.py # IMU+RF2O 융합
│   │   ├── localization.launch.py     # 위치 추정
│   │   ├── slam_with_fusion.launch.py # 융합 SLAM
│   │   ├── slam.launch.py             # 기본 SLAM
│   │   ├── view_map.launch.py         # 지도 뷰어
│   │   └── web_reporter.launch.py     # 웹 리포터
│   ├── maps/                          # SLAM 지도 데이터
│   │   ├── map_final.pgm
│   │   ├── map_final.yaml
│   │   ├── my_home.pgm
│   │   ├── my_home.yaml
│   │   ├── my_home2.pgm
│   │   ├── my_home2.yaml
│   │   ├── my_map5.pgm
│   │   ├── my_map5.yaml
│   │   ├── new_map2.pgm
│   │   ├── new_map2.yaml
│   │   ├── sub_map.pgm
│   │   └── sub_map.yaml
│   ├── my_robot_slam/
│   │   ├── __init__.py
│   │   ├── grid_based_position_reporter.py  # 그리드 기반 위치 보고
│   │   └── simple_laser_filter.py           # 라이다 데이터 필터링
│   ├── package.xml
│   ├── setup.py
│   └── setup.cfg
│
├── my_robot_navigation/               # 내비게이션 스택 및 경로 계획
│   ├── config/
│   │   ├── mecanum_localization.lua   # 매커넘 휠 로컬라이제이션
│   │   └── nav2_params.yaml           # Nav2 파라미터
│   ├── launch/
│   │   └── navigation.launch.py       # 내비게이션 런치
│   ├── my_robot_navigation/
│   │   └── __init__.py
│   ├── package.xml
│   ├── setup.py
│   └── setup.cfg
│
├── robot_control/                      # EC2 서버 연동 및 작업 계획 실행
│   ├── config/
│   │   └── grid_map.yaml              # 그리드 맵 설정
│   ├── launch/
│   │   ├── ec2_bridge.launch.py       # EC2 브리지 런치
│   │   └── task_coordinator.launch.py # 작업 조정기 런치
│   ├── robot_control/
│   │   ├── __init__.py
│   │   ├── ec2_bridge.py              # EC2 서버와 Socket.IO 통신
│   │   └── task_coordinator.py        # 작업 조정 및 실행
│   ├── package.xml
│   ├── setup.py
│   └── setup.cfg
│
├── robot_tasks/                        # 그리드 기반 이동 및 리프트 제어
│   ├── config/
│   │   └── grid_points.yaml           # 그리드 포인트 좌표
│   ├── launch/
│   │   └── task_coordinator.launch.py # 작업 조정기 런치
│   ├── robot_tasks/
│   │   ├── __init__.py
│   │   ├── task_coordinator.py        # 그리드 이동 및 서보 제어
│   │   └── task_coordinator_2.py      # 향상된 작업 조정
│   ├── package.xml
│   ├── setup.py
│   └── setup.cfg
│
├── rf2o_laser_odometry/               # 레이저 스캔 기반 2D 오도메트리
│   ├── CMakeLists.txt
│   ├── include/
│   │   └── rf2o_laser_odometry/
│   │       ├── CLaserOdometry2D.hpp
│   │       └── CLaserOdometry2DNode.hpp
│   ├── launch/
│   │   └── rf2o_laser_odometry.launch.py
│   ├── LICENSE
│   ├── package.xml
│   ├── README.md
│   └── src/
│       ├── CLaserOdometry2D.cpp
│       └── CLaserOdometry2DNode.cpp
│
├── ros2_mpu9250_driver/               # MPU9250 IMU 센서 드라이버
│   ├── CMakeLists.txt
│   ├── include/
│   │   └── mpu9250driver/
│   │       └── mpu9250driver.h
│   ├── launch/
│   │   └── mpu9250driver_launch.py
│   ├── lib/
│   │   ├── CMakeLists.txt
│   │   ├── i2c/                       # I2C 통신 인터페이스
│   │   │   ├── CMakeLists.txt
│   │   │   ├── include/
│   │   │   │   ├── i2c_comm_interface/
│   │   │   │   │   └── I2cCommunicator.h
│   │   │   │   └── linux_i2c_communicator/
│   │   │   │       └── LinuxI2cCommunicator.h
│   │   │   └── src/
│   │   │       └── LinuxI2cCommunicator.cpp
│   │   └── mpu9250sensor/             # MPU9250 센서 처리
│   │       ├── CMakeLists.txt
│   │       ├── include/
│   │       │   └── mpu9250sensor/
│   │       │       └── mpu9250sensor.h
│   │       └── src/
│   │           └── mpu9250sensor.cpp
│   ├── LICENSE.md
│   ├── package.xml
│   ├── params/
│   │   └── mpu9250.yaml               # MPU9250 파라미터
│   ├── README.md
│   └── src/
│       └── mpu9250driver.cpp
│
└── ydlidar_ros2_driver/               # YDLidar 라이다 센서 드라이버
    ├── CMakeLists.txt
    ├── config/
    │   └── ydlidar.rviz               # RViz 설정
    ├── details.md
    ├── images/                         # 문서 이미지
    │   ├── cmake_error.png
    │   ├── EAI.png
    │   ├── finished.png
    │   ├── rviz.png
    │   ├── view.png
    │   └── YDLidar.jpg
    ├── launch/
    │   ├── ydlidar_launch_view.py     # 라이다 뷰어 런치
    │   ├── ydlidar_launch.py          # 기본 라이다 런치
    │   └── ydlidar.py
    ├── LICENSE.txt
    ├── package.xml
    ├── params/                         # 다양한 라이다 모델 설정
    │   ├── G1.yaml
    │   ├── G2.yaml
    │   ├── G4.yaml
    │   ├── G6.yaml
    │   ├── GS2.yaml
    │   ├── GS5.yaml
    │   ├── sdm15.yaml
    │   ├── TEA.yaml
    │   ├── TG.yaml
    │   ├── Tmini-Plus-SH.yaml
    │   ├── Tmini.yaml
    │   ├── X2.yaml
    │   ├── X3.yaml
    │   ├── X4-Pro.yaml
    │   ├── X4.yaml
    │   └── ydlidar.yaml
    ├── README.md
    ├── src/
    │   ├── ydlidar_ros2_driver_client.cpp
    │   └── ydlidar_ros2_driver_node.cpp
    └── startup/
        └── initenv.sh
```
</pre>

</details>
<br>

<!-- no toc -->
### 📊 ERD
Car(차량)

id, car_number, in_time, out_time, spot_id(FK)

Spot(주차구역)

id, spot_code, is_occupied

Plan(입·출차 시나리오)

id, plan_key, steps(json), created_at
<!-- no toc -->
## 서비스 대표 기능들에 대한 설명

### 1. 차량 입차 시뮬레이션
<details>
<summary> 1번 기능 화면 보기</summary>

- 사용자가 차량 입차를 요청하면, 로봇이 **지정된 주차 구역까지 자율적으로 이동**하여 차량을 정밀하게 배치합니다.  
- 매커넘 휠 기반 전방향 주행으로 좁은 공간에서도 안전하게 주차할 수 있습니다.  
- EC2 서버에서 전달받은 주차 계획(Plan)을 그대로 실행합니다.  

![Entrance](./readmeimg/Entrance.gif)

</details>

---

### 2. 자율 이송 및 차량 이동
<details>
<summary> 2번 기능 화면 보기 </summary>

- 로봇은 주차 구역에서 출차 구역까지 차량을 **자율적으로 이송**합니다.  
- SLAM + Nav2 기반 경로 탐색을 활용하여 안정적이고 효율적인 주행을 수행합니다.  
- 장애물 회피 및 경로 보정 기능이 포함되어 있습니다.  

![Automobile](./readmeimg/Automobile.gif)

</details>

---

### 3. SLAM 기반 실시간 맵핑
<details>
<summary> 3번 기능 화면 보기 </summary>

- YDLidar 센서를 활용해 **주차장 환경을 실시간으로 맵핑**합니다.  
- 생성된 지도는 EC2 서버와 동기화되며, 웹 UI에서 시각화됩니다.  
- 노이즈 제거 및 라이다 데이터 필터링을 통해 정밀한 맵 작성이 가능합니다.  

![Map_creation](./readmeimg/Map_creation.gif)

</details>

---

### 4. 제자리 회전 및 정밀 위치 제어
<details>
<summary> 4번 기능 화면 보기 </summary>

- 매커넘 휠 기반의 **제자리 회전(Self Turn)** 기능을 통해 좁은 공간에서도 방향 전환이 가능합니다.  
- TF 좌표계와 Nav2 Planner를 기반으로 정밀한 위치 제어를 수행합니다.  
- 주차장 레이아웃에 맞춰 정확히 방향을 잡고 동작합니다.  

![Selfturn](./readmeimg/Selfturn.gif)

</details>


