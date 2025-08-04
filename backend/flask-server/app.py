from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)


parking_spots = [
    {"id": "A1", "status": "occupied", "license_plate": "12가3456", "time": "09:30"},
    {"id": "A2", "status": "available"},
    {"id": "A3", "status": "occupied", "license_plate": "78나9012", "time": "10:32"},
    {"id": "B1", "status": "occupied", "license_plate": "34다5678", "time": "08:15"},
    {"id": "B2", "status": "available"},
    {"id": "B3", "status": "occupied", "license_plate": "90라1234", "time": "07:45"},
]

@app.route('/')
def home():
    return jsonify({
        "message": "주차장 관리 API",
        "version": "1.0",
        "timestamp": datetime.now().isformat()
    })

# 전체 주차면 조회
@app.route('/api/parking/spots', methods=['GET'])
def get_all_spots():
    occupied = len([spot for spot in parking_spots if spot["status"] == "occupied"])
    available = len(parking_spots) - occupied

    return jsonify({
        "success": True,
        "data": {
            "total": len(parking_spots),
            "occupied": occupied,
            "available": available,
            "occupancy_rate": round((occupied / len(parking_spots)) * 100, 1),
            "spots": parking_spots
        }
    })

@app.route('/api/parking/exit-request', methods=['POST'])
def exit_request():
    data = request.get_json()

    license_plate = data.get('license_plate')
    if not license_plate:
        return jsonify({
            "success": False,
            "error": "차량이 존재하지 않습니다다."
        }), 400
        
    return jsonify({
        "success": True,
        "message": f"{license_plate} 차량이 출차되었습니다."
    })
    # spot = next((s for s in parking_spots if s["license_plate"] == license_plate), None)
    # if not spot:
    #     return jsonify({
    #         "success": False,
    #         "error": "차량이 존재하지 않습니다."
    #     }), 400
    
    # if not spot:
    #     return jsonify({
    #         "success": False,
    #         "error": "주차면을 찾을 수 없습니다."
    #     }), 404
    # if spot["status"] != "occupied":
    #     return jsonify({
    #         "success": False,
    #         "error": "현재 주차중이 아닙니다"
    #     }), 400
    
    # spot["exit_requested"] = True
    # spot["exit_requested_time"] = datetime.now().isoformat()

    # return jsonify({
    #     "success": True,
    #     "message": f"{spot_id} 주차면 출차 요청이 완료되었습니다",
    #     "data": spot
    # })

if __name__ == '__main__':
    app.run()