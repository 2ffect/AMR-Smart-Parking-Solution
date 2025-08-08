# resources/parking.py
from flask import Blueprint, request, jsonify, current_app
from models import Car, ParkingSpot, CarLog, db
from datetime import datetime
from flask_socketio import emit
import json

# 소켓을 외부에서 주입받기 위한 변수
socketio = None

parking_bp = Blueprint('parking', __name__, url_prefix='/parking')

# # 소켓 이벤트 등록 함수
# def register_socket_handlers(io):
#     global socketio
#     socketio = io

#     @socketio.on('connect')
#     def handle_connect():
#         print('[SocketIO] 프론트엔드 연결됨')

#     @socketio.on('request_update')
#     def handle_request_update():
#         print('[SocketIO] Vue가 업데이트 요청')

#         # 차량 정보 조회
#         cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
#         car_data = [{
#             'car_number': car.car_number,
#             'spot': car.current_spot.spot_code,
#             'status': '입차',
#             'entry_time': car.created_at.strftime('%H:%M') if car.created_at else '',
#         } for car in cars]

#         # 주차면 정보 조회
#         spots = ParkingSpot.query.all()
#         spot_data = []
#         for spot in spots:
#             car = Car.query.filter_by(current_spot_id=spot.id).first()
#             spot_data.append({
#                 'id': spot.id,
#                 'spot_code': spot.spot_code,
#                 'occupied': spot.is_occupied,
#                 'car': {
#                     'car_number': car.car_number,
#                     'entry_time': car.created_at.strftime('%H:%M') if car.created_at else ''
#                 } if car else None
#             })

#         socketio.emit('update_cars', {"cars": car_data})
#         socketio.emit('update_spots', {"spots": spot_data})

# 소켓 이벤트 등록 함수
def register_socket_handlers(io):
    global socketio
    socketio = io

    def _broadcast_full_state():
        # --- 차량 정보 ---
        cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
        car_data = [{
            'car_number': car.car_number,
            'spot': car.current_spot.spot_code,
            'status': '입차',
            'entry_time': car.created_at.strftime('%H:%M') if car.created_at else '',
        } for car in cars]

        # --- 주차면 정보 ---
        spots = ParkingSpot.query.all()
        spot_data = []
        for spot in spots:
            car = Car.query.filter_by(current_spot_id=spot.id).first()
            spot_data.append({
                'id': spot.id,
                'spot_code': spot.spot_code,
                'occupied': spot.is_occupied,
                'car': {
                    'car_number': car.car_number,
                    'entry_time': car.created_at.strftime('%H:%M') if car.created_at else ''
                } if car else None
            })

        # --- 최근 로그 정보 ---
        logs_data = _serialize_recent_logs(10)

        # --- 브로드캐스트 ---
        socketio.emit('update_cars', {"cars": car_data})
        socketio.emit('update_spots', {"spots": spot_data})
        socketio.emit('update_logs', logs_data)

    @socketio.on('connect')
    def handle_connect():
        print('[SocketIO] 프론트엔드 연결됨')
        _broadcast_full_state()  # 최초 접속 시 전체 상태 즉시 전송

    @socketio.on('request_update')
    def handle_request_update():
        print('[SocketIO] Vue가 업데이트 요청')
        _broadcast_full_state()  # 요청 시 전체 상태 재전송

def _serialize_recent_logs(limit=10):
    logs = (
        db.session.query(CarLog, ParkingSpot.spot_code)
        .join(ParkingSpot, CarLog.spot_id == ParkingSpot.id)
        .order_by(CarLog.created_at.desc())
        .limit(limit)
        .all()
    )

    result = []
    for log, spot_code in logs:
        label = {
            'entry': '입차',
            'exit': '출차',
            'move': f'이동 ({log.message})'
        }.get(log.action_type, '기타')

        emoji = {
            'entry': '🟢',
            'exit': '🔴',
            'move': '🔵'
        }.get(log.action_type, '⚪')

        result.append({
            "action_type": log.action_type,
            "type": log.action_type,
            "car_number": log.car_number,
            "time": log.created_at.strftime("%H:%M") if log.created_at else "",
            "spot": spot_code,
            "label": f"{emoji} {label}"
        })
    return result


# ===================== REST API =====================

@parking_bp.route('/api/cars', methods=['GET'])
def get_cars():
    cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
    result = []
    for car in cars:
        result.append({
            'car_number': car.car_number,
            'spot_code': car.current_spot.spot_code,
            'spot_id': car.current_spot.id,
            'status': '입차',
            'entry_time': car.created_at.strftime('%H:%M') if car.created_at else ''
        })

    return current_app.response_class(
        response=json.dumps(result, ensure_ascii=False),
        mimetype='application/json'
    )

@parking_bp.route('/api/spots', methods=['GET'])
def get_spots():
    spots = ParkingSpot.query.all()
    result = []
    for spot in spots:
        car = Car.query.filter_by(current_spot_id=spot.id).first()
        result.append({
            'id': spot.id,
            'spot_code': spot.spot_code,
            'occupied': spot.is_occupied,
            'car': {
                'car_number': car.car_number,
                'entry_time': car.created_at.strftime('%H:%M') if car.created_at else ''
            } if car else None
        })
    return jsonify(result)


@parking_bp.route('/api/logs', methods=['GET'])
def get_logs():
    return jsonify(_serialize_recent_logs(10))

@parking_bp.route('/detect', methods=['POST'])
def detect_car():
    data = request.json
    car_number = data.get('car_number')

    if not car_number:
        return jsonify({'error': '차량 번호가 없습니다'}), 400

    # 이미 등록된 차량이면 알림만 송신
    # existing_car = Car.query.get(car_number)
    existing_car = Car.query.filter_by(car_number=car_number).first()
    if existing_car:
        print(f"[Detect] 이미 등록된 차량: {car_number}")

        if socketio:
            socketio.emit('new_car_detected', {
                'car_number': existing_car.car_number,
                'entry_time': existing_car.created_at.strftime('%H:%M') if existing_car.created_at else '',
                'spot': existing_car.current_spot.spot_code if existing_car.current_spot else None 
            })
            print('[SocketIO] 기존 차량 감지 브로드캐스트 완료')
        return jsonify({'message': '이미 등록된 차량 입니다.'}), 200

    
    # [entry][A1][A2][A3]
    # [camera][B1][B2][B3]
    # [exit][C1][C2][C3]
    # A2, B3, C3 이미 주차되어있음.
    # ENTRY_PATH = entry -> A1 -> B1 -> B2
    # EXIT_PATH = B1 -> C1 -> exit

    
    ENTRY_PATH = {
        'path': ['A1', 'B1'],
        'spot': 'B2'
    }

    # 주차 알고리즘 - 우선순위 기반 + 경로 계산
    def parking_algorithm():
        spot = ParkingSpot.query.filter_by(spot_code='B2', is_occupied=False).first()
        
        return {
            'spot': spot,
            'path': ['entry', 'A1', 'B1', 'B2']
        } if spot else None
        # return ParkingSpot.query.filter_by(is_occupied=False).order_by(ParkingSpot.id).first()

    assigned_result = parking_algorithm()
    print(f"assigned_result: {assigned_result}")

    if not assigned_result or not assigned_result['spot']:
        return jsonify({'error': '빈 주차면이 없습니다'}), 409

    assigned_spot = assigned_result['spot']
    entry_path = assigned_result['path']
    
    print(f"assigned_spot: {assigned_spot}")
    if assigned_spot:
        print(f"  - ID: {assigned_spot.id}")
        print(f"  - Spot Code: {assigned_spot.spot_code}")
        print(f"  - Is Occupied: {assigned_spot.is_occupied}")
    else:
        print("  - None (no available spot)")

    # 차량 등록 및 주차면 점유
    now = datetime.now()
    new_car = Car(
        car_number=car_number,
        created_at=now,
        current_spot_id=assigned_spot.id
    )
    db.session.add(new_car)
    db.session.commit()

    # 입차 로그 기록
    log = CarLog(
        car_number=car_number,
        spot_id=assigned_spot.id,
        action_type='entry',               # ← is_entry 대신 action_type 사용
        message=None,
        created_at=now
    )
    db.session.add(log)
    assigned_spot.is_occupied = True
    db.session.commit()

    # 프론트로 SocketIO 이벤트 전송
    if socketio:
        # 신규 차량 감지
        socketio.emit('new_car_detected', {
            'car_number': car_number,
            'entry_time': now.strftime('%H:%M'),
            'spot': assigned_spot.spot_code
        })
        print('[SocketIO] 신규 차량 감지 + 주차 배정 브로드캐스트 완료')

        # 차량 목록 업데이트
        cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
        car_data = [{
            'car_number': car.car_number,
            'spot': car.current_spot.spot_code,
            'spot_id': car.current_spot.id,
            'status': '입차',
            'entry_time': car.created_at.strftime('%H:%M') if car.created_at else '',
        } for car in cars]
        socketio.emit('update_cars', {"cars": car_data})
        print('[SocketIO] update_cars 브로드캐스트 완료')

        # 주차면 목록 업데이트
        spots = ParkingSpot.query.all()
        spot_data = []
        for spot in spots:
            car = Car.query.filter_by(current_spot_id=spot.id).first()
            spot_data.append({
                'id': spot.id,
                'spot_code': spot.spot_code,
                'occupied': spot.is_occupied,
                'car': {
                    'car_number': car.car_number,
                    'entry_time': car.created_at.strftime('%H:%M') if car.created_at else ''
                } if car else None
            })
        socketio.emit('update_spots', {"spots": spot_data})
        print('[SocketIO] update_spots 브로드캐스트 완료')

    # update_logs 브로드캐스트 (직렬화 함수 사용)
    socketio.emit('update_logs', _serialize_recent_logs(10))
    print('[SocketIO] update_logs 브로드캐스트 완료')

    print(f"[DEBUG] entry_path: {entry_path}")
    
    return jsonify({
        'message': '입차 완료',
        'spot': assigned_spot.spot_code,
        'entry_path': entry_path
    })

# @parking_bp.route('/exit', methods=['POST'])
# def exit_car():
#     data = request.json or {}
#     car_number = data.get('car_number')
#     spot_id = data.get('spot_id')
#     spot_code = data.get('spot_code') or data.get('spot')

#     car = Car.query.get(car_number) if car_number else None
#     spot = ParkingSpot.query.get(spot_id) if spot_id else None
#     if not spot and spot_code:
#         spot = ParkingSpot.query.filter_by(spot_code=spot_code).first()

#     if not car or not spot:
#         return jsonify({'success': False, 'error': '차량 또는 주차면 정보 없음'})

#     # 로그 저장 (action_type='exit')
#     log = CarLog(
#         car_number=car.car_number,
#         spot_id=spot.id,
#         action_type='exit',
#         message=None,
#         created_at=datetime.now()
#     )
#     db.session.add(log)

#     # 차량 삭제 및 주차면 상태 갱신
#     db.session.delete(car)
#     spot.is_occupied = False
#     db.session.commit()

#     # 최근 로그 10개 브로드캐스트
#     socketio.emit('update_logs', _serialize_recent_logs(10))
#     socketio.emit('update_request')

#     return jsonify({'success': True, 'message': '출차 완료'})

@parking_bp.route('/exit', methods=['POST'])
def exit_car():
    data = request.json or {}
    car_number = data.get('car_number')
    if not car_number:
        return jsonify({'success': False, 'error': 'car_number가 필요합니다'}), 400

    car = Car.query.get(car_number)
    if not car:
        return jsonify({'success': False, 'error': '차량을 찾을 수 없습니다'}), 404

    # DB의 현재 위치를 기반으로 
    spot = ParkingSpot.query.get(car.current_spot_id)
    if not spot:
        return jsonify({'success': False, 'error': '현재 주차면을 찾을 수 없습니다'}), 404

    EXIT_PATH = {
        'path': ['B1', 'C1', 'EXIT']
    }
    if spot and car:
        db.session.delete(car)
        db.session.delete(spot)
        db.session.commit()
        
        return jsonify({
            'success': True,
            'message': '출차 완료',
            'exit_path': EXIT_PATH
        })
        
    # 로그 저장
    db.session.add(CarLog(
        car_number=car.car_number,
        spot_id=spot.id,
        action_type='exit',
        message=None,
        created_at=datetime.now()
    ))

    # 순서: spot -> car 삭제 -> commit
    spot.is_occupied = False
    db.session.delete(car)
    db.session.commit()

    socketio.emit('update_cars')
    socketio.emit('update_spots')
    socketio.emit('update_logs', _serialize_recent_logs(10))

    return jsonify({'success': True, 'message': '출차 완료'})


@parking_bp.route('/move', methods=['POST'])
def move_car():
    data = request.json or {}

    car_number = data.get('car_number')
    current_spot_id = data.get('current_spot')   # 반드시 ID
    target_spot_id = data.get('target_spot')     # 반드시 ID

    # 필수값 검사
    if not car_number or target_spot_id is None:
        return jsonify({"success": False, "error": "필수 데이터 누락"}), 400

    # 동일 자리로 이동 방지
    if current_spot_id == target_spot_id:
        return jsonify({"success": False, "error": "같은 주차면으로는 이동할 수 없습니다."}), 400

    car = Car.query.get(car_number)
    current_spot = ParkingSpot.query.get(current_spot_id) if current_spot_id else None
    target_spot = ParkingSpot.query.get(target_spot_id)

    if not car or not target_spot:
        return jsonify({"success": False, "error": "차량 또는 주차면 정보 없음"}), 404

    # 현재 차량이 점유 중인 자리 일치 여부(선택사항)
    if current_spot_id and car.current_spot_id != current_spot_id:
        return jsonify({"success": False, "error": "선택된 현재 주차면 정보가 실제와 다릅니다."}), 409

    # 대상 주차면 점유 여부
    if target_spot.is_occupied:
        return jsonify({"success": False, "error": "이동 대상 주차면이 이미 점유됨"}), 409

    # ---- 상태 갱신 ----
    # 1) 차량의 현재 위치를 대상 자리로 변경
    car.current_spot_id = target_spot.id

    # 2) 주차면 점유 정보 갱신
    if current_spot:
        current_spot.is_occupied = False
    target_spot.is_occupied = True

    # 3) 이동 로그 기록
    log = CarLog(
        car_number=car.car_number,
        spot_id=target_spot.id,
        action_type='move',
        message=f"{current_spot.spot_code if current_spot else '-'} → {target_spot.spot_code}",
        created_at=datetime.now()
    )
    db.session.add(log)
    db.session.commit()

    # 브로드캐스트
    socketio.emit('update_cars')
    socketio.emit('update_spots')
    socketio.emit('update_logs', _serialize_recent_logs(10))

    return jsonify({
        "success": True,
        "message": "차량 이동 완료",
    })


@parking_bp.route('/assign', methods=['POST'])
def assign_car():
    data = request.json
    car_number = data.get('car_number')
    spot_code = data.get('spot_code')

    if not car_number or not spot_code:
        return jsonify({'error': '필수 데이터 누락'}), 400

    car = Car.query.get(car_number)
    spot = ParkingSpot.query.filter_by(spot_code=spot_code).first()

    if not car or not spot:
        return jsonify({'error': '차량 또는 주차면 없음'}), 404

    if spot.is_occupied:
        return jsonify({'error': '이미 점유된 주차면'}), 409

    car.current_spot_id = spot.id
    spot.is_occupied = True
    db.session.commit()

    socketio.emit('update_request')
    return jsonify({'message': '차량 주차 배정 완료'})
