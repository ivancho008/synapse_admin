from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models.user_activity import UserActivity
from ..models.usuario import Usuario
from ..extensions import db

admin_bp = Blueprint('admin', __name__)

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