# resources/__init__.py
from .parking import parking_bp, robot_bp, register_socket_handlers
from resources.ros_plan_publisher import init_ros_plan
from .simulation import simulation_bp

def init_routes(app, socketio):
    app.register_blueprint(parking_bp)
    app.register_blueprint(robot_bp) 
    app.register_blueprint(simulation_bp)
    init_ros_plan(socketio)
    register_socket_handlers(socketio)
