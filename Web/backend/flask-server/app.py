# app.py
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from models import db
from resources import init_routes
import os

# ───────────────────────── 허용 오리진 파싱 ─────────────────────────
def _parse_allowed_origins():
    raw = os.getenv("ALLOWED_ORIGINS", "")
    items = [s.strip() for s in raw.split(",") if s.strip()]
    return items or [
        "http://localhost:5173",
        "http://localhost:5000",
        "http://i13a207.p.ssafy.io",
        "https://i13a207.p.ssafy.io",
        "http://43.201.70.237",
        "https://43.201.70.237",
    ]

ALLOWED_ORIGINS = _parse_allowed_origins()
print(f"[Flask] 허용 오리진: {ALLOWED_ORIGINS}")

# ───────────────────────── Flask/CORS ─────────────────────────
app = Flask(
    __name__,
    template_folder='../frontend/dist',
    static_folder='../frontend/dist',
    static_url_path=''
)
CORS(
    app,
    resources={r"/*": {
        "origins": ALLOWED_ORIGINS,
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": [
            "Content-Type", "X-Requested-With", "X-CSRFToken", "X-XSRF-TOKEN", "Authorization"
        ],
        "expose_headers": ["Content-Type"],
        "supports_credentials": True,
    }},
)

# ───────────────────────── DB ─────────────────────────
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

@app.teardown_appcontext
def shutdown_session(exception=None):
    db.session.remove()

# ───────────────────────── Socket.IO ─────────────────────────
# 진단/로봇 클라이언트 편의를 위해 CORS는 일단 전체 허용(*). 필요시 ALLOWED_ORIGINS로 축소.
socketio = SocketIO(
    app,
    cors_allowed_origins="*"
)

# 기존 HTTP/소켓 라우트 등록
init_routes(app, socketio)

# ───────────────────────── 로봇 연동(추가) ─────────────────────────
# A) spot 좌표 API (지금은 하드코딩; 추후 DB 테이블로 대체 가능)
SPOTS = [
    {"id": 100, "spot_code":"0-0", "x":0.502, "y":0.525, "yaw":176.115},
    {"id": 101, "spot_code":"1-0", "x":0.464, "y":0.239, "yaw":174.926},
    {"id": 102, "spot_code":"2-0", "x":0.422, "y":-0.066, "yaw":176.471},
    {"id": 103, "spot_code":"3-0", "x":0.396, "y":-0.361, "yaw":176.062},
    {"id": 110, "spot_code":"3-1", "x":-0.057, "y":-0.289, "yaw":174.610},
    {"id": 111, "spot_code":"2-1", "x":-0.026, "y":-0.003, "yaw":175.274},
    {"id": 112, "spot_code":"1-1", "x":0.008,  "y":0.291, "yaw":175.148},
    {"id": 113, "spot_code":"0-1", "x":0.065,  "y":0.581, "yaw":176.522},
    {"id": 120, "spot_code":"0-2", "x":-0.399, "y":0.631, "yaw":176.481},
    {"id": 121, "spot_code":"1-2", "x":-0.430, "y":0.337, "yaw":175.702},
    {"id": 122, "spot_code":"2-2", "x":-0.465, "y":0.040, "yaw":175.256},
    {"id": 123, "spot_code":"3-2", "x":-0.522, "y":-0.241, "yaw":174.261},
]

@app.get("/parking/api/spots")
def get_spots():
    return jsonify(SPOTS)

# B) 테스트용 플랜 emit — 경로형
#    예: /emit/robot_plan?path=0-0,1-0,2-0
@app.get("/emit/robot_plan")
def http_emit_robot_plan():
    path_str = request.args.get("path", "0-0,1-0,2-0")
    path = [{"spot_code": k.strip()} for k in path_str.split(",") if k.strip()]
    payload = {"path": path}
    socketio.emit("robot_plan", payload)
    print(f"[emit] robot_plan {payload}")
    return {"ok": True, "sent": payload}

# C) 테스트용 플랜 emit — 단계형(move→pick→move→drop)
@app.get("/emit/plan_created")
def http_emit_plan_created():
    payload = {
        "steps": [
            {"type":"move","path":[{"spot_code":"0-0"},{"spot_code":"1-0"}]},
            {"type":"pick","spot":"1-0"},
            {"type":"move","path":[{"spot_code":"2-0"}]},
            {"type":"drop","spot":"2-0"}
        ]
    }
    socketio.emit("plan_created", payload)
    print(f"[emit] plan_created {payload}")
    return {"ok": True, "sent": payload}

# (선택) 로봇 리포트 REST — 필요해지면 주석 해제
# @app.post("/robot/position")
# def robot_position():
#     data = request.get_json(force=True) or {}
#     print(f"[robot_position] {data}")
#     return {"ok": True}
#
# @app.post("/robot/mark-spot")
# def mark_spot():
#     data = request.get_json(force=True) or {}
#     print(f"[mark_spot] {data}")
#     return {"ok": True}

# D) 세션 관리/중계(기존 유지)
robot_session_id = None

@socketio.on('connect')
def handle_connect():
    """기본 네임스페이스 연결 허용(거부 금지)."""
    try:
        from flask import request as _req
        print('[SocketIO] connect OK:', _req.sid, dict(_req.args) if _req.args else {})
    except Exception as e:
        print('[SocketIO] connect logging error:', e)

@socketio.on('disconnect')
def handle_disconnect():
    global robot_session_id
    print(f'[SocketIO] 클라이언트 연결 해제: {request.sid}')
    if robot_session_id == request.sid:
        robot_session_id = None
        print('[SocketIO] 로봇 세션 초기화')

@socketio.on('robot_position_update')
def handle_robot_position(data):
    global robot_session_id
    if robot_session_id != request.sid:
        robot_session_id = request.sid
        print(f"[SocketIO] 로봇 세션 식별: {robot_session_id}")
    emit('new_robot_position', data, broadcast=True, include_self=False)

@socketio.on('goal_from_browser')
def handle_goal_from_browser(data):
    """브라우저에서 수신 → 로봇 1:1 전송 + 표준 이벤트 브로드캐스트(브릿지용)"""
    print(f'[SocketIO] 브라우저로부터 목표 수신: {data}')
    if robot_session_id:
        emit('execute_goal', data, room=robot_session_id)
        print(f'[SocketIO] 로봇 세션으로 목표 전달: {robot_session_id}')
    else:
        print('[SocketIO] 목표 수신했으나 연결된 로봇이 없음')

    # 브릿지가 구독하는 표준 이벤트도 같이 쏘기 (선택)
    if isinstance(data, dict) and 'path' in data:
        path = data['path']
        if path and isinstance(path[0], str):
            payload = {"path": [{"spot_code": k} for k in path]}
        else:
            payload = {"path": path}
        socketio.emit("robot_plan", payload)
        print(f"[emit] robot_plan {payload}")
    elif isinstance(data, dict) and 'steps' in data:
        socketio.emit("plan_created", {"steps": data["steps"]})
        print(f"[emit] plan_created {data['steps']}")

# ───────────────────────── 기본 라우트 ─────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

from flask import jsonify

@app.route('/emit/plan_created', methods=['POST'])
def emit_plan_created():
    try:
        payload = request.get_json(silent=True) or {}
        steps = payload.get('steps', [])
        if not isinstance(steps, list) or not steps:
            return jsonify({"ok": False, "error": "steps must be a non-empty list"}), 400
        # 웹소켓으로 브릿지(젯슨)에게 steps 전송
        socketio.emit('plan_created', {"steps": steps})
        return jsonify({"ok": True, "sent": {"steps": steps}})
    except Exception as e:
        return jsonify({"ok": False, "error": str(e)}), 500

# ───────────────────────── 실행 ─────────────────────────
if __name__ == '__main__':
    print('[Flask] 서버 시작됨 http://0.0.0.0:8000')
    socketio.run(
        app,
        host='0.0.0.0',
        port=8000,
        debug=False,
        use_reloader=False,
    )

