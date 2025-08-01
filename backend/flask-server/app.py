from flask import Flask
from flask_cors import CORS
from resources import init_routes

def create_app():
    app = Flask(__name__)
    CORS(app)  # 모든 프론트 요청 허용 (또는 origin 제한 가능)
    init_routes(app)
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(host='0.0.0.0', port=8000, debug=True)
