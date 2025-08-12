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
CORS(
    app,
    resources={r"/*": {
        "origins": [
            "http://localhost:5173",
            "http://i13a207.p.ssafy.io",
            "http://i13a207.p.ssafy.io:5173",
        ],
        "methods": ["GET", "POST", "OPTIONS"],
        "allow_headers": ["Content-Type", "X-Requested-With", "X-CSRFToken", "X-XSRF-TOKEN", "Authorization"],
        "expose_headers": ["Content-Type"],
        "supports_credentials": True,
    }},
)

# 데이터베이스 설정
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

# SocketIO 인스턴스 생성
socketio = SocketIO(
    app,
    cors_allowed_origins=[
        "http://localhost:5173",
        "http://i13a207.p.ssafy.io",
        "http://i13a207.p.ssafy.io:5173",
    ]
)

# 라우트 및 소켓 이벤트 등록
init_routes(app, socketio)

@app.route('/')
def index():
     return render_template('index.html')

@app.teardown_appcontext
def shutdown_session(exception=None):
    db.session.remove()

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
# from flask import Flask, render_template
# from flask_cors import CORS
# from flask_socketio import SocketIO
# from models import db
# from resources import init_routes
# from resources.parking import register_socket_handlers

# # Flask 앱 생성
# app = Flask(
#     __name__,
#     template_folder='../frontend/dist',
#     static_folder='../frontend/dist'
# )

# CORS(
#     app,
#     resources={
#         r"/*": {
#             "origins": [
#                 "http://localhost:5173",
#                 "http://i13a207.p.ssafy.io",
#                 "http://i13a207.p.ssafy.io:5173",
#             ],
#             "methods": ["GET", "POST", "OPTIONS"],
#             "allow_headers": [
#                 "Content-Type", "X-Requested-With", "X-CSRFToken", "X-XSRF-TOKEN", "Authorization"
#             ],
#             "expose_headers": ["Content-Type"],
#             "supports_credentials": True,
#         }
#     },
# )

# # DB 설정
# app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
# app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
# db.init_app(app)

# # Socket.IO 서버 생성 
# # eventlet 기반으로 /socket.io 엔드포인트 활성화
# socketio = SocketIO(
#     app,
#     cors_allowed_origins=[
#         "http://localhost:5173",
#         "http://i13a207.p.ssafy.io",
#         "http://i13a207.p.ssafy.io:5173",
#     ],
#     async_mode="eventlet"
# )

# # 라우트/소켓 등록
# init_routes(app, socketio)
# register_socket_handlers(socketio) 

# # 라우트
# @app.route('/')
# def index():
#     return render_template('index.html')

# @app.teardown_appcontext
# def shutdown_session(exception=None):
#     db.session.remove()

# # 서버 실행
# if __name__ == '__main__':
#     print('[Flask] 서버 시작됨 http://localhost:8000 (Socket.IO 활성)')
#     socketio.run(app, host='0.0.0.0', port=8000, debug=True, use_reloader=False)
