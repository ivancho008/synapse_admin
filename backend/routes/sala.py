from flask import Blueprint, request, jsonify
from ..models import Sala
from ..extensions import db
from flask_jwt_extended import jwt_required, get_jwt_identity

sala_bp = Blueprint('sala', __name__)

@sala_bp.route('', methods=['GET'])
@jwt_required()
def list_salas():
    salas = Sala.query.all()
    return jsonify([s.to_dict() for s in salas]), 200

@sala_bp.route('', methods=['POST'])
@jwt_required()
def create_sala():
    data = request.get_json() or {}
    nombre = data.get('nombre')
    descripcion = data.get('descripcion')
    if not nombre:
        return jsonify({'error':'Nombre requerido'}), 400
    s = Sala(nombre=nombre, descripcion=descripcion)
    db.session.add(s)
    db.session.commit()
    return jsonify(s.to_dict()), 201
