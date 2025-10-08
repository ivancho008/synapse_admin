from ..extensions import db
from datetime import datetime
import uuid


def generate_uuid():
    return str(uuid.uuid4())

class Tarea(db.Model):
    __tablename__ = 'tarea'
    id_tarea = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    id_usuario  = db.Column(db.String(36), db.ForeignKey('usuario.id_usuario'), nullable=False)
    id_sala = db.Column(db.String(36), db.ForeignKey('sala.id_sala'), nullable=True)
    titulo = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)
    fecha_creacion = db.Column(db.DateTime(6), default=datetime.utcnow, nullable=False)
    completada = db.Column(db.Boolean, default=False)
    estado = db.Column(db.String(20), nullable=False)
    fecha_vencimiento = db.Column(db.Date, nullable=True)
    prioridad = db.Column(db.String(20), default='baja', nullable=False)
    comentario = db.Column(db.Text, nullable=True)

    sala = db.relationship('Sala', backref='tareas', lazy=True)

    def to_dict(self):
        return {
            'id_tarea': self.id_tarea,
            'id_usuario ': self.id_usuario ,
            'titulo': self.titulo,
            'descripcion': self.descripcion,
            'fecha_creacion': self.fecha_creacion.isoformat(),
            'completada': self.completada,
            'estado': self.estado,
            'fecha_vencimiento': self.fecha_vencimiento.isoformat() if self.fecha_vencimiento else None,
            'prioridad': self.prioridad,
            'comentario': self.comentario,
            'id_sala': self.id_sala
        }

    @staticmethod
    def verificar_estado_valido(estado):
        return estado in ['Pendiente', 'EnProgreso', 'EnEspera', 'Completado']

    @staticmethod
    def verificar_prioridad_valida(prioridad):
        return prioridad in ['baja', 'media', 'alta']

    @staticmethod
    def verificar_fecha_valida(fecha_str):
        try:
            return datetime.strptime(fecha_str, '%Y-%m-%d').date()
        except ValueError:
            return None

