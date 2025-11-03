import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.models.usuario import Usuario
from backend.extensions import db
from backend.app import create_app

def create_admin():
    app = create_app()
    with app.app_context():
        admin = Usuario.query.filter_by(rol_id=1).first()
        if admin:
            print("Ya existe un usuario admin:", admin.to_dict())
            return
            
        admin = Usuario(
            Username='IvanYate',
            correo='ivanyate@gmail.com',
            rol_id=1
        )
        admin.set_password('Holasoyivan1234')
        db.session.add(admin)
        db.session.commit()
        print('Admin creado:', admin.to_dict())

if __name__ == '__main__':
    create_admin()