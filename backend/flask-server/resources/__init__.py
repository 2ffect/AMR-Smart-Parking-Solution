# resources/__init__.py
from .parking import parking_bp, register_socket_handlers

def init_routes(app, socketio):
    app.register_blueprint(parking_bp)
    register_socket_handlers(socketio)
