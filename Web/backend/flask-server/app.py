<<<<<<< HEAD
from flask import Flask, jsonify, request
from flask_cors import CORS
from datetime import datetime

app = Flask(__name__)
CORS(app)


<<<<<<< HEAD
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
=======
# app.py
from flask import Flask, render_template
from flask_cors import CORS
from flask_socketio import SocketIO
from models import db
from resources import init_routes

# Flask 앱 생성
app = Flask(__name__,
        template_folder='../frontend/dist',
        static_folder='../frontend/dist')
CORS(app, resources={r"/parking/*": {"origins": "*"}})

# 데이터베이스 설정
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

=======
>>>>>>> 9a8f6c9 (Flask Server Setting)
# SocketIO 인스턴스 생성
socketio = SocketIO(app, cors_allowed_origins="*")

# 라우트 및 소켓 이벤트 등록
init_routes(app, socketio)

###test###
#@app.route('/')
#def index():
#    return "<h1>안녕하세요! Flask 서버가 EC2에서 정상적으로 동작중입니다!</h1>"
###test###

#index.html 연결

@app.route('/')
def index():
     return render_template('index.html')

# 서버 실행
if __name__ == '__main__':
    print('[Flask] 서버 시작됨 http://localhost:8000')
    socketio.run(app, host='0.0.0.0', port=8000, debug=True)
>>>>>>> a7cc522 (update:폴더수정)
