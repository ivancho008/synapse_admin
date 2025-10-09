from flask import Flask, jsonify, request
from .extensions import db, migrate, jwt
from flask_cors import CORS
from .config import Config


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    # Allow Authorization header for JWT in CORS and enable credentials
    # Configure CORS so that Authorization header is allowed in preflight and exposed to the client
    app.config.setdefault('CORS_HEADERS', 'Content-Type,Authorization')
    CORS(app, resources={r"/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000"], "allow_headers": ["Content-Type", "Authorization"], "expose_headers": ["Authorization"]}}, supports_credentials=True)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # JWT error handlers — return JSON with helpful messages
    @jwt.unauthorized_loader
    def custom_unauthorized_callback(reason):
        # Called when no JWT is present in a protected endpoint
        return jsonify({"error": "authorization_required", "message": reason}), 401

    @jwt.invalid_token_loader
    def custom_invalid_token_callback(reason):
        # Called when a token is provided but is invalid
        return jsonify({"error": "invalid_token", "message": reason}), 401

    @jwt.expired_token_loader
    def custom_expired_token_callback(jwt_header, jwt_payload):
        # Called when a token has expired
        return jsonify({"error": "token_expired", "message": "The token has expired"}), 401

    # import models to register with SQLAlchemy
    from .models import usuario, sala, tarea, usuario_sala

    # register blueprints
    from .routes import auth, tarea as tarea_bp, sala as sala_bp
    app.register_blueprint(auth.auth_bp, url_prefix="/auth")
    app.register_blueprint(tarea_bp.tarea_bp, url_prefix="/tarea")
    app.register_blueprint(sala_bp.sala_bp, url_prefix="/sala")

    # Debug helper: log presence of Authorization header for each request
    # Controlled by env var DEBUG_REQUESTS (default 1 enables logging)
    import os
    if os.getenv('DEBUG_REQUESTS', '1') == '1':
        @app.before_request
        def log_auth_header():
            auth = request.headers.get('Authorization')
            if auth:
                # don't print full token; print length only to avoid leaking
                app.logger.info("%s %s - Authorization header present (len=%d) endpoint=%s", request.method, request.path, len(auth), request.endpoint)
            else:
                app.logger.info("%s %s - NO Authorization header present endpoint=%s", request.method, request.path, request.endpoint)

    # Global error handler to ensure JSON responses for server errors
    @app.errorhandler(Exception)
    def handle_uncaught_exception(error):
        # Log full traceback on the server
        app.logger.exception('Unhandled exception: %s', error)
        # Return JSON instead of HTML to the client
        response = jsonify({
            'error': 'internal_server_error',
            'message': str(error)
        })
        response.status_code = 500
        return response

    @app.route("/")
    def index():
        return {"message":"Synapse backend running"}

    @app.route("/home")
    def home():
        # Endpoint público que el frontend usa para chequear disponibilidad del backend
        return {"message": "Synapse backend running"}

    return app

app = create_app()

if __name__ == '__main__':
    app.run(port=5000, debug=True)
