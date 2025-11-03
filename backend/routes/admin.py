# ...existing code...

@admin_bp.route('/usuarios/<user_id>', methods=['PUT'])
@jwt_required()
def editar_usuario(user_id):
    """Editar datos de usuario (solo admin)"""
    admin = check_admin()
    user = Usuario.query.get(user_id)
    if not user:
        raise NotFound('Usuario no encontrado')
    data = request.json
    # Solo campos permitidos
    campos_editables = ['Username', 'nombre_completo', 'correo', 'telefono', 'ubicacion', 'fecha_nacimiento', 'descripcion', 'rol_id', 'activo']
    for campo in campos_editables:
        if campo in data:
            setattr(user, campo, data[campo])
    db.session.commit()
    return jsonify({'message': 'Usuario actualizado', 'usuario': user.to_dict()})

# ...existing code...

@admin_bp.route('/usuarios/<user_id>', methods=['PUT'])
@jwt_required()
def editar_usuario(user_id):
    """Editar datos de usuario (solo admin)"""
    admin = check_admin()
    user = Usuario.query.get(user_id)
    if not user:
        raise NotFound('Usuario no encontrado')
    data = request.json
    # Solo campos permitidos
    campos_editables = ['Username', 'nombre_completo', 'correo', 'telefono', 'ubicacion', 'fecha_nacimiento', 'descripcion', 'rol_id', 'activo']
    for campo in campos_editables:
        if campo in data:
            setattr(user, campo, data[campo])
    db.session.commit()
    return jsonify({'message': 'Usuario actualizado', 'usuario': user.to_dict()})
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models.user_activity import UserActivity
from ..models.usuario import Usuario, ROL_ADMIN
from ..models.tarea import Tarea
from ..extensions import db
from werkzeug.exceptions import Forbidden, NotFound

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/tareas', methods=['GET'])
@jwt_required()
def listar_todas_tareas():
    """Lista todas las tareas de todos los usuarios (solo admin)"""
    check_admin()
    tareas = Tarea.query.all()
    return jsonify([{
        **tarea.to_dict(),
        'usuario': Usuario.query.get(tarea.id_usuario).to_dict()
    } for tarea in tareas])

def check_admin():
    """Helper para verificar si el usuario actual es admin"""
    current_user_id = get_jwt_identity()
    user = Usuario.query.get(current_user_id)
    if not user or user.rol_id != ROL_ADMIN:
        raise Forbidden('Se requieren permisos de administrador')
    return user

@admin_bp.route('/usuarios', methods=['GET'])
@jwt_required()
def list_users():
    """Lista todos los usuarios (solo admin)"""
    check_admin()
    users = Usuario.query.all()
    return jsonify([u.to_dict() for u in users])

@admin_bp.route('/usuarios/<user_id>/desactivar', methods=['POST'])
@jwt_required()
def desactivar_usuario(user_id):
    """Desactiva un usuario (solo admin)"""
    admin = check_admin()
    if user_id == admin.id_usuario:
        raise Forbidden('No puedes desactivar tu propia cuenta de administrador')
    user = Usuario.query.get(user_id)
    if not user:
        raise NotFound('Usuario no encontrado')
    user.activo = False
    db.session.commit()
    return jsonify({'message': 'Usuario desactivado'})

@admin_bp.route('/usuarios/<user_id>/activar', methods=['POST'])
@jwt_required()
def activar_usuario(user_id):
    """Activa un usuario (solo admin)"""
    admin = check_admin()
    user = Usuario.query.get(user_id)
    if not user:
        raise NotFound('Usuario no encontrado')
    user.activo = True
    db.session.commit()
    return jsonify({'message': 'Usuario activado'})

@admin_bp.route('/user-activities', methods=['GET'])
@jwt_required
def get_user_activities():
    # Verificar si el usuario es administrador
    current_user_id = get_jwt_identity()
    user = Usuario.query.get(current_user_id)
    if not user or user.rol_id != 1:  # Asumiendo que rol_id 1 es para administradores
        return jsonify({'error': 'No autorizado'}), 403

    # Parámetros de paginación y filtrado
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 50, type=int)
    action_type = request.args.get('action_type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    user_id = request.args.get('user_id')

    query = UserActivity.query.join(Usuario)

    # Aplicar filtros
    if action_type:
        query = query.filter(UserActivity.action_type == action_type)
    if start_date:
        query = query.filter(UserActivity.timestamp >= start_date)
    if end_date:
        query = query.filter(UserActivity.timestamp <= end_date)
    if user_id:
        query = query.filter(UserActivity.user_id == user_id)

    # Ordenar por timestamp descendente
    query = query.order_by(UserActivity.timestamp.desc())

    # Paginar resultados
    pagination = query.paginate(page=page, per_page=per_page)
    
    activities = []
    for activity in pagination.items:
        user = Usuario.query.get(activity.user_id)
        activity_data = activity.to_dict()
        activity_data['user'] = {
            'username': user.Username,
            'email': user.correo
        }
        activities.append(activity_data)

    return jsonify({
        'activities': activities,
        'total': pagination.total,
        'pages': pagination.pages,
        'current_page': page
    })