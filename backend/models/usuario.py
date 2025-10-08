from werkzeug.security import generate_password_hash, check_password_hash
from ..extensions import db
from datetime import datetime
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Usuario(db.Model):
    __tablename__ = 'usuario'
    id_usuario = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    Username = db.Column(db.String(120), nullable=False)
    correo = db.Column(db.String(200), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    activo = db.Column(db.Boolean, default=True)
    fecha_registro = db.Column(db.DateTime, default=datetime.utcnow)
    rol_id = db.Column(db.Integer, default=2)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id_usuario': self.id_usuario,
            'Username': self.Username,
            'correo': self.correo,
            'activo': self.activo,
            'fecha_registro': self.fecha_registro.isoformat(),
            'rol_id': self.rol_id
        }

    @staticmethod
    def get_usuario_by_id(id_usuario):
        return Usuario.query.filter_by(id_usuario=id_usuario).first()

