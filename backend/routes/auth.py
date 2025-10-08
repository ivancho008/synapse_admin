from flask import Blueprint, request, jsonify
from ..extensions import db
from ..models.usuario import Usuario
from flask_jwt_extended import create_access_token
from datetime import timedelta

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    name = data.get('name') or data.get('username') or data.get('Username')
    email = data.get('email') or data.get('correo')
    password = data.get('password')

    if not name or not email or not password:
        return jsonify({'error':'name, email and password required'}), 400

    if Usuario.query.filter_by(correo=email).first():
        return jsonify({'error':'user exists'}), 400

    u = Usuario(Username=name, correo=email)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()

    return jsonify({'message':'usuario creado'}), 201

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    email = data.get('email') or data.get('correo')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error':'Correo y contraseña son requeridos'}), 400

    u = Usuario.query.filter_by(correo=email).first()
    if not u or not u.check_password(password):
        return jsonify({'error':'crendenciales invalidas'}), 401

    access = create_access_token(identity=u.id_usuario, expires_delta=timedelta(days=7))
    return jsonify({'access_token': access, 'usuario': u.to_dict()}), 200
