from flask import Blueprint, request, jsonify

parking_bp = Blueprint('parking', __name__, url_prefix='/parking')

@parking_bp.route('/exit', methods=['POST'])
def exit_car():
    data = request.json
    print(f"[출차 요청 수신] 차량번호: {data.get('car_number')}, 위치: {data.get('spot')}")
    return jsonify({"message": "출차 요청 수신됨", "received": data})

@parking_bp.route('/move', methods=['POST'])
def move_car():
    data = request.json
    print(f"[차량 이동 요청 수신] 차량번호: {data.get('car_number')}, "
          f"현재 위치: {data.get('current_spot')} → 이동 대상: {data.get('target_spot')}")
    return jsonify({"message": "차량 이동 요청 수신됨", "received": data})
