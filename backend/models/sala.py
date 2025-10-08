from ..extensions import db
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class Sala(db.Model):
    __tablename__ = 'sala'
    id_sala = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    nombre = db.Column(db.String(200), nullable=False)
    descripcion = db.Column(db.Text, nullable=True)

    def to_dict(self):
        return {
            'id_sala': self.id_sala,
            'nombre': self.nombre,
            'descripcion': self.descripcion
        }
