import React, { useEffect, useState } from 'react';
import { Edit2, Phone, Calendar, MapPin } from 'lucide-react';
import api from '../services/api';
import EditProfileModal from '../components/EditProfileModal';

export default function Profile() {
  const [usuario, setUsuario] = useState(() => {
    try {
      const cached = localStorage.getItem('synapse_usuario');
      return cached ? JSON.parse(cached) : null;
    } catch (e) {
      return null;
    }
  });
  const [tareas, setTareas] = useState([]);
  const [logros] = useState([
    { nombre: 'Meditador Novato', icono: '🎯' },
    { nombre: 'Concentración 7 días', icono: '🎯' },
    { nombre: 'Primer Pomodoro', icono: '🎯' },
    { nombre: 'Explorador Zen', icono: '🎯' }
  ]);
  const [modalOpen, setModalOpen] = useState(false);
  const [tab, setTab] = useState('info');

  useEffect(() => {
    const load = async () => {
      try {
        const res = await api.get('/auth/me');
        setUsuario(res.data);
      } catch (e) {
        console.error('Error cargando usuario:', e);
        setUsuario({
          Username: 'Usuario',
          correo: '',
          telefono: '',
          ubicacion: '',
          fecha_nacimiento: null,
          avatar_url: null,
          nivel: 1,
          sesiones: 0,
          meditadas: '0h',
          descripcion: ''
        });
      }

      try {
        const res2 = await api.get('/tareas');
        setTareas(Array.isArray(res2.data) ? res2.data : res2.data.results || []);
      } catch (e) {
        console.error('Error cargando tareas:', e);
        setTareas([]);
      }
    };
    load();
  }, []);

  const getInitials = (name) => {
    if (!name) return 'U';
    return name
      .split(' ')
      .map(n => n[0] || '')
      .join('')
      .substring(0, 2)
      .toUpperCase();
  };

  const displayName = usuario?.nombre_completo || usuario?.Username || usuario?.name || 'Usuario';
  const displayEmail = usuario?.correo || usuario?.email || '';

  const handleModalUpdated = (updatedUser) => {
    setUsuario(updatedUser);
    try {
      localStorage.setItem('synapse_usuario', JSON.stringify(updatedUser));
    } catch (e) {
      console.error('Error guardando en localStorage:', e);
    }
  };

  const handleRemoveAvatar = async () => {
    if (!usuario) return;
    if (!window.confirm('¿Eliminar la foto de perfil?')) return;
    try {
      const fd = new FormData();
      fd.append('remove_avatar', '1');
      const res = await api.put('/auth/me', fd);
      setUsuario(res.data);
      try { localStorage.setItem('synapse_usuario', JSON.stringify(res.data)); } catch(e){}
    } catch (e) {
      console.error('Error eliminando avatar:', e);
      alert('No se pudo eliminar la foto');
    }
  };

  const handleDescripcionBlur = async () => {
    if (!usuario) return;
    
    try {
      const fd = new FormData();
      fd.append('descripcion', usuario.descripcion || '');
      // Let axios set the Content-Type and boundary for FormData
      const res = await api.put('/auth/me', fd);
      setUsuario(res.data);
      try {
        localStorage.setItem('synapse_usuario', JSON.stringify(res.data));
      } catch (e) {
        console.error('Error guardando en localStorage:', e);
      }
    } catch (e) {
      console.error('Error actualizando descripción:', e);
      alert('No se pudo actualizar la descripción');
    }
  };

  if (!usuario) return <div style={{ padding: 20 }}>Cargando perfil...</div>;

  return (
    <div style={{
      maxWidth: 1200,
      margin: '0 auto',
      padding: 20,
      fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
    }}>
      {/* Header */}
      <div style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 32, fontWeight: 700, margin: 0, color: '#1a1a1a' }}>
          Mi Perfil
        </h1>
        <p style={{ color: '#666', fontSize: 14, margin: '4px 0 0 0' }}>
          Gestiona tu información personal y preferencias
        </p>
      </div>

      {/* Tabs */}
      <div style={{
        display: 'flex',
        gap: 8,
        marginBottom: 24,
        borderBottom: '2px solid #f0f0f0'
      }}>
        <button
          onClick={() => setTab('info')}
          style={{
            padding: '12px 24px',
            border: 'none',
            background: tab === 'info' ? 'var(--primary-gradient)' : 'transparent',
            color: tab === 'info' ? 'white' : '#666',
            borderRadius: '12px 12px 0 0',
            cursor: 'pointer',
            fontWeight: 600,
            fontSize: 14,
            transition: 'all 0.3s'
          }}
        >
          Información
        </button>
        <button
          onClick={() => setTab('stats')}
          style={{
            padding: '12px 24px',
            border: 'none',
            background: tab === 'stats' ? 'var(--primary-gradient)' : 'transparent',
            color: tab === 'stats' ? 'white' : '#666',
            borderRadius: '12px 12px 0 0',
            cursor: 'pointer',
            fontWeight: 600,
            fontSize: 14,
            transition: 'all 0.3s'
          }}
        >
          Estadísticas
        </button>
        <button
          onClick={() => setTab('settings')}
          style={{
            padding: '12px 24px',
            border: 'none',
            background: tab === 'settings' ? 'var(--primary-gradient)' : 'transparent',
            color: tab === 'settings' ? 'white' : '#666',
            borderRadius: '12px 12px 0 0',
            cursor: 'pointer',
            fontWeight: 600,
            fontSize: 14,
            transition: 'all 0.3s'
          }}
        >
          Configuración
        </button>
      </div>

      {/* Tab: Información */}
      {tab === 'info' && (
        <>
          {/* Profile Card */}
          <div style={{
            background: 'var(--primary-gradient)',
            borderRadius: 20,
            padding: 32,
            color: 'white',
            marginBottom: 24,
            boxShadow: '0 10px 30px rgba(168, 85, 247, 0.3)'
          }}>
            <div style={{
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between'
            }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}>
                <div style={{
                  width: 80,
                  height: 80,
                  borderRadius: '50%',
                  background: 'rgba(255, 255, 255, 0.3)',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 32,
                  fontWeight: 700,
                  border: '3px solid rgba(255, 255, 255, 0.5)'
                }}>
                  <div style={{position:'relative', width:'100%', height:'100%'}}>
                    {usuario?.avatar_url ? (
                      <img
                        src={usuario.avatar_url}
                        alt="avatar"
                        style={{
                          width: '100%',
                          height: '100%',
                          objectFit: 'cover',
                          borderRadius: '50%'
                        }}
                      />
                    ) : (
                      getInitials(displayName)
                    )}
                    {usuario?.avatar_url && (
                      <button
                        onClick={handleRemoveAvatar}
                        style={{
                          position: 'absolute',
                          top: -8,
                          right: -8,
                          background: '#fff',
                          border: '1px solid #e5e7eb',
                          borderRadius: 999,
                          width: 28,
                          height: 28,
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          cursor: 'pointer',
                          boxShadow: '0 2px 6px rgba(0,0,0,0.08)'
                        }}
                        title="Eliminar foto"
                      >
                        {/* trash icon */}
                        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg"><path d="M3 6h18" stroke="#6b21a8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/><path d="M8 6v12a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V6" stroke="#6b21a8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/><path d="M10 11v6" stroke="#6b21a8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/><path d="M14 11v6" stroke="#6b21a8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/><path d="M9 6l1-2h4l1 2" stroke="#6b21a8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/></svg>
                      </button>
                    )}
                  </div>
                </div>
                <div>
                  <h2 style={{ margin: 0, fontSize: 28, fontWeight: 700 }}>
                    {displayName}
                  </h2>
                  <p style={{ margin: '4px 0 0 0', opacity: 0.9, fontSize: 14 }}>
                    {displayEmail}
                  </p>
                </div>
              </div>
              <button
                onClick={() => setModalOpen(true)}
                style={{
                  background: 'rgba(255, 255, 255, 0.9)',
                  border: 'none',
                  padding: '10px 20px',
                  borderRadius: 10,
                  cursor: 'pointer',
                  fontWeight: 600,
                  color: '#a855f7',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                  fontSize: 14
                }}
              >
                <Edit2 size={16} />
                Editar Perfil
              </button>
            </div>
          </div>

          {/* Grid de información */}
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 24 }}>
            {/* Información Personal */}
            <div style={{
              background: 'white',
              borderRadius: 16,
              padding: 24,
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)'
            }}>
              <h3 style={{
                margin: '0 0 20px 0',
                fontSize: 18,
                fontWeight: 700,
                color: '#1a1a1a'
              }}>
                Información Personal
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div style={{ background: '#f3e8ff', padding: 8, borderRadius: 8 }}>
                    <Phone size={18} color="#a855f7" />
                  </div>
                  <div>
                    <div style={{ fontSize: 12, color: '#666' }}>Teléfono</div>
                      <div style={{ fontWeight: 600, color: '#1a1a1a' }}>
                      {usuario?.telefono || '—'}
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div style={{ background: '#f3e8ff', padding: 8, borderRadius: 8 }}>
                    <Calendar size={18} color="#a855f7" />
                  </div>
                  <div>
                    <div style={{ fontSize: 12, color: '#666' }}>Fecha de Nacimiento</div>
                      <div style={{ fontWeight: 600, color: '#1a1a1a' }}>
                      {usuario?.fecha_nacimiento
                        ? new Date(usuario.fecha_nacimiento).toLocaleDateString('es-ES')
                        : '—'}
                    </div>
                  </div>
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div style={{ background: '#f3e8ff', padding: 8, borderRadius: 8 }}>
                    <MapPin size={18} color="#a855f7" />
                  </div>
                  <div>
                    <div style={{ fontSize: 12, color: '#666' }}>Ubicación</div>
                    <div style={{ fontWeight: 600, color: '#1a1a1a' }}>
                      {usuario?.ubicacion || '—'}
                    </div>
                  </div>
                </div>
              </div>
            </div>

            {/* Logros Recientes */}
            <div style={{
              background: 'white',
              borderRadius: 16,
              padding: 24,
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)'
            }}>
              <h3 style={{
                margin: '0 0 20px 0',
                fontSize: 18,
                fontWeight: 700,
                color: '#1a1a1a'
              }}>
                Logros Recientes
              </h3>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                {logros.map((logro, idx) => (
                  <div
                    key={idx}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: 12,
                      padding: 12,
                      background: '#faf5ff',
                      borderRadius: 10,
                      border: '1px solid #f3e8ff'
                    }}
                  >
                    <div style={{
                      width: 36,
                      height: 36,
                      borderRadius: '50%',
                      background: 'var(--primary-gradient)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      color: 'white',
                      fontWeight: 700,
                      fontSize: 18
                    }}>
                      {logro.icono}
                    </div>
                    <span style={{ fontWeight: 600, color: '#1a1a1a', fontSize: 14 }}>
                      {logro.nombre}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Sobre mí */}
          <div style={{
            display: 'grid',
            gridTemplateColumns: '1fr',
            gap: 24,
            marginTop: 24
          }}>
            <div style={{
              background: 'white',
              borderRadius: 16,
              padding: 24,
              boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)'
            }}>
              <h3 style={{
                margin: '0 0 12px 0',
                fontSize: 18,
                fontWeight: 700,
                color: '#1a1a1a'
              }}>
                Sobre mí
              </h3>
              <input
                type="text"
                placeholder="Añade una breve biografía sobre ti."
                value={usuario.descripcion || ''}
                onChange={e => setUsuario(u => ({ ...u, descripcion: e.target.value }))}
                onBlur={handleDescripcionBlur}
                style={{
                  width: '100%',
                  padding: 10,
                  borderRadius: 8,
                  border: '1px solid #ddd',
                  fontSize: 14,
                  fontFamily: 'inherit'
                }}
              />
            </div>
          </div>
        </>
      )}

      {/* Tab: Estadísticas */}
      {tab === 'stats' && (
        <div style={{
          background: 'white',
          borderRadius: 16,
          padding: 24,
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)'
        }}>
          <h3 style={{
            margin: '0 0 20px 0',
            fontSize: 18,
            fontWeight: 700,
            color: '#1a1a1a'
          }}>
            Estadísticas
          </h3>
          <div>Mis tareas: {tareas.length}</div>
        </div>
      )}

      {/* Tab: Configuración */}
      {tab === 'settings' && (
        <div style={{
          background: 'white',
          borderRadius: 16,
          padding: 24,
          boxShadow: '0 2px 8px rgba(0, 0, 0, 0.08)'
        }}>
          <h3 style={{
            margin: '0 0 20px 0',
            fontSize: 18,
            fontWeight: 700,
            color: '#1a1a1a'
          }}>
            Configuración de la cuenta
          </h3>
          <button
            onClick={() => alert('Cambiar contraseña (no implementado)')}
            style={{
              background: 'var(--primary-gradient)',
              border: 'none',
              padding: '10px 20px',
              borderRadius: 10,
              color: 'white',
              fontWeight: 600,
              cursor: 'pointer',
              fontSize: 14
            }}
          >
            Cambiar contraseña
          </button>
        </div>
      )}

      {/* Modal de edición */}
      <EditProfileModal
        open={modalOpen}
        onClose={() => setModalOpen(false)}
        usuario={usuario}
        onUpdated={handleModalUpdated}
      />
    </div>
  );
}