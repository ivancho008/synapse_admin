from backend.models.usuario import Usuario
from backend.extensions import db
from backend.app import create_app

def reset_admin():
    app = create_app()
    with app.app_context():
        # Desactivar todos los usuarios existentes
        usuarios = Usuario.query.all()
        for u in usuarios:
            u.activo = False
        db.session.commit()

        # Lista de usuarios a crear (admins y clientes)
        usuarios_nuevos = [
            # Admins
            dict(Username='JohanQ', correo='johanquintero@synapse.com', password='johan1212', rol_id=1),
            dict(Username='CarolM', correo='carolinamarin@synapse.com', password='carol559', rol_id=1),
            dict(Username='IvanY', correo='ivanyate@synapse.com', password='ivan2023', rol_id=1),
            # Clientes
            dict(Username='AndresP', correo='andresp@gmail.com', password='andres123', rol_id=2),
            dict(Username='MariaG', correo='mariag@hotmail.com', password='maria987', rol_id=2),
            dict(Username='CamiloR', correo='camilor@outlook.com', password='camilo456', rol_id=2),
            dict(Username='LauraV', correo='laurav@gmail.com', password='laura789', rol_id=2),
        ]

        for datos in usuarios_nuevos:
            usuario = Usuario.query.filter_by(correo=datos['correo']).first()
            if usuario:
                # Si ya existe, lo reactivamos y actualizamos datos
                usuario.activo = True
                usuario.Username = datos['Username']
                usuario.rol_id = datos['rol_id']
                usuario.set_password(datos['password'])
                print(f"Usuario reactivado/actualizado: {usuario.to_dict()}")
            else:
                usuario = Usuario(
                    Username=datos['Username'],
                    correo=datos['correo'],
                    rol_id=datos['rol_id'],
                    activo=True
                )
                usuario.set_password(datos['password'])
                db.session.add(usuario)
                print(f"Usuario creado: {usuario.Username} ({usuario.correo})")
        db.session.commit()
        print('Usuarios administradores y clientes listos.')

if __name__ == '__main__':
    reset_admin()