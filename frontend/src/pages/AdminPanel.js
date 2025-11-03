import React, { useState, useEffect } from 'react';
import api from '../services/api';
import { getUsuario } from '../services/auth';

export default function AdminPanel() {
  const [usuarios, setUsuarios] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Cargar lista de usuarios al montar el componente
  useEffect(() => {
    async function loadUsuarios() {
      try {
        const response = await api.get('/admin/usuarios');
        setUsuarios(response.data || []);
        setError('');
      } catch (e) {
        console.error('Error loading users:', e);
        setError('No se pudieron cargar los usuarios');
      } finally {
        setLoading(false);
      }
    }
    loadUsuarios();
  }, []);

  // Función para eliminar usuario
  async function handleDeleteUser(userId) {
    if (!window.confirm('¿Seguro que deseas eliminar este usuario?')) return;
    
    try {
      await api.delete(`/admin/usuarios/${userId}`);
      setUsuarios(usuarios.filter(u => u.id_usuario !== userId));
      setError('');
    } catch (e) {
      console.error('Error deleting user:', e);
      setError('Error al eliminar usuario');
    }
  }

  if (!getUsuario()?.rol_id === 1) {
    return <div className="error-message">Acceso denegado</div>;
  }

  return (
    <div className="admin-panel">
      <h1>Panel de Administración</h1>
      
      {error && <div className="error-message">{error}</div>}
      
      {loading ? (
        <div>Cargando usuarios...</div>
      ) : (
        <div className="users-table">
          <h2>Usuarios Registrados</h2>
          <table>
            <thead>
              <tr>
                <th>Username</th>
                <th>Email</th>
                <th>Rol</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {usuarios.map(user => (
                <tr key={user.id_usuario}>
                  <td>{user.Username}</td>
                  <td>{user.correo}</td>
                  <td>{user.rol_id === 1 ? 'Admin' : 'Cliente'}</td>
                  <td>{user.activo ? 'Activo' : 'Inactivo'}</td>
                  <td>
                    <button 
                      onClick={() => handleDeleteUser(user.id_usuario)}
                      className="delete-btn"
                    >
                      Eliminar
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      <style jsx>{`
        .admin-panel {
          padding: 2rem;
        }
        .users-table {
          margin-top: 2rem;
        }
        table {
          width: 100%;
          border-collapse: collapse;
        }
        th, td {
          padding: 0.75rem;
          border: 1px solid #ddd;
        }
        th {
          background: #f5f5f5;
        }
        .delete-btn {
          background: #dc3545;
          color: white;
          border: none;
          padding: 0.5rem 1rem;
          border-radius: 4px;
          cursor: pointer;
        }
        .delete-btn:hover {
          background: #c82333;
        }
        .error-message {
          color: #dc3545;
          padding: 1rem;
          margin: 1rem 0;
          border: 1px solid #dc3545;
          border-radius: 4px;
        }
      `}</style>
    </div>
  );
}