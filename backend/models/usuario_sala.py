from ..extensions import db
import uuid

def generate_uuid():
    return str(uuid.uuid4())

class UsuarioSala(db.Model):
    __tablename__ = 'usuario_sala'
    id = db.Column(db.String(36), primary_key=True, default=generate_uuid)
    id_usuario = db.Column(db.String(36), db.ForeignKey('usuario.id_usuario'), nullable=False)
    id_sala = db.Column(db.String(36), db.ForeignKey('sala.id_sala'), nullable=False)
    activo = db.Column(db.Boolean, default=True)

    def to_dict(self):
        return {
            'id': self.id,
            'id_usuario': self.id_usuario,
            'id_sala': self.id_sala,
            'activo': self.activo
        }

    # Este es el método estático
    @staticmethod
    def verificar_usuario_sala(id_usuario, id_sala):
        print(f"Verificando si el usuario {id_usuario} pertenece a la sala {id_sala}")
        usuario_sala = UsuarioSala.query.filter_by(id_usuario=id_usuario, id_sala=id_sala, activo=True).first()
        if usuario_sala:
            print(f"Usuario {id_usuario} pertenece a la sala {id_sala}")
        else:
            print(f"Usuario {id_usuario} no pertenece a la sala {id_sala}")
        return usuario_sala
