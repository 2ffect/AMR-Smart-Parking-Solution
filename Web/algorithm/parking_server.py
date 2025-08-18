"""
스마트 주차장 Flask 서버
실제 시연 환경용 - 웹캠, 하드웨어, Vue 프론트엔드 연동
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import json
import logging
import threading
import time
from datetime import datetime
from typing import Dict, List, Optional

# 기존 알고리즘 모듈 import
from algorithm import (
    process_entry, process_exit, get_parking_status, 
    reset_parking, parking_grid, visualize
)

# 하드웨어 통신 모듈 import
from hardware_client import HardwareClient, SimulatedHardwareClient

# Flask 앱 설정
app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart_parking_secret_2024'
CORS(app, origins="*")  # Vue 프론트엔드와 통신
socketio = SocketIO(app, cors_allowed_origins="*")

# 로깅 설정
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('parking_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# 하드웨어 통신 설정
HARDWARE_WEBSOCKET_URL = "ws://localhost:8765"  # 하드웨어 웹소켓 주소
USE_SIMULATION = True  # 실제 하드웨어 없이 시뮬레이션 모드

# 하드웨어 클라이언트 초기화
if USE_SIMULATION:
    hardware_client = SimulatedHardwareClient()
else:
    hardware_client = HardwareClient(HARDWARE_WEBSOCKET_URL)

class ParkingSystemServer:
    def __init__(self):
        self.processing_lock = threading.Lock()
        self.active_operations = {}  # 진행 중인 작업 추적
        
    def validate_license_plate(self, plate: str) -> bool:
        """번호판 형식 검증"""
        if not plate or len(plate) < 5:
            return False
        
        # 기본적인 한국 번호판 형식 체크 (12가3456)
        # 실제 환경에 맞게 수정 필요
        import re
        pattern = r'^[0-9]{2,3}[가-힣][0-9]{4}$'
        return bool(re.match(pattern, plate))
    
    def send_to_hardware(self, command_type: str, data: Dict) -> bool:
        """하드웨어로 명령 전송"""
        try:
            return hardware_client.send_command(command_type, data)
        except Exception as e:
            logger.error(f"하드웨어 통신 오류: {e}")
            return False
    
    def process_vehicle_entry(self, license_plate: str) -> Dict:
        """차량 입차 처리"""
        with self.processing_lock:
            try:
                # 번호판 검증
                if not self.validate_license_plate(license_plate):
                    return {
                        'success': False,
                        'message': '잘못된 번호판 형식',
                        'license_plate': license_plate
                    }
                
                # 알고리즘 실행
                result = process_entry(license_plate)
                
                if result['success']:
                    # 하드웨어에 경로 전송
                    hardware_data = {
                        "vehicle_id": license_plate,
                        "action": "entry",
                        "target_position": result['parking_position'],
                        "path": result['path'],
                        "total_moves": result['moves']
                    }
                    
                    if self.send_to_hardware("VEHICLE_ENTRY", hardware_data):
                        # 프론트엔드에 상태 업데이트 브로드캐스트
                        socketio.emit('parking_status_update', {
                            'action': 'entry',
                            'vehicle': license_plate,
                            'position': result['parking_position'],
                            'status': get_parking_status()
                        })
                        
                        logger.info(f"입차 성공: {license_plate} -> {result['parking_position']}")
                        
                return result
                
            except Exception as e:
                logger.error(f"입차 처리 오류: {e}")
                return {
                    'success': False,
                    'message': f'시스템 오류: {str(e)}',
                    'license_plate': license_plate
                }
    
    def process_vehicle_exit(self, license_plate: str = None, position: tuple = None) -> Dict:
        """차량 출차 처리"""
        with self.processing_lock:
            try:
                # 번호판 또는 위치로 차량 찾기
                if license_plate:
                    target_vehicle = license_plate
                elif position:
                    # 위치에서 차량 찾기
                    target_vehicle = None
                    for vid, pos in parking_grid.items():
                        if pos == position:
                            target_vehicle = vid
                            break
                    
                    if not target_vehicle:
                        return {
                            'success': False,
                            'message': f'위치 {position}에 차량이 없습니다'
                        }
                else:
                    return {
                        'success': False,
                        'message': '번호판 또는 위치 정보가 필요합니다'
                    }
                
                # 알고리즘 실행
                result = process_exit(target_vehicle)
                
                if result['success']:
                    # 하드웨어에 명령 전송
                    hardware_data = {
                        "vehicle_id": target_vehicle,
                        "action": "exit",
                        "exit_type": result['exit_type'],
                        "total_moves": result['total_moves'],
                        "steps": result['steps']
                    }
                    
                    if self.send_to_hardware("VEHICLE_EXIT", hardware_data):
                        # 프론트엔드에 상태 업데이트
                        socketio.emit('parking_status_update', {
                            'action': 'exit',
                            'vehicle': target_vehicle,
                            'exit_type': result['exit_type'],
                            'status': get_parking_status()
                        })
                        
                        logger.info(f"출차 성공: {target_vehicle} ({result['exit_type']})")
                
                return result
                
            except Exception as e:
                logger.error(f"출차 처리 오류: {e}")
                return {
                    'success': False,
                    'message': f'시스템 오류: {str(e)}'
                }

# 서버 인스턴스
parking_server = ParkingSystemServer()

# ============== REST API 엔드포인트 ==============

@app.route('/api/status', methods=['GET'])
def api_get_status():
    """주차장 현재 상태 조회"""
    try:
        status = get_parking_status()
        return jsonify({
            'success': True,
            'data': status
        })
    except Exception as e:
        logger.error(f"상태 조회 오류: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

@app.route('/api/entry', methods=['POST'])
def api_vehicle_entry():
    """차량 입차 처리 (웹캠에서 호출)"""
    try:
        data = request.get_json()
        license_plate = data.get('license_plate', '').strip()
        
        if not license_plate:
            return jsonify({
                'success': False,
                'message': '번호판 정보가 필요합니다'
            }), 400
        
        result = parking_server.process_vehicle_entry(license_plate)
        
        status_code = 200 if result['success'] else 400
        return jsonify(result), status_code
        
    except Exception as e:
        logger.error(f"입차 API 오류: {e}")
        return jsonify({
            'success': False,
            'message': '서버 오류가 발생했습니다'
        }), 500

@app.route('/api/exit', methods=['POST'])
def api_vehicle_exit():
    """차량 출차 처리 (Vue 프론트에서 호출)"""
    try:
        data = request.get_json()
        license_plate = data.get('license_plate')
        position = data.get('position')  # [row, col] 형태
        
        # position이 리스트로 온 경우 튜플로 변환
        if position and isinstance(position, list) and len(position) == 2:
            position = tuple(position)
        
        result = parking_server.process_vehicle_exit(
            license_plate=license_plate,
            position=position
        )
        
        status_code = 200 if result['success'] else 400
        return jsonify(result), status_code
        
    except Exception as e:
        logger.error(f"출차 API 오류: {e}")
        return jsonify({
            'success': False,
            'message': '서버 오류가 발생했습니다'
        }), 500

@app.route('/api/reset', methods=['POST'])
def api_reset_parking():
    """주차장 초기화 (관리자용)"""
    try:
        result = reset_parking()
        
        # 프론트엔드에 초기화 알림
        socketio.emit('parking_status_update', {
            'action': 'reset',
            'status': get_parking_status()
        })
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"초기화 오류: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500

# ============== 웹소켓 이벤트 ==============

@socketio.on('connect')
def handle_connect():
    """클라이언트 연결"""
    logger.info(f"클라이언트 연결: {request.sid}")
    emit('connection_response', {
        'status': 'connected',
        'parking_status': get_parking_status()
    })

@socketio.on('disconnect')
def handle_disconnect():
    """클라이언트 연결 해제"""
    logger.info(f"클라이언트 연결 해제: {request.sid}")

@socketio.on('request_status')
def handle_status_request():
    """실시간 상태 요청"""
    emit('parking_status_update', {
        'status': get_parking_status()
    })

# ============== 하드웨어 통신 ==============

def init_hardware_connection():
    """하드웨어 연결 초기화"""
    try:
        if not USE_SIMULATION:
            # 실제 하드웨어 연결
            def on_connected():
                logger.info("하드웨어 연결 성공")
                socketio.emit('hardware_status', {'connected': True})
            
            def on_disconnected():
                logger.warning("하드웨어 연결 해제")
                socketio.emit('hardware_status', {'connected': False})
            
            def on_message(data):
                logger.info(f"하드웨어 메시지: {data}")
                # 하드웨어에서 온 완료 신호 등을 처리
                socketio.emit('hardware_message', data)
            
            hardware_client.set_callbacks(
                on_connected=on_connected,
                on_disconnected=on_disconnected,
                on_message=on_message
            )
            
            return hardware_client.connect()
        else:
            # 시뮬레이션 모드
            hardware_client.connect()
            logger.info("시뮬레이션 모드로 하드웨어 연결")
            return True
            
    except Exception as e:
        logger.error(f"하드웨어 연결 실패: {e}")
        return False

# ============== 개발/테스트용 엔드포인트 ==============

@app.route('/api/test/entry/<license_plate>', methods=['GET'])
def test_entry(license_plate):
    """테스트용 입차 (GET 방식)"""
    result = parking_server.process_vehicle_entry(license_plate)
    return jsonify(result)

@app.route('/api/test/exit/<license_plate>', methods=['GET'])
def test_exit(license_plate):
    """테스트용 출차 (GET 방식)"""
    result = parking_server.process_vehicle_exit(license_plate=license_plate)
    return jsonify(result)

@app.route('/api/test/visualize', methods=['GET'])
def test_visualize():
    """테스트용 시각화 (콘솔 출력)"""
    visualize()
    return jsonify({
        'success': True,
        'message': '콘솔에서 주차장 상태를 확인하세요'
    })

# ============== 서버 실행 ==============

if __name__ == '__main__':
    logger.info("🚗 스마트 주차장 서버 시작")
    
    # 하드웨어 연결 초기화
    threading.Thread(target=init_hardware_connection, daemon=True).start()
    
    # Flask-SocketIO 서버 실행
    socketio.run(
        app,
        host='0.0.0.0',  # 외부 접근 허용
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )