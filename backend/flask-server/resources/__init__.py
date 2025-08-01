from .parking import parking_bp

def init_routes(app):
    app.register_blueprint(parking_bp)
