-- Crear tabla de roles si no existe
CREATE TABLE IF NOT EXISTS roles (
    id INTEGER PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion TEXT
);

-- Insertar roles básicos
INSERT OR REPLACE INTO roles (id, nombre, descripcion) VALUES 
(1, 'admin', 'Administrador del sistema con acceso total'),
(2, 'cliente', 'Usuario normal del sistema');

-- Asegurarnos de que la tabla usuario tenga la columna rol_id
ALTER TABLE usuario ADD COLUMN IF NOT EXISTS rol_id INTEGER DEFAULT 2 REFERENCES roles(id);

-- Crear índice para rol_id si no existe
CREATE INDEX IF NOT EXISTS idx_usuario_rol ON usuario(rol_id);

-- Actualizar el script create_admin.py para usar las nuevas credenciales