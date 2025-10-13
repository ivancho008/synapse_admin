#apy.py
from flask import Flask, jsonify, request, session
from flask_cors import CORS

# Support running this file both as a package (python -m backend.app)
# and directly as a script (python app.py). Try relative imports first,
# and fall back to local imports when executed as a script.
try:
    from .extensions import db, migrate, jwt, login_manager
    from .config import Config
except Exception:
    # running as script: import modules from current directory
    from extensions import db, migrate, jwt, login_manager
    from config import Config
import os
import logging
from logging.handlers import RotatingFileHandler


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    # Session cookie settings to reduce OAuth state CSRF issues in development
    # Use Lax so top-level GET redirects (OAuth callbacks) include the session cookie.
    app.config.setdefault('SESSION_COOKIE_SAMESITE', 'Lax')
    # In development over HTTP, ensure cookie secure flag is False
    app.config.setdefault('SESSION_COOKIE_SECURE', False)
    # Allow Authorization header for JWT in CORS and enable credentials
    # Configure CORS so that Authorization header is allowed in preflight and exposed to the client
    app.config.setdefault('CORS_HEADERS', 'Content-Type,Authorization')
    CORS(app, resources={r"/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000"], "allow_headers": ["Content-Type", "Authorization"], "expose_headers": ["Authorization"]}}, supports_credentials=True)
    app.config.setdefault('CORS_HEADERS', 'Content-Type,Authorization')    
    CORS(app, resources={r"/*": {"origins": ["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3001", "http://127.0.0.1:3001"], "allow_headers": ["Content-Type", "Authorization"], "expose_headers": ["Authorization"]}}, supports_credentials=True)
    db.init_app(app)
    migrate.init_app(app, db, render_as_batch=False)
    jwt.init_app(app)
    # initialize Flask-Login
    try:
        login_manager.init_app(app)
        login_manager.login_view = 'auth.login'
    except Exception:
        app.logger.info('Flask-Login not initialized (maybe not installed)')
    # register user loader
    try:
        from .models.usuario import Usuario

        @login_manager.user_loader
        def load_user(user_id):
            return Usuario.get_usuario_by_id(user_id)
    except Exception:
        app.logger.info('User loader for Flask-Login not registered')

    # Registrar blueprints
    try:
        from .routes.admin import admin_bp
        app.register_blueprint(admin_bp, url_prefix='/admin')
        app.logger.info('Admin blueprint registered successfully')
    except Exception as e:
        app.logger.error(f'Error registering admin blueprint: {e}')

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
    try:
        from .models import usuario, sala, tarea, usuario_sala
        # register blueprints
        from .routes import auth, tarea as tarea_bp, sala as sala_bp
    except Exception:
        # fallback when running as script
        import models as usuario_module  # noqa: F401
        from routes import auth, tarea as tarea_bp, sala as sala_bp
    # register auth blueprint first (it may register OAuth blueprints internally)
    app.register_blueprint(auth.auth_bp, url_prefix="/auth")
    # try to register Google OAuth blueprint if available and configured
    try:
        # If the app config requests insecure transport for OAuth, set the env var
        try:
            if app.config.get('OAUTHLIB_INSECURE_TRANSPORT') in ('1', 'true', True):
                os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
        except Exception:
            pass
        auth.register_google_oauth(app)
    except Exception:
        app.logger.info('Google OAuth blueprint not registered')
    app.register_blueprint(tarea_bp.tarea_bp, url_prefix="/tarea")
    app.register_blueprint(sala_bp.sala_bp, url_prefix="/sala")
    
    # Registrar el nuevo blueprint de "concentration"
    try:
        from .routes.concentration import concentration_bp
        app.register_blueprint(concentration_bp, url_prefix='/api')
        app.logger.info('Concentration blueprint registered successfully under /api')
    except Exception as e:
        app.logger.error(f'Error registering concentration blueprint: {e}')

    # --- Logging to file (rotating) ---
    try:
        logs_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
        logs_dir = os.path.abspath(logs_dir)
        os.makedirs(logs_dir, exist_ok=True)
        log_file = os.path.join(logs_dir, 'backend.log')
        handler = RotatingFileHandler(log_file, maxBytes=10 * 1024 * 1024, backupCount=5)
        handler.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s %(levelname)s [%(name)s] %(message)s')
        handler.setFormatter(formatter)
        app.logger.addHandler(handler)
        # also set root logger
        logging.getLogger().addHandler(handler)
    except Exception:
        app.logger.exception('Could not set up file logging')

    # Ensure logger level and log app start
    try:
        app.logger.setLevel(logging.INFO)
        app.logger.info('Synapse backend app started')
    except Exception:
        # If logger fails, at least don't crash app startup
        try:
            app.logger.exception('Failed to write startup log')
        except Exception:
            pass

    # --- Ensure CORS credentials header is present ---
    @app.after_request
    def add_cors_credentials_header(response):
        try:
            response.headers['Access-Control-Allow-Credentials'] = 'true'
        except Exception:
            app.logger.exception('Failed to set Access-Control-Allow-Credentials header')
        return response

    # Debug helper: log presence of Authorization header for each request
    # Controlled by env var DEBUG_REQUESTS (default 1 enables logging)
    if os.getenv('DEBUG_REQUESTS', '1') == '1':
        @app.before_request
        def log_auth_header():
            auth = request.headers.get('Authorization')
            if auth:
                # don't print full token; print length only to avoid leaking
                app.logger.info("%s %s - Authorization header present (len=%d) endpoint=%s", request.method, request.path, len(auth), request.endpoint)
            else:
                app.logger.info("%s %s - NO Authorization header present endpoint=%s", request.method, request.path, request.endpoint)

    # Debugging: log OAuth state stored in session vs received in request when Google redirects
    @app.before_request
    def log_oauth_state():
        try:
            # default Flask-Dance google authorized redirect path
            callback_path = '/login/google/authorized'
            if request.path == callback_path:
                # Flask-Dance stores state in session under keys like 'google_oauth_state' or in generic places
                state_keys = ['google_oauth_state', 'oauth_state', 'google_oauth_state']
                state_in_session = None
                for k in state_keys:
                    if k in session:
                        state_in_session = session.get(k)
                        break
                state_in_request = request.args.get('state')
                app.logger.info('OAuth callback: path=%s, state_in_request=%s, state_in_session=%s, cookies=%s', request.path, state_in_request, state_in_session, dict(request.cookies))
        except Exception:
            app.logger.exception('Error while logging oauth state')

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
