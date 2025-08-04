from flask import Blueprint, request, jsonify
from models import Car, ParkingSpot, db
from datetime import datetime

# 소켓을 외부에서 주입받기 위한 변수
socketio = None

parking_bp = Blueprint('parking', __name__, url_prefix='/parking')

# 소켓 이벤트 등록 함수
def register_socket_handlers(io):
    global socketio
    socketio = io

    @socketio.on('connect')
    def handle_connect():
        print('[SocketIO] 프론트엔드 연결됨')

    @socketio.on('request_update')
    def handle_request_update():
        print('[SocketIO] Vue가 업데이트 요청')

        # 차량 정보 조회
        cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
        car_data = [{
            'car_number': car.car_number,
            'spot': car.current_spot.spot_code,
            'status': '입차',
            'entry_time': car.created_at.strftime('%H:%M') if car.created_at else '',
        } for car in cars]

        # 주차면 정보 조회
        spots = ParkingSpot.query.all()
        spot_data = [{
            'id': spot.spot_code,
            'occupied': spot.is_occupied,
        } for spot in spots]

        socketio.emit('update_cars', {"cars": car_data})
        socketio.emit('update_spots', {"spots": spot_data})

# ===================== REST API =====================

@parking_bp.route('/exit', methods=['POST'])
def exit_car():
    data = request.json
    print(f"[출차 요청 수신] 차량번호: {data.get('car_number')}, 위치: {data.get('spot')}")
    # TODO: DB 출차 처리 + broadcast
    return jsonify({"message": "출차 요청 수신됨", "received": data})


@parking_bp.route('/move', methods=['POST'])
def move_car():
    data = request.json
    print(f"[차량 이동 요청 수신] 차량번호: {data.get('car_number')}, "
          f"현재 위치: {data.get('current_spot')} → 이동 대상: {data.get('target_spot')}")
    # TODO: DB 위치 변경 처리 + broadcast
    return jsonify({"message": "차량 이동 요청 수신됨", "received": data})


@parking_bp.route('/api/cars', methods=['GET'])
def get_cars():
    cars = Car.query.join(ParkingSpot, Car.current_spot_id == ParkingSpot.id).all()
    result = []
    for car in cars:
        result.append({
            'car_number': car.car_number,
            'spot': car.current_spot.spot_code,
            'status': '입차',
            'entry_time': car.created_at.strftime('%H:%M') if car.created_at else '',
        })
    return jsonify(result)


@parking_bp.route('/api/spots', methods=['GET'])
def get_spots():
    spots = ParkingSpot.query.all()
    result = []
    for spot in spots:
        result.append({
            'id': spot.spot_code,
            'occupied': spot.is_occupied,
        })
    return jsonify(result)


@parking_bp.route('/detect', methods=['POST'])
def detect_car():
    data = request.json
    car_number = data.get('car_number')

    if not car_number:
        return jsonify({'error': '차량 번호가 없습니다'}), 400

    # 이미 등록된 차량이면 알림만 브로드캐스트
    existing_car = Car.query.get(car_number)
    if existing_car:
        print(f"[Detect] 이미 등록된 차량: {car_number}")

        # 차량 상태 브로드캐스트 (중복 등록이어도 알림 필요시)
        if socketio:
            socketio.emit('new_car_detected', {
                'car_number': existing_car.car_number,
                'car_type': existing_car.car_type or '알 수 없음',
                'entry_time': existing_car.created_at.strftime('%H:%M') if existing_car.created_at else '',
                'spot': None  # 아직 주차되지 않았음
            })
            print('[SocketIO] 기존 차량 감지 브로드캐스트 완료')
        return jsonify({'message': '이미 등록된 차량 알림 전송 완료'}), 200

    # 새 차량 등록
    new_car = Car(
        car_number=car_number,
        created_at=datetime.now(),
        current_spot_id=None
    )
    db.session.add(new_car)
    db.session.commit()

    # 웹소켓 알림 브로드캐스트
    if socketio:
        socketio.emit('new_car_detected', {
            'car_number': new_car.car_number,
            'car_type': '알 수 없음',
            'entry_time': new_car.created_at.strftime('%H:%M'),
            'spot': None
        })
        print('[SocketIO] 신규 차량 감지 브로드캐스트 완료')
    else:
        print('[경고] socketio가 정의되지 않음')

    return jsonify({'message': '차량 감지 및 등록 완료'}), 200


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