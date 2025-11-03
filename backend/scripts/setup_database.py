import os
import sqlite3
from backend.app import create_app
from backend.extensions import db
from backend.models.usuario import Usuario
from backend.models.tarea import Tarea

def setup_database():
    # Crear la aplicación
    app = create_app()
    
    with app.app_context():
        # Eliminar base de datos si existe
        db_path = os.path.join(os.path.dirname(__file__), 'dev.sqlite')
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
                print(f"Base de datos anterior eliminada: {db_path}")
            except Exception as e:
                print(f"No se pudo eliminar la base de datos: {e}")
                return

        # Crear todas las tablas
        db.create_all()
        print("Tablas creadas exitosamente")

        # Crear usuarios administradores
        admins = [
            {
                'Username': 'JohanQ',
                'correo': 'johanquintero@synapse.com',
                'password': 'johan1212',
                'rol_id': 1
            },
            {
                'Username': 'CarolM',
                'correo': 'carolinamarin@synapse.com',
                'password': 'carol559',
                'rol_id': 1
            },
            {
                'Username': 'IvanY',
                'correo': 'ivanyate@synapse.com',
                'password': 'ivan2023',
                'rol_id': 1
            }
        ]

        for admin_data in admins:
            admin = Usuario(
                Username=admin_data['Username'],
                correo=admin_data['correo'],
                rol_id=admin_data['rol_id']
            )
            admin.set_password(admin_data['password'])
            db.session.add(admin)
            print(f"Admin creado: {admin.Username}")

        # Crear usuarios regulares
        users = [
            {
                'Username': 'AndresP',
                'correo': 'andresp@gmail.com',
                'password': 'andres123',
                'rol_id': 2
            },
            {
                'Username': 'MariaG',
                'correo': 'mariag@hotmail.com',
                'password': 'maria987',
                'rol_id': 2
            }
        ]

        for user_data in users:
            user = Usuario(
                Username=user_data['Username'],
                correo=user_data['correo'],
                rol_id=user_data['rol_id']
            )
            user.set_password(user_data['password'])
            db.session.add(user)
            print(f"Usuario regular creado: {user.Username}")

        # Guardar cambios
        db.session.commit()
        print("\nBase de datos configurada exitosamente")

        # Verificar usuarios creados
        all_users = Usuario.query.all()
        print("\nUsuarios en la base de datos:")
        for user in all_users:
            print(f"- {user.Username} ({user.correo}) - Rol: {user.rol_id}")

if __name__ == '__main__':
    setup_database()