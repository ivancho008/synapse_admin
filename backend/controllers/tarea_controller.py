from datetime import datetime
from ..models.tarea import Tarea
from ..models import db

# Crear una nueva tarea
def crear_tarea(data):
    try:
        tarea = Tarea(
            id_usuario = data['id_usuario'],
            titulo=data['titulo'],
            descripcion=data.get('descripcion', ''),
            estado=data['estado'],
            fecha_vencimiento=data.get('fecha_vencimiento', None),
            prioridad=data.get('prioridad', 'baja'),
            comentario=data.get('comentario', ''),
            id_sala=data.get('id_sala','' )
        )
        db.session.add(tarea)
        db.session.commit()
        return tarea.to_dict(), 201  # Retorna la tarea creada y el código 201 (Creado)
    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500  # Si hay un error, lo capturamos y retornamos el error

# Editar una tarea existente
def editar_tarea(tarea_id, data):
    try:
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return {'error': 'Tarea no encontrada'}, 404
        
        tarea.titulo = data.get('titulo', tarea.titulo)
        tarea.descripcion = data.get('descripcion', tarea.descripcion)
        tarea.estado = data.get('estado', tarea.estado)
        tarea.fecha_vencimiento = data.get('fecha_vencimiento', tarea.fecha_vencimiento)
        tarea.prioridad = data.get('prioridad', tarea.prioridad)
        tarea.comentario = data.get('comentario', tarea.comentario)
        tarea.id_sala = data.get('id_sala', tarea.id_sala)
        
        db.session.commit()
        return tarea.to_dict(), 200  # Retorna la tarea actualizada

    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

# Eliminar una tarea
def eliminar_tarea(tarea_id):
    try:
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return {'error': 'Tarea no encontrada'}, 404
        
        db.session.delete(tarea)
        db.session.commit()
        return {'mensaje': 'Tarea eliminada exitosamente'}, 200

    except Exception as e:
        db.session.rollback()
        return {'error': str(e)}, 500

# Obtener todas las tareas
def obtener_tareas():
    try:
        tareas = Tarea.query.all()
        return [tarea.to_dict() for tarea in tareas], 200  # Retorna todas las tareas en formato JSON

    except Exception as e:
        return {'error': str(e)}, 500

# Obtener una tarea por su ID
def obtener_tarea_por_id(tarea_id):
    try:
        tarea = Tarea.query.get(tarea_id)
        if not tarea:
            return {'error': 'Tarea no encontrada'}, 404
        return tarea.to_dict(), 200  # Retorna la tarea encontrada

    except Exception as e:
        return {'error': str(e)}, 500
