from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from ..models import db, Tarea, Usuario, UsuarioSala

from datetime import datetime, date, timedelta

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
        prioridad = (data.get('prioridad') or 'baja').lower()
        if prioridad not in ['baja', 'media', 'alta']:
            return jsonify({'error': 'Prioridad inválida'}), 400

        estado = data.get('estado') or 'Pendiente'
        # Normalize possible lower/upper cases
        if isinstance(estado, str):
            estado = estado[0].upper() + estado[1:] if len(estado) > 1 else estado
        if not Tarea.verificar_estado_valido(estado):
            return jsonify({'error': 'Estado inválido'}), 400

        nueva_tarea = Tarea(
            id_usuario=id_usuario,
            id_sala=id_sala,
            titulo=data['titulo'],
            descripcion=data.get('descripcion'),
            fecha_vencimiento=fecha_vencimiento,
            prioridad=prioridad,
            estado=estado,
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
        if 'prioridad' in data:
            pr = (data.get('prioridad') or '').lower()
            if pr not in ['baja', 'media', 'alta']:
                return jsonify({'error': 'Prioridad inválida'}), 400
            tarea.prioridad = pr
        if 'estado' in data:
            es = data.get('estado')
            if isinstance(es, str):
                es = es[0].upper() + es[1:] if len(es) > 1 else es
            if not Tarea.verificar_estado_valido(es):
                return jsonify({'error': 'Estado inválido'}), 400
            tarea.estado = es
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
        # Conteos básicos
        total = Tarea.query.filter_by(id_usuario=id_usuario).count()
        pendientes = Tarea.query.filter_by(id_usuario=id_usuario, estado='Pendiente').count()
        en_progreso = Tarea.query.filter_by(id_usuario=id_usuario, estado='EnProgreso').count()
        en_espera = Tarea.query.filter_by(id_usuario=id_usuario, estado='EnEspera').count()
        completadas = Tarea.query.filter_by(id_usuario=id_usuario, estado='Completado').count()

        # Por prioridad
        por_prioridad = {
            'alta': Tarea.query.filter_by(id_usuario=id_usuario, prioridad='alta').count(),
            'media': Tarea.query.filter_by(id_usuario=id_usuario, prioridad='media').count(),
            'baja': Tarea.query.filter_by(id_usuario=id_usuario, prioridad='baja').count()
        }

        # Vencidas y hoy
        hoy = date.today()
        vencidas = Tarea.query.filter(Tarea.id_usuario == id_usuario, Tarea.estado != 'Completado', Tarea.fecha_vencimiento != None, Tarea.fecha_vencimiento < hoy).count()
        hoy_count = Tarea.query.filter(Tarea.id_usuario == id_usuario, Tarea.fecha_vencimiento == hoy).count()

        # Por estado (más explícito para frontend)
        por_estado = {
            'Pendiente': pendientes,
            'EnProgreso': en_progreso,
            'EnEspera': en_espera,
            'Completado': completadas
        }

        # Últimas tareas (recientes) - limitar a 5
        recientes_q = Tarea.query.filter_by(id_usuario=id_usuario).order_by(Tarea.fecha_creacion.desc()).limit(5).all()
        recientes = [t.to_dict() for t in recientes_q]

        # Series mensuales (ultimos 6 meses) - cantidad creadas y completadas por mes
        from sqlalchemy import func
        today = date.today()
        # Construir lista de los últimos 6 meses (año, mes) en orden cronológico
        months = []
        y = today.year
        m = today.month
        for i in range(6):
            months.append((y, m))
            m -= 1
            if m == 0:
                m = 12
                y -= 1

        monthly = []
        for y, m in reversed(months):
            # contar creadas en ese mes
            creadas = Tarea.query.filter(
                Tarea.id_usuario == id_usuario,
                func.extract('year', Tarea.fecha_creacion) == y,
                func.extract('month', Tarea.fecha_creacion) == m
            ).count()
            # completadas en ese mes (usamos fecha_creacion y estado Completado como aproximacion ya que no hay fecha_completado)
            completadas_mes = Tarea.query.filter(
                Tarea.id_usuario == id_usuario,
                func.extract('year', Tarea.fecha_creacion) == y,
                func.extract('month', Tarea.fecha_creacion) == m,
                Tarea.estado == 'Completado'
            ).count()
            monthly.append({'year': y, 'month': m, 'creadas': creadas, 'completadas': completadas_mes})

        stats = {
            'total': total,
            'pendientes': pendientes,
            'en_progreso': en_progreso,
            'en_espera': en_espera,
            'completadas': completadas,
            'por_prioridad': por_prioridad,
            'vencidas': vencidas,
            'hoy': hoy_count,
            'por_estado': por_estado,
            'recientes': recientes,
            'monthly': monthly
        }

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
