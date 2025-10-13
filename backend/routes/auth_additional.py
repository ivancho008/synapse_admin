@auth_bp.route('/delete-account', methods=['POST'])
@jwt_required
def delete_account():
    current_user_id = get_jwt_identity()
    user = Usuario.query.get(current_user_id)
    
    # Verificar contraseña para confirmar eliminación
    data = request.get_json()
    if not user.check_password(data.get('password', '')):
        return jsonify({'error': 'Contraseña incorrecta'}), 401

    # Registrar la actividad
    activity = UserActivity(
        user_id=user.id_usuario,
        action_type='account_deletion',
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )
    db.session.add(activity)

    # Marcar como inactivo en lugar de eliminar
    user.activo = False
    db.session.commit()

    return jsonify({'message': 'Cuenta eliminada correctamente'})

@auth_bp.route('/logout-all-devices', methods=['POST'])
@jwt_required
def logout_all_devices():
    current_user_id = get_jwt_identity()
    user = Usuario.query.get(current_user_id)
    
    # Verificar contraseña
    data = request.get_json()
    if not user.check_password(data.get('password', '')):
        return jsonify({'error': 'Contraseña incorrecta'}), 401

    # Registrar la actividad
    activity = UserActivity(
        user_id=user.id_usuario,
        action_type='logout_all_devices',
        ip_address=request.remote_addr,
        user_agent=request.user_agent.string
    )
    db.session.add(activity)
    db.session.commit()

    # La lógica real de invalidar todas las sesiones se implementaría aquí
    # Por ejemplo, cambiando una marca de tiempo en el usuario que invalide todos los tokens anteriores

    return jsonify({'message': 'Sesión cerrada en todos los dispositivos'})