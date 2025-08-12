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
        "allow_headers": ["Content-Type"],
    }},
)

# 데이터베이스 설정
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:1234@localhost/smart_parking'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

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

@app.teardown_appcontext
def shutdown_session(exception=None):
    db.session.remove()

# 서버 실행
if __name__ == '__main__':
    print('[Flask] 서버 시작됨 http://localhost:8000')
    socketio.run(app, host='0.0.0.0', port=8000, debug=True)
