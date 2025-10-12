
from flask import Blueprint, request, jsonify, current_app, redirect, url_for
from ..extensions import db, login_manager
from flask import session
from datetime import datetime
import os
from ..models.usuario import Usuario
from flask_jwt_extended import create_access_token, jwt_required
from datetime import timedelta
import re

auth_bp = Blueprint('auth', __name__)

# Try to import Flask-Dance Google blueprint; do this lazily to avoid hard dependency errors
try:
    from flask_dance.contrib.google import make_google_blueprint, google
    flask_dance_available = True
except Exception:
    flask_dance_available = False

from flask_login import login_user, logout_user, login_required, current_user


# If Flask-Dance is available and config provides credentials, register a google blueprint
def register_google_oauth(app):
    if not flask_dance_available:
        return None
    # read credentials from config (expected keys set in Config or env)
    client_id = app.config.get('GOOGLE_OAUTH_CLIENT_ID')
    client_secret = app.config.get('GOOGLE_OAUTH_CLIENT_SECRET')
    if not client_id or not client_secret:
        app.logger.info('Google OAuth credentials not configured; skipping Google OAuth registration')
        return None
    try:
        google_bp = make_google_blueprint(client_id=client_id, client_secret=client_secret, scope=["profile", "email"], redirect_to='auth.google_login')
        app.register_blueprint(google_bp, url_prefix="/login")
        app.logger.info('Google OAuth blueprint registered')
        return google_bp
    except Exception as e:
        app.logger.exception('Failed to register Google OAuth blueprint: %s', e)
        return None

@auth_bp.route('/register', methods=['POST'])
def register():
    try:
        data = request.get_json() or {}
        name = data.get('name') or data.get('username') or data.get('Username')
        email = data.get('email') or data.get('correo')
        password = data.get('password')

        # Basic validation
        if not name or not email or not password:
            return jsonify({'error': 'invalid_input', 'message': 'name, email and password required'}), 400
        # simple email regex
        if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
            return jsonify({'error': 'invalid_input', 'message': 'email is not valid'}), 400
        if len(password) < 6:
            return jsonify({'error': 'invalid_input', 'message': 'password must be at least 6 characters'}), 400

        if Usuario.query.filter_by(correo=email).first():
            return jsonify({'error': 'conflict', 'message': 'user exists'}), 409

        u = Usuario(Username=name, correo=email)
        u.set_password(password)
        db.session.add(u)
        db.session.commit()

        current_app.logger.info('User registered: %s', email)
        return jsonify({'message': 'usuario creado'}), 201
    except Exception:
        current_app.logger.exception('Error in register endpoint')
        return jsonify({'error': 'internal_server_error', 'message': 'An internal error occurred'}), 500

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # If accessed via GET, provide instructions or a redirect so Flask-Login's
    # default redirect to this endpoint doesn't produce a 404/405.
    if request.method == 'GET':
        # Prefer redirecting to a frontend login page if available; otherwise return JSON help
        frontend_login = current_app.config.get('FRONTEND_LOGIN_URL')
        if frontend_login:
            return redirect(frontend_login)
        return jsonify({'message': 'POST your credentials (email, password) to this endpoint to obtain an access token, or use /auth/google for OAuth login.'}), 200
    try:
        data = request.get_json() or {}
        email = data.get('email') or data.get('correo')
        password = data.get('password')

        if not email or not password:
            return jsonify({'error': 'invalid_input', 'message': 'email and password are required'}), 400

        u = Usuario.query.filter_by(correo=email).first()
        if not u or not u.check_password(password):
            return jsonify({'error': 'unauthorized', 'message': 'invalid credentials'}), 401

        # token expiry from config if available
        expires = None
        try:
            expires = current_app.config.get('JWT_ACCESS_TOKEN_EXPIRES')
        except Exception:
            expires = None
        access = create_access_token(identity=u.id_usuario, expires_delta=expires)
        # Also set Flask-Login session so endpoints protected by login_required work
        try:
            login_user(u)
        except Exception:
            current_app.logger.info('Could not create Flask-Login session for user %s', email)
        # protect against to_dict() failing if some fields are None
        usuario_data = {}
        try:
            usuario_data = u.to_dict() if u else {}
        except Exception:
            current_app.logger.exception('Error serializing user for login response')
            usuario_data = {'id_usuario': u.id_usuario if u else None, 'correo': u.correo if u else None}

        current_app.logger.info('User logged in: %s', email)
        return jsonify({'access_token': access, 'usuario': usuario_data}), 200
    except Exception:
        current_app.logger.exception('Error in login endpoint')
        return jsonify({'error': 'internal_server_error', 'message': 'An internal error occurred'}), 500


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    try:
        from flask_jwt_extended import get_jwt_identity
        id_usuario = get_jwt_identity()
        u = Usuario.get_usuario_by_id(id_usuario)
        if not u:
            return jsonify({'error': 'not_found', 'message': 'Usuario no encontrado'}), 404
        return jsonify(u.to_dict()), 200
    except Exception:
        current_app.logger.exception('Error in /me endpoint')
        return jsonify({'error': 'internal_server_error', 'message': 'An internal error occurred'}), 500


@auth_bp.route('/me', methods=['PUT', 'PATCH'])
@jwt_required()
def update_me():
    try:
        from flask_jwt_extended import get_jwt_identity
        id_usuario = get_jwt_identity()
        u = Usuario.get_usuario_by_id(id_usuario)
        if not u:
            return jsonify({'error': 'not_found', 'message': 'Usuario no encontrado'}), 404

        # Accept multipart/form-data for avatar uploads and form fields
        username = request.form.get('Username') or request.form.get('username')
        nombre_completo = request.form.get('nombre_completo') or request.form.get('name')
        correo = request.form.get('correo') or request.form.get('email')
        telefono = request.form.get('telefono')
        ubicacion = request.form.get('ubicacion')
        fecha_nacimiento = request.form.get('fecha_nacimiento')
        descripcion = request.form.get('descripcion')

        if username:
            u.Username = username
        if nombre_completo is not None:
            u.nombre_completo = nombre_completo
        if telefono is not None:
            u.telefono = telefono
        if ubicacion is not None:
            u.ubicacion = ubicacion
        if fecha_nacimiento is not None:
            try:
                from datetime import date
                # expect ISO format yyyy-mm-dd
                parts = fecha_nacimiento.split('-')
                if len(parts) == 3:
                    u.fecha_nacimiento = date(int(parts[0]), int(parts[1]), int(parts[2]))
            except Exception:
                current_app.logger.info('Invalid fecha_nacimiento format provided for user %s', u.id_usuario)
        if descripcion is not None:
            u.descripcion = descripcion
        if correo:
            # ensure email uniqueness across users
            other = Usuario.query.filter(Usuario.correo == correo, Usuario.id_usuario != u.id_usuario).first()
            if other:
                return jsonify({'error': 'conflict', 'message': 'email already in use'}), 409
            u.correo = correo

        # Prepare avatars directory path
        avatars_dir = os.path.join(os.path.dirname(__file__), '..', 'static', 'avatars')
        avatars_dir = os.path.abspath(avatars_dir)

        # Handle avatar upload
        avatar_file = None
        if 'avatar' in request.files:
            avatar_file = request.files.get('avatar')
        elif request.files:
            # fallback to first file
            avatar_file = next(iter(request.files.values()))

        if avatar_file and avatar_file.filename:
            # create avatars folder under backend/static/avatars
            os.makedirs(avatars_dir, exist_ok=True)
            # sanitize filename a bit
            filename = f"{u.id_usuario}_{int(datetime.utcnow().timestamp())}_{os.path.basename(avatar_file.filename)}"
            dest = os.path.join(avatars_dir, filename)
            avatar_file.save(dest)
            # store filename in DB
            u.avatar = filename

        # Handle explicit removal of avatar from frontend
        remove_avatar = request.form.get('remove_avatar') or request.form.get('removeAvatar')
        if remove_avatar and str(remove_avatar).lower() in ('1', 'true', 'yes', 'on'):
            try:
                if u.avatar:
                    existing = os.path.join(avatars_dir, u.avatar)
                    if os.path.exists(existing):
                        os.remove(existing)
                u.avatar = None
            except Exception:
                current_app.logger.exception('Failed to remove avatar file for user %s', u.id_usuario)

        db.session.add(u)
        db.session.commit()

        return jsonify(u.to_dict()), 200
    except Exception:
        current_app.logger.exception('Error in update /me endpoint')
        return jsonify({'error': 'internal_server_error', 'message': 'An internal error occurred'}), 500


@auth_bp.route('/google')
def google_login():
    # If Flask-Dance isn't installed or configured, redirect to normal login
    if not flask_dance_available:
        current_app.logger.info('Flask-Dance not available')
        return jsonify({'error':'flask_dance_unavailable', 'message':'Flask-Dance is not installed on the server'}), 501

    # Log cookie/session info to help debug state mismatch
    try:
        sid = None
        if 'session' in dir(current_app):
            sid = current_app.session_interface.open_session(current_app, request).get('_id') if hasattr(current_app.session_interface, 'open_session') else None
        current_app.logger.info('Starting google_login: cookie_session_id=%s, request_cookies=%s', sid, dict(request.cookies))
    except Exception:
        current_app.logger.exception('Error logging session info')

    # If not authorized, Flask-Dance will redirect to Google auth
    if not google.authorized:
        return redirect(url_for('google.login'))

    # Fetch user info from Google
    resp = google.get('/oauth2/v2/userinfo')
    if not resp.ok:
        current_app.logger.error('Failed to fetch user info from Google: %s', resp.text)
        return jsonify({'error':'oauth_failed'}), 400

    info = resp.json()
    email = info.get('email')
    name = info.get('name') or info.get('given_name') or email

    if not email:
        return jsonify({'error':'email_required'}), 400

    # Check if user exists, create if not
    user = Usuario.query.filter_by(correo=email).first()
    if not user:
        user = Usuario(Username=name, correo=email)
        # set a random password hash or leave password_hash empty if not used
        user.set_password(email + str(datetime.utcnow()))
        db.session.add(user)
        db.session.commit()

    # Log the user in using Flask-Login
    try:
        login_user(user)
    except Exception:
        current_app.logger.exception('login_user failed')

    # Redirect to dashboard (blueprint route)
    return redirect(url_for('auth.dashboard'))


@auth_bp.route('/logout')
def logout():
    """Logout endpoint that handles both Flask-Login sessions and JWT-based clients.
    For JWT clients there is no server-side token invalidation here; the client should discard the token.
    """
    try:
        # If a Flask-Login session exists, log it out
        try:
            if current_user and getattr(current_user, 'is_authenticated', False):
                logout_user()
                return jsonify({'message': 'logged out'}), 200
        except Exception:
            current_app.logger.info('No active Flask-Login session to logout')

        # For JWT clients, simply return success (stateless tokens)
        return jsonify({'message': 'logged out (stateless)'}), 200
    except Exception:
        current_app.logger.exception('Error during logout')
        return jsonify({'error': 'internal_server_error', 'message': 'An internal error occurred'}), 500


@auth_bp.route('/dashboard')
def dashboard():
    """Protected dashboard endpoint accepting either JWT or Flask-Login session.
    Priority: JWT (Authorization header) -> Flask-Login session fallback.
    """
    try:
        # Try JWT first
        from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
        try:
            verify_jwt_in_request(optional=True)
            id_usuario = get_jwt_identity()
        except Exception:
            id_usuario = None

        if id_usuario:
            u = Usuario.get_usuario_by_id(id_usuario)
            if not u:
                return jsonify({'error': 'not_found', 'message': 'Usuario no encontrado'}), 404
            return jsonify({'message': 'welcome', 'user': u.to_dict()}), 200

        # Fallback to Flask-Login session
        if current_user and getattr(current_user, 'is_authenticated', False):
            return jsonify({'message': 'welcome', 'user': current_user.to_dict()}), 200

        return jsonify({'error': 'unauthorized', 'message': 'Authentication required'}), 401
    except Exception:
        current_app.logger.exception('Error in dashboard endpoint')
        return jsonify({'error': 'internal_server_error', 'message': 'An internal error occurred'}), 500


@auth_bp.route('/oauth_status')
def oauth_status():
    """Diagnostic endpoint: returns whether Flask-Dance is available and whether credentials are configured."""
    try:
        available = flask_dance_available
        creds = None
        if flask_dance_available:
            # Try to read credentials from current_app config
            try:
                creds = {
                    'client_id': current_app.config.get('GOOGLE_OAUTH_CLIENT_ID') is not None,
                    'client_secret': current_app.config.get('GOOGLE_OAUTH_CLIENT_SECRET') is not None
                }
            except Exception:
                creds = {'client_id': False, 'client_secret': False}
        return jsonify({'flask_dance_available': available, 'credentials_present': creds}), 200
    except Exception:
        current_app.logger.exception('Error in oauth_status')
        return jsonify({'error':'internal_server_error', 'message':'An internal error occurred'}), 500


@auth_bp.route('/session_debug')
def session_debug():
    """Dev endpoint: show session keys and a small sample of OAuth state if present.
    Safe: only returns first 8 chars of state to avoid exposing full tokens in logs/public."""
    try:
        keys = list(session.keys())
        state = None
        for k in ['google_oauth_state', 'oauth_state', 'oauth_state_google', 'state']:
            if k in session:
                state = session.get(k)
                break
        state_sample = None
        if state:
            try:
                state_sample = str(state)[:8]
            except Exception:
                state_sample = '<unrepresentable>'
        return jsonify({'session_keys': keys, 'has_state': state is not None, 'state_sample': state_sample}), 200
    except Exception:
        current_app.logger.exception('Error in session_debug')
        return jsonify({'error':'internal_server_error', 'message':'An internal error occurred'}), 500
