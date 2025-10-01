from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import db, Tarea, Usuario, Sala, UsuarioSala

from datetime import datetime, date

tarea_bp = Blueprint('tarea', __name__)

# Ruta para obtener las tareas filtradas
@tarea_bp.route('', methods=['GET'])
@jwt_required()
def get_tareas():
    try:
        id_usuario = get_jwt_identity()
        id_sala = request.args.get('id_sala')
        estado = request.args.get('estado')
        prioridad = request.args.get('prioridad')

        # Validación de parámetros
        if estado and estado not in ['Pendiente', 'EnProgreso', 'EnEspera', 'Completado']:
            return jsonify({'error': 'Estado inválido'}), 400
        if prioridad and prioridad not in ['baja', 'media', 'alta']:
            return jsonify({'error': 'Prioridad inválida'}), 400

        # Construir la consulta
        query = Tarea.query.filter_by(id_usuario=id_usuario)

        if id_sala:
            query = query.filter_by(id_sala=id_sala)
        if estado:
            query = query.filter_by(estado=estado)
        if prioridad:
            query = query.filter_by(prioridad=prioridad)

        tareas = query.order_by(Tarea.fecha_creacion.desc()).all()
        return jsonify([tarea.to_dict() for tarea in tareas]), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Ruta para obtener una tarea por ID
@tarea_bp.route('/<string:id_tarea>', methods=['GET'])
@jwt_required()
def get_tarea(id_tarea):
    try:
        id_usuario = get_jwt_identity()
        tarea = Tarea.query.filter_by(id_tarea=id_tarea, id_usuario=id_usuario).first()
        if not tarea:
            return jsonify({'error': 'Tarea no encontrada'}), 404
        return jsonify(tarea.to_dict()), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Ruta para crear una tarea
@tarea_bp.route('', methods=['POST'])
@jwt_required()
def create_tarea():
    try:
        id_usuario = get_jwt_identity()
        data = request.get_json() or {}

        # Validación de título obligatorio
        if not data.get('titulo'):
            return jsonify({'error': 'El título es requerido'}), 400

        # Validación de usuario
        usuario = Usuario.query.filter_by(id_usuario=id_usuario).first()
        if not usuario:
            return jsonify({'error': 'Usuario no encontrado'}), 404

        # Validación de sala (si se proporciona id_sala)
        id_sala = data.get('id_sala')
        if id_sala:
            usuario_sala = UsuarioSala.verificar_usuario_sala(id_usuario, id_sala)
            if not usuario_sala:
                return jsonify({'error': 'No perteneces a esta sala'}), 403

        # Validación de fecha de vencimiento
        fecha_vencimiento = None
        if data.get('fecha_vencimiento'):
            try:
                fecha_vencimiento = datetime.strptime(data['fecha_vencimiento'], '%Y-%m-%d').date()
            except ValueError:
                return jsonify({'error': 'Formato de fecha inválido (YYYY-MM-DD)'}), 400

        # Creación de la tarea
        nueva_tarea = Tarea(
            id_usuario=id_usuario,
            id_sala=id_sala,
            titulo=data['titulo'],
            descripcion=data.get('descripcion'),
            fecha_vencimiento=fecha_vencimiento,
            prioridad=data.get('prioridad', 'baja'),
            estado=data.get('estado', 'Pendiente'),
            comentario=data.get('comentario')
        )

        # Guardar en la base de datos
        db.session.add(nueva_tarea)
        db.session.commit()
        return jsonify(nueva_tarea.to_dict()), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Ruta para actualizar una tarea
@tarea_bp.route('/<string:id_tarea>', methods=['PUT'])
@jwt_required()
def update_tarea(id_tarea):
    try:
        id_usuario = get_jwt_identity()
        tarea = Tarea.query.filter_by(id_tarea=id_tarea, id_usuario=id_usuario).first()
        if not tarea:
            return jsonify({'error': 'Tarea no encontrada'}), 404

        data = request.get_json() or {}

        # Actualizar campos
        if 'titulo' in data:
            tarea.titulo = data['titulo']
        if 'descripcion' in data:
            tarea.descripcion = data['descripcion']
        if 'prioridad' in data and data['prioridad'] in ['baja', 'media', 'alta']:
            tarea.prioridad = data['prioridad']
        if 'estado' in data and data['estado'] in ['Pendiente', 'EnProgreso', 'EnEspera', 'Completado']:
            tarea.estado = data['estado']
        if 'comentario' in data:
            tarea.comentario = data['comentario']
        if 'fecha_vencimiento' in data:
            if data['fecha_vencimiento']:
                try:
                    tarea.fecha_vencimiento = datetime.strptime(data['fecha_vencimiento'], '%Y-%m-%d').date()
                except ValueError:
                    return jsonify({'error': 'Formato de fecha inválido (YYYY-MM-DD)'}), 400
            else:
                tarea.fecha_vencimiento = None

        # Validación de cambio de sala
        if 'id_sala' in data:
            nueva_id_sala = data['id_sala']
            if nueva_id_sala:
                usuario_sala = UsuarioSala.query.filter_by(id_usuario=id_usuario, id_sala=nueva_id_sala, activo=True).first()
                if not usuario_sala:
                    return jsonify({'error': 'No perteneces a esta sala'}), 403
            tarea.id_sala = nueva_id_sala

        # Commit a la base de datos
        db.session.commit()
        return jsonify(tarea.to_dict()), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Ruta para eliminar una tarea
@tarea_bp.route('/<string:id_tarea>', methods=['DELETE'])
@jwt_required()
def delete_tarea(id_tarea):
    try:
        id_usuario = get_jwt_identity()
        tarea = Tarea.query.filter_by(id_tarea=id_tarea, id_usuario=id_usuario).first()
        if not tarea:
            return jsonify({'error': 'Tarea no encontrada'}), 404
        db.session.delete(tarea)
        db.session.commit()
        return jsonify({'message': 'Tarea eliminada exitosamente'}), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Ruta para obtener estadísticas de las tareas
@tarea_bp.route('/estadisticas', methods=['GET'])
@jwt_required()
def get_estadisticas_tareas():
    try:
        id_usuario = get_jwt_identity()
        stats = {
            'total': Tarea.query.filter_by(id_usuario=id_usuario).count(),
            'pendientes': Tarea.query.filter_by(id_usuario=id_usuario, estado='Pendiente').count(),
            'en_progreso': Tarea.query.filter_by(id_usuario=id_usuario, estado='EnProgreso').count(),
            'en_espera': Tarea.query.filter_by(id_usuario=id_usuario, estado='EnEspera').count(),
            'completadas': Tarea.query.filter_by(id_usuario=id_usuario, estado='Completado').count()
        }
        stats['por_prioridad'] = {
            'alta': Tarea.query.filter_by(id_usuario=id_usuario, prioridad='alta').count(),
            'media': Tarea.query.filter_by(id_usuario=id_usuario, prioridad='media').count(),
            'baja': Tarea.query.filter_by(id_usuario=id_usuario, prioridad='baja').count()
        }
        hoy = date.today()
        stats['vencidas'] = Tarea.query.filter(Tarea.id_usuario == id_usuario, Tarea.estado != 'Completado', Tarea.fecha_vencimiento < hoy).count()
        stats['hoy'] = Tarea.query.filter(Tarea.id_usuario == id_usuario, Tarea.fecha_vencimiento == hoy).count()
        return jsonify(stats), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# Ruta para obtener tareas por sala
@tarea_bp.route('/sala/<string:id_sala>', methods=['GET'])
@jwt_required()
def get_tareas_sala(id_sala):
    try:
        id_usuario = get_jwt_identity()

        # Verificar si el usuario pertenece a la sala
        usuario_sala = UsuarioSala.query.filter_by(id_usuario=id_usuario, id_sala=id_sala, activo=True).first()
        if not usuario_sala:
            return jsonify({'error': 'No tienes acceso a esta sala'}), 403
        
        # Obtener tareas con JOIN para evitar múltiples consultas
        tareas = db.session.query(Tarea, Usuario).join(Usuario, Usuario.id_usuario == Tarea.id_usuario).filter_by(id_sala=id_sala).order_by(Tarea.fecha_creacion.desc()).all()
        
        tareas_con_usuario = []
        for tarea, usuario in tareas:
            tarea_dict = tarea.to_dict()
            tarea_dict['usuario'] = {
                'id_usuario': usuario.id_usuario,
                'Username': usuario.Username,
                'correo': usuario.correo
            } if usuario else None
            tareas_con_usuario.append(tarea_dict)

        return jsonify(tareas_con_usuario), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500
