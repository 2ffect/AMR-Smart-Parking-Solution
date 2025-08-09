# resources/parking.py
from flask import Blueprint, request, jsonify, current_app
from models import Car, ParkingSpot, CarLog, db
from datetime import datetime
from flask_socketio import emit
import json, math

# 소켓을 외부에서 주입받기 위한 변수
socketio = None

parking_bp = Blueprint('parking', __name__, url_prefix='/parking')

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
            'created_at': car.created_at.strftime('%Y-%m-%d %H:%M:%S') if car.created_at else None,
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
    existing_car = Car.query.get(car_number)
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

###### 주차 알고리즘 → 빈칸 중 가장 빠른 id를 우선 배정
    def parking_algorithm():
        return ParkingSpot.query.filter_by(is_occupied=False).order_by(ParkingSpot.id).first()

    assigned_spot = parking_algorithm()

    if not assigned_spot:
        return jsonify({'error': '빈 주차면이 없습니다'}), 409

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

    return jsonify({'message': '입차 완료', 'spot': assigned_spot.spot_code})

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


#################################
# 아래부터는 로봇 위치관련 테스트 코드 절대 손 대지말것
# 실수로 수정 또는 삭제 할 경우 -> 김재희 바로 연락.
#################################
# robot_bp = Blueprint('robot', __name__, url_prefix='/robot')

# # 확실: 사각형 범위 매핑 예시. (단위/원점은 프로젝트 좌표계에 맞게 수정 필요 — 확실하지 않음)
# CODE_TO_POINT = {
#     "ENTRY": (0, 0),
#     "A1": (0, 1), "A2": (0, 2), "A3": (0, 3),
#     "B1": (1, 1), "B2": (1, 2), "B3": (1, 3),
#     "C1": (2, 1), "C2": (2, 2), "C3": (2, 3),
#     "EXIT": (2, 0),  # 서버 정의에 맞게 조정
# }
# POINT_TO_CODE = {v: k for k, v in CODE_TO_POINT.items()}

# def _nint(v: float) -> int:
#     # 0.5 스냅핑: 은행식 반올림 대신 항상 위로 스냅
#     return int(math.floor(v + 0.5))

# def find_spot_by_xy(x: float, y: float):
#     x = float(x)
#     y = float(y)
#     ix = _nint(x)
#     iy = _nint(y)
#     return POINT_TO_CODE.get((ix, iy))

# @robot_bp.route('/position', methods=['POST'])
# def robot_position():
#     """
#     요청 JSON 예:
#     { "x": 1, "y": 1 }
#     """
#     data = request.get_json(force=True)
#     x = data.get('x')
#     y = data.get('y')

#     if x is None or y is None:
#         return jsonify({"ok": False, "error": "x,y required"}), 400

#     spot_code = find_spot_by_xy(x, y)  # None이면 스팟 밖

#     # 프론트로 웹소켓 브로드캐스트
#     # payload에 좌표와 매핑된 스팟코드 동시 전송
#     emit('robot_position', {
#         "x": x, "y": y,
#         "spot_code": spot_code  # None일 수 있음 (스팟 외부)
#     }, broadcast=True, namespace='/')

#     return jsonify({"ok": True, "spot_code": spot_code})


#################################
# 아래부터는 로봇 위치관련 테스트 코드 절대 손 대지 말것
# 실수로 수정 또는 삭제 할 경우 -> 김재희 바로 연락.
#################################
robot_bp = Blueprint('robot', __name__, url_prefix='/robot')

def _nint(v: float) -> int:
    # 0.5 스냅핑: 은행식 반올림 대신 항상 위로 스냅
    return int(math.floor(v + 0.5))

def _point_to_code_from_db():
    # DB에 x,y가 채워진 항목만 사용
    rows = ParkingSpot.query.with_entities(ParkingSpot.spot_code, ParkingSpot.x, ParkingSpot.y).all()
    mapping = {}
    for code, x, y in rows:
        if x is None or y is None:
            continue
        try:
            mapping[(int(x), int(y))] = code
        except (ValueError, TypeError):
            continue
    return mapping

def find_spot_by_xy(x: float, y: float):
    x = float(x)
    y = float(y)
    ix = _nint(x)
    iy = _nint(y)

    # 무조건 DB 사용
    point_to_code = _point_to_code_from_db()
    return point_to_code.get((ix, iy))

@robot_bp.route('/position', methods=['POST'])
def robot_position():
    """
    요청 JSON 예:
    { "x": 1, "y": 1 }
    """
    data = request.get_json(force=True)
    x = data.get('x')
    y = data.get('y')

    if x is None or y is None:
        return jsonify({"ok": False, "error": "x,y required"}), 400

    spot_code = find_spot_by_xy(x, y)  # None이면 스팟 밖

    # 프론트로 웹소켓 브로드캐스트
    # payload에 좌표와 매핑된 스팟코드 동시 전송
    emit('robot_position', {
        "x": x, "y": y,
        "spot_code": spot_code  # None일 수 있음 (스팟 외부)
    }, broadcast=True, namespace='/')

    return jsonify({"ok": True, "spot_code": spot_code})

@robot_bp.route('/map', methods=['GET'])
def robot_map():
    # x,y가 존재하는 스팟만 반환
    rows = ParkingSpot.query.with_entities(
        ParkingSpot.spot_code, ParkingSpot.x, ParkingSpot.y
    ).all()
    data = {}
    for code, x, y in rows:
        if x is None or y is None:
            continue
        try:
            data[code] = [int(x), int(y)]
        except (TypeError, ValueError):
            continue
    return jsonify(data)
