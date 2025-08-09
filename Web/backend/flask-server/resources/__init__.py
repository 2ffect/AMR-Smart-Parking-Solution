# resources/__init__.py
from .parking import parking_bp, robot_bp, register_socket_handlers

def init_routes(app, socketio):
    app.register_blueprint(parking_bp)
    app.register_blueprint(robot_bp) 
    register_socket_handlers(socketio)
