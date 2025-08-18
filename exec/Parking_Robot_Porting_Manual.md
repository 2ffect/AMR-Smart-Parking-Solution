# ROS2 로봇 시스템 통합 포팅 매뉴얼

---

## 0) 개요

이 문서는 **ROS 2 Humble 기반 로봇 시스템**을 EC2 서버, Raspberry Pi 3 기반 메카넘 휠 로봇, Web 서버 환경에 이식하고 구동하기 위한 절차를 정리한 것입니다.  

### 전체 구성
- **Web 서버**: Flask + Vue/Vite + MySQL + Nginx + Socket.IO  
- **로봇**: Raspberry Pi 3 기반 메카넘 휠, pigpio PWM, MPU9250 IMU, YDLidar  
- **EC2 Bridge**: ROS ↔ Flask(WebSocket) ↔ Web  
- **ROS2 로봇 시스템**: SLAM, Nav2, Task Coordinator, EC2 연동  

---

# 1. Web 서버 포팅 매뉴얼:contentReference[oaicite:3]{index=3}

## 0) 구성 개요
- **OS**: Ubuntu 22.04 LTS
- **DB**: MySQL 8.0.43
- **Backend**: Flask + Flask-SocketIO + eventlet
- **Frontend**: Vue 3 + Vite
- **Reverse Proxy**: Nginx
- **포트**: 80(Nginx), 8000(Flask), 3306(MySQL)

## 주요 절차
1. GitLab 소스 클론 `/Web/backend`, `/Web/frontend`
2. Python 가상환경 및 `pip install -r requirements.txt`
3. MySQL DB 생성 (`smart_parking`) + 계정/권한 부여
4. Gunicorn+eventlet systemd 서비스 등록 (`smart-parking.service`)
5. 프런트엔드 `npm ci && npm run build` → dist를 Nginx root 경로에 배치
6. Nginx 설정 후 재시작

---

# 2. Raspberry Pi 3 메카넘 휠 로봇 포팅 매뉴얼:contentReference[oaicite:4]{index=4}

## 0) 개요
- **OS**: Ubuntu 22.04 Server (ARM64)
- **ROS 2**: Humble (rclpy)
- **모터 제어**: pigpio (PWM)
- **IMU**: `/imu/data`
- **명령 토픽**: `/cmd_vel`

## 주요 절차
1. Raspberry Pi Imager로 Ubuntu Server 22.04 설치  
2. 초기 업데이트 + 스왑 2GB 설정  
3. ROS2 Humble 설치 (ros-base, CycloneDDS)  
4. pigpio 설치 및 `pigpiod` 데몬 실행  
5. `mecanum_controller` 패키지 생성 및 `mecanum_heading_hold_ros_pw.py` 배치  
6. YAML 파라미터(`config/mecanum_pw.yaml`) 작성  
7. Launch 파일 `mecanum_bringup.launch.py` 작성  
8. `colcon build` 후 실행  
9. systemd 서비스 (`mecanum.service`) 등록 → 자동 실행  
10. 배선: LF=13,20,21 / RF=12,5,6 / LB=19,22,23 / RB=18,17,27  

---

# 3. EC2 Bridge 포팅 매뉴얼:contentReference[oaicite:5]{index=5}

## 0) 개요
- **서버**: AWS EC2 Ubuntu 22.04 LTS
- **역할**: ROS2 ↔ Flask(WebSocket) ↔ Web
- **실행 파일**: `ec2_bridge.py`

## 주요 절차
1. EC2 보안 그룹 포트 오픈 (22, 80/443, 5000, 9090)  
2. ROS2 Humble 설치  
3. Flask-SocketIO 설치 (`pip install flask flask-socketio eventlet`)  
4. `ec2_bridge` 패키지 생성 → `ec2_bridge.py`, `setup.py`, `launch/bridge.launch.py` 배치  
5. 빌드 및 실행: `colcon build && ros2 launch ec2_bridge bridge.launch.py`  
6. systemd 서비스 (`ec2bridge.service`) 등록  

---

# 4. ROS2 로봇 시스템 포팅 매뉴얼 (최종 종합편)

## 0) 개요
- 대상 시스템: Ubuntu 22.04 (Jetson, Raspberry Pi, PC)
- 미들웨어: ROS2 Humble
- 하드웨어: MPU9250 IMU, YDLidar, PCA9685
- SLAM/Nav2, 작업제어, EC2 연동까지 전체 구성

## 1) 시스템 환경 세팅
- OS: Ubuntu 22.04  
- ROS2: Humble Hawksbill  
- Python 3.8+  
- 하드웨어: IMU(I2C), LiDAR, PCA9685 서보

### 초기 업데이트
```bash
sudo apt update && sudo apt -y upgrade
sudo timedatectl set-timezone Asia/Seoul
sudo apt install -y build-essential cmake git wget curl

2) ROS2 Humble 설치
sudo apt install -y software-properties-common curl gnupg2 lsb-release
sudo add-apt-repository universe
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key \
  -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] \
http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" \
| sudo tee /etc/apt/sources.list.d/ros2.list

sudo apt update
sudo apt install -y ros-humble-ros-base \
  python3-colcon-common-extensions \
  ros-humble-std-msgs ros-humble-geometry-msgs \
  ros-humble-sensor-msgs ros-humble-tf2-ros \
  ros-humble-nav2-bringup ros-humble-imu-filter-madgwick \
  ros-humble-robot-state-publisher

환경설정:
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
echo "export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp" >> ~/.bashrc
source ~/.bashrc

3) 워크스페이스 구성
mkdir -p ~/ros2_ws/src && cd ~/ros2_ws/src
cp -r my_robot/ my_robot_slam/ my_robot_navigation/ \
      robot_control/ robot_tasks/ rf2o_laser_odometry/ \
      ros2_mpu9250_driver/ ydlidar_ros2_driver/ .

4) 의존성 패키지 설치
pip3 install flask flask-socketio eventlet requests
pip3 install adafruit-circuitpython-pca9685 adafruit-circuitpython-extended-bus
sudo apt install -y libeigen3-dev libboost-all-dev python3-dev libi2c-dev i2c-tools

5) 패키지별 설정 및 빌드

my_robot → URDF, EKF, imu_filter

my_robot_slam → SLAM, 위치추정, grid reporter

my_robot_navigation → Nav2 설정

robot_control → EC2 연동, Task coordinator

robot_tasks → Grid 이동, 리프트 제어

rf2o_laser_odometry, ros2_mpu9250_driver, ydlidar_ros2_driver → 센서 드라이버

각 패키지에서 colcon build 또는 cmake 빌드

6) 전체 빌드
cd ~/ros2_ws
colcon build --symlink-install
source install/setup.bash

7) 실행 방법
ros2 launch my_robot robot_bringup.launch.py
ros2 launch my_robot_slam slam.launch.py
ros2 launch my_robot_navigation navigation.launch.py
ros2 launch robot_tasks task_coordinator.launch.py
ros2 launch robot_control ec2_bridge.launch.py
ros2 launch ros2_mpu9250_driver mpu9250driver_launch.py
ros2 launch ydlidar_ros2_driver ydlidar_launch.py

8) 설정 및 파라미터
grid_points.yaml: 좌표/스팟 정의
ec2_bridge.py: server_url 수정
I2C 주소 확인: sudo i2cdetect -y 1

9) 트러블슈팅
빌드 오류 → sudo apt install --reinstall libeigen3-dev
ROS 토픽 미연결 → echo $ROS_DOMAIN_ID / 방화벽 UDP 7400~7500
IMU/라이다 데이터 없음 → I2C 그룹 권한 확인
TF 오류 → ros2 run tf2_tools view_frames

10) 모니터링 및 디버깅
ros2 topic list
ros2 node list
ros2 node info /node_name
ros2 service list

11) 보안 및 네트워크
sudo ufw allow 22/tcp
sudo ufw allow 7400:7500/udp
sudo ufw enable

ROS2 DDS 보안:
export ROS_SECURITY_STRATEGY=Enforce
export ROS_SECURITY_ENABLE_VALIDATION=true

12) 백업 및 복구
tar -czf robot_config_backup.tar.gz ~/ros2_ws/src/*/config/ ~/ros2_ws/src/*/launch/ ~/ros2_ws/src/*/urdf/
cp -r ~/ros2_ws/src/my_robot_slam/maps/ ~/backup/maps_$(date +%Y%m%d)/

13) 업데이트 및 유지보수
sudo apt update && sudo apt upgrade
sudo apt upgrade ros-humble-*
cd ~/ros2_ws
colcon build --symlink-install --cmake-args -DCMAKE_BUILD_TYPE=Release

14) 참고 자료

ROS2 Humble 공식 문서
Nav2 사용자 가이드
TF2 튜토리얼
MPU9250 데이터시트
YDLidar 문서