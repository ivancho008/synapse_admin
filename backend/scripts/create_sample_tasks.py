from backend.models.usuario import Usuario
from backend.models.tarea import Tarea
from backend.extensions import db
from backend.app import create_app
from datetime import datetime, timedelta

def create_sample_tasks():
    app = create_app()
    with app.app_context():
        # Obtener todos los usuarios no administradores
        usuarios = Usuario.query.filter_by(rol_id=2).all()
        
        # Tareas de ejemplo para cada usuario
        for usuario in usuarios:
            tareas = [
                {
                    'titulo': 'Informe mensual',
                    'descripcion': 'Preparar el informe de actividades del mes',
                    'estado': 'Pendiente',
                    'fecha_vencimiento': datetime.now().date() + timedelta(days=5),
                    'prioridad': 'alta'
                },
                {
                    'titulo': 'Reunión de equipo',
                    'descripcion': 'Coordinar reunión semanal con el equipo',
                    'estado': 'EnProgreso',
                    'fecha_vencimiento': datetime.now().date() + timedelta(days=2),
                    'prioridad': 'media'
                },
                {
                    'titulo': 'Actualizar documentación',
                    'descripcion': 'Revisar y actualizar la documentación del proyecto',
                    'estado': 'EnEspera',
                    'fecha_vencimiento': datetime.now().date() + timedelta(days=7),
                    'prioridad': 'baja'
                }
            ]
            
            for datos_tarea in tareas:
                tarea = Tarea(
                    id_usuario=usuario.id_usuario,
                    titulo=datos_tarea['titulo'],
                    descripcion=datos_tarea['descripcion'],
                    estado=datos_tarea['estado'],
                    fecha_vencimiento=datos_tarea['fecha_vencimiento'],
                    prioridad=datos_tarea['prioridad']
                )
                db.session.add(tarea)
                print(f"Tarea creada para {usuario.Username}: {tarea.titulo}")
        
        db.session.commit()
        print('Tareas de ejemplo creadas exitosamente.')

if __name__ == '__main__':
    create_sample_tasks()