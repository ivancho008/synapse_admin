#usuario.py
from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db
from datetime import datetime
import uuid
from flask_login import UserMixin

def generate_uuid():
    return str(uuid.uuid4())

# Roles de usuario
ROL_ADMIN = 1
ROL_CLIENTE = 2

class Usuario(UserMixin, db.Model):
    __tablename__ = 'usuario'
    id_usuario = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    Username = db.Column(db.String(120), nullable=False)
    correo = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    activo = db.Column(db.Boolean, default=True)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    rol_id = db.Column(db.Integer, default=2)
    # additional profile fields
    nombre_completo = db.Column(db.String(200), nullable=True)
    telefono = db.Column(db.String(60), nullable=True)
    ubicacion = db.Column(db.String(200), nullable=True)
    fecha_nacimiento = db.Column(db.Date, nullable=True)
    descripcion = db.Column(db.Text, nullable=True)
    avatar = db.Column(db.String(256), nullable=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        # Safely serialize fecha_registro which may be None on some rows
        fecha = None
        try:
            fecha = self.fecha_registro.isoformat() if self.fecha_registro else None
        except Exception:
            # If anything goes wrong while serializing, log and fallback to None
            try:
                from flask import current_app
                current_app.logger.exception('Error serializing fecha_registro for Usuario id=%s', self.id_usuario)
            except Exception:
                pass
            fecha = None

        return {
            'id_usuario': self.id_usuario,
            'Username': self.Username,
            'nombre_completo': self.nombre_completo,
            'correo': self.correo,
            'fecha_nacimiento': (self.fecha_nacimiento.isoformat() if self.fecha_nacimiento else None),
            'descripcion': self.descripcion,
            'telefono': self.telefono,
            'ubicacion': self.ubicacion,
            'activo': self.activo,
            'fecha_registro': fecha,
            'rol_id': self.rol_id,
            'avatar': self.avatar,
            'avatar_url': (f"/static/avatars/{self.avatar}" if self.avatar else None)
        }

    @staticmethod
    def get_usuario_by_id(id_usuario):
        return Usuario.query.filter_by(id_usuario=id_usuario).first()

