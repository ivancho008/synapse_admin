from backend.app import app
from backend.extensions import db
from backend.models.usuario import Usuario

if __name__ == '__main__':
    with app.app_context():
        users = Usuario.query.all()
        print('Usuarios en DB:', len(users))
        for u in users:
            print(u.id_usuario, u.Username, u.correo, u.password_hash)
