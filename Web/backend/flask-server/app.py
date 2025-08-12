# app.py
from flask import Flask, render_template, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
from models import db
from resources import init_routes
import os

# 허용 오리진 목록
def _parse_allowed_origins():
    raw = os.getenv("ALLOWED_ORIGINS", "")
    items = [s.strip() for s in raw.split(",") if s.strip()]
    # 기본값: 로컬, 도메인/퍼블릭IP의 http/https
    return items or [
        "http://localhost:5173",
        "http://i13a207.p.ssafy.io",
        "https://i13a207.p.ssafy.io",
        "http://43.201.70.237",
        "https://43.201.70.237",
    ]

ALLOWED_ORIGINS = _parse_allowed_origins()
print(f"[Flask] 허용 오리진: {ALLOWED_ORIGINS}")

# Flask 앱 생성
app = Flask(
    __name__,
    template_folder='../frontend/dist',
    static_folder='../frontend/dist',
    static_url_path=''
)

# CORS 설정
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

# 데이터베이스 설정
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# 요청 종료 시 세션 정리
@app.teardown_appcontext
def shutdown_session(exception=None):
    db.session.remove()

# SocketIO 인스턴스 생성
socketio = SocketIO(
    app,
    cors_allowed_origins=ALLOWED_ORIGINS
)

# 라우트 및 소켓 이벤트 등록
# init_routes에서 기존 HTTP API들을 등록합니다.
init_routes(app, socketio)

# 로봇 세션 ID 저장 변수
robot_session_id = None

@socketio.on('connect')
def handle_connect():
    """클라이언트(브라우저 또는 로봇)가 접속했을 때 호출됩니다."""
    print(f'[SocketIO] 클라이언트 연결됨: {request.sid}')

@socketio.on('disconnect')
def handle_disconnect():
    """클라이언트가 접속을 끊었을 때 호출됩니다."""
    global robot_session_id
    print(f'[SocketIO] 클라이언트 연결 해제: {request.sid}')
    if robot_session_id == request.sid:
        robot_session_id = None
        print('[SocketIO] 로봇 세션 초기화')

@socketio.on('robot_position_update')
def handle_robot_position(data):
    """
    로봇이 자신의 위치를 보낼 때, 그 클라이언트가 로봇임을 식별하고 ID를 저장합니다.
    """
    global robot_session_id
    if robot_session_id != request.sid:
        robot_session_id = request.sid
        print(f"[SocketIO] 로봇 세션 식별: {robot_session_id}")
    # 받은 위치 정보는 모든 브라우저 클라이언트에게 전달
    emit('new_robot_position', data, broadcast=True, include_self=False)

@socketio.on('goal_from_browser')
def handle_goal_from_browser(data):
    """
    [새로 추가된 핸들러]
    웹 브라우저로부터 'goal_from_browser' 이벤트를 받았을 때 호출됩니다.
    """
    print(f'[SocketIO] 브라우저로부터 목표 수신: {data}')
    # 로봇 클라이언트가 연결되어 있다면, 'execute_goal' 이벤트로 목표 지점 데이터를 전달합니다.
    if robot_session_id:
        emit('execute_goal', data, room=robot_session_id)
        print(f'[SocketIO] 로봇 세션으로 목표 전달: {robot_session_id}')
    else:
        print('[SocketIO] 목표 수신했으나 연결된 로봇이 없음')

# index.html 연결
@app.route('/')
def index():
    return render_template('index.html')

# 서버 실행
if __name__ == '__main__':
    print('[Flask] 서버 시작됨 http://localhost:8000')
    socketio.run(
        app,
        host='0.0.0.0',
        port=8000,
        debug=False,
        use_reloader=False,
    )

# # app.py
# from flask import Flask, render_template, request
# from flask_cors import CORS
# from flask_socketio import SocketIO, emit # emit을 추가로 import 합니다.
# from models import db
# from resources import init_routes

# # Flask 앱 생성
# app = Flask(__name__,
#             template_folder='../frontend/dist',
#             static_folder='../frontend/dist',
#             static_url_path='')
# CORS(app, resources={r"/parking/*": {"origins": "*"}})

# # 데이터베이스 설정
# app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db.init_app(app)

# # SocketIO 인스턴스 생성
# socketio = SocketIO(app, cors_allowed_origins="*")

# # 라우트 및 소켓 이벤트 등록
# # init_routes에서 기존 HTTP API들을 등록합니다.
# init_routes(app, socketio)

# @socketio.on('connect')
# def handle_connect():
#     """클라이언트(브라우저 또는 로봇)가 접속했을 때 호출됩니다."""
#     print('Client connected')

# @socketio.on('disconnect')
# def handle_disconnect():
#     """클라이언트가 접속을 끊었을 때 호출됩니다."""
#     print('Client disconnected')

 
# @socketio.on('robot_position_update')
# def handle_robot_position(data):
#     """
#     로봇이 자신의 위치를 보낼 때, 그 클라이언트가 로봇임을 식별하고 ID를 저장합니다.
#     """
#     global robot_session_id
#     if robot_session_id != request.sid:
#         robot_session_id = request.sid # 로봇의 고유 세션 ID 저장
#         print(f"Robot identified with sid: {robot_session_id}")

#     # 받은 위치 정보는 모든 브라우저 클라이언트에게 전달
#     emit('new_robot_position', data, broadcast=True, include_self=False)

# @socketio.on('goal_from_browser')
# def handle_goal_from_browser(data):
#     """
#     [새로 추가된 핸들러]
#     웹 브라우저로부터 'goal_from_browser' 이벤트를 받았을 때 호출됩니다.
#     """
#     print(f'Goal received from browser: {data}')
#     # 로봇 클라이언트가 연결되어 있다면, 'execute_goal' 이벤트로 목표 지점 데이터를 전달합니다.
#     if robot_session_id:
#         emit('execute_goal', data, room=robot_session_id)
#         print(f'Goal relayed to robot sid: {robot_session_id}')
#     else:
#         print('Goal received, but no robot is connected.')


# #index.html 연결

# @app.route('/')
# def index():
#       return render_template('index.html')

# # 서버 실행
# if __name__ == '__main__':
#     # 포트 번호를 8000으로 사용하고 계시네요. 잘하셨습니다.
#     print('[Flask] 서버 시작됨 http://localhost:8000')
#     socketio.run(app, host='0.0.0.0', port=8000, debug=True)
