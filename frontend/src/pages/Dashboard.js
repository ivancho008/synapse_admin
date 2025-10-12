import React, { useEffect, useState } from 'react';
import cfg from '../services/config';
import api from '../services/api';
import { getUsuario, logout } from '../services/auth';
import {
  PieChart, Pie, Cell, Tooltip, ResponsiveContainer,
  BarChart, Bar, XAxis, YAxis, LineChart, Line
} from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042']; 

export default function Dashboard() {
  const usuario = getUsuario(); 
  const [tareas, setTareas] = useState([]); 
  const [loading, setLoading] = useState(false); 
  const [error, setError] = useState(''); 
  const [form, setForm] = useState({ 
    titulo: '', descripcion: '', fecha_vencimiento: '', 
    prioridad: 'baja', estado: 'Pendiente', comentario: '', sala_id: '' 
  }); 
  const [editingId, setEditingId] = useState(null); 
  const [stats, setStats] = useState(null); 
  const [filters, setFilters] = useState({ estado: '', prioridad: '' });

  useEffect(() => {
    fetchAll(); 
    fetchStats(); 
  }, []); 
  function handleLogout() {
    logout(); // Elimina el token y los datos del usuario
    // Redirigir usando location para evitar dependencia de navigate
    window.location.href = '/login'; // Redirige a la página de login
  }

  async function fetchAll() {
    setLoading(true); 
    setError('');
    try {
      const q = new URLSearchParams(filters).toString(); 
      const path = cfg.paths.tareas + (q ? ('?' + q) : ''); 
      const res = await api.get(path); 
      setTareas(Array.isArray(res.data) ? res.data : res.data.results || []);
    } catch (e) {
      console.error(e); 
      setError('Error cargando tareas: ' + (e.response?.data || e.message));
    } 
    setLoading(false); 
  } 

  async function fetchStats() {
    try {
      const res = await api.get(cfg.paths.estadisticas); 
      setStats(res.data); 
    } catch (e) {
      console.error(e); 
    } 
  }

  async function handleCreateOrUpdate(e) {
    e.preventDefault(); 
    setError(''); 
    try {
      const payload = { ...form }; 
      if (editingId) { 
        await api.put(`${cfg.paths.tareas}/${editingId}`, payload); 
      } else { 
        await api.post(cfg.paths.tareas, payload); 
      }
      setForm({ 
        titulo: '', descripcion: '', fecha_vencimiento: '', 
        prioridad: 'baja', estado: 'Pendiente', comentario: '', sala_id: '' 
      }); 
      setEditingId(null); 
      await fetchAll(); 
      await fetchStats(); 
    } catch (e) {
      console.error(e); 
      setError('Error guardando tarea: ' + (e.response?.data || e.message));
    } 
  }

  function startEdit(t) {
    setEditingId(t.id_tarea); 
    setForm({ 
      titulo: t.titulo || '', descripcion: t.descripcion || '', 
      fecha_vencimiento: t.fecha_vencimiento || '', 
      prioridad: t.prioridad || 'baja', estado: t.estado || 'Pendiente', 
      comentario: t.comentario || '', sala_id: t.sala_id || '' 
    }); 
    window.scrollTo({ top: 0, behavior: 'smooth' });
  }

  async function handleDelete(id) {
    if (!window.confirm('¿Eliminar tarea?')) return; 
    try {
      await api.delete(`${cfg.paths.tareas}/${id}`); 
      await fetchAll(); 
      await fetchStats(); 
    } catch (e) {
      console.error(e); 
      setError('Error eliminando: ' + (e.response?.data || e.message));
    } 
  }
  // Valores defensivos para evitar errores si stats o tareas son undefined
  const safeStats = stats || {};
  const monthlyData = Array.isArray(safeStats.monthly) ? safeStats.monthly : [];
  const recientesData = Array.isArray(safeStats.recientes) ? safeStats.recientes : [];
  const porPrioridad = safeStats.por_prioridad || { alta: 0, media: 0, baja: 0 };
  const safeTareas = Array.isArray(tareas) ? tareas : [];

  return (
    <div className="dashboard-root">
      <div className="dashboard-grid">
        <div className="dashboard-left">
          <div className="left-form card">
            {/* Header */}
            <div className="header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', backgroundColor: '#f3eefe', padding: '10px 14px', borderRadius: 8 }}>
              <h2 style={{ margin: 0 }}>Tareas</h2>
              <div>
                <strong>{usuario?.Username || usuario?.username || usuario?.correo}</strong>
                <button onClick={() => { logout(); window.location.href = '/login'; }} style={{ marginLeft: 8 }}>Cerrar sesión</button>
              </div>
            </div>

            <form onSubmit={handleCreateOrUpdate} style={{ marginTop: 12 }}>
              <label>Título</label>
              <input value={form.titulo} onChange={e => setForm({ ...form, titulo: e.target.value })} required />
              <label>Descripción</label>
              <textarea value={form.descripcion} onChange={e => setForm({ ...form, descripcion: e.target.value })} />
              <label>Fecha vencimiento</label>
              <input type="date" value={form.fecha_vencimiento || ''} onChange={e => setForm({ ...form, fecha_vencimiento: e.target.value })} />
              <label>Prioridad</label>
              <select value={form.prioridad} onChange={e => setForm({ ...form, prioridad: e.target.value })}>
                <option value="baja">baja</option>
                <option value="media">media</option>
                <option value="alta">alta</option>
              </select>
              <label>Estado</label>
              <select value={form.estado} onChange={e => setForm({ ...form, estado: e.target.value })}>
                <option value="Pendiente">Pendiente</option>
                <option value="EnProgreso">EnProgreso</option>
                <option value="EnEspera">EnEspera</option>
                <option value="Completado">Completado</option>
              </select>
              <label>Comentario</label>
              <textarea value={form.comentario} onChange={e => setForm({ ...form, comentario: e.target.value })} />
              <label>Sala ID (opcional)</label>
              <input value={form.sala_id} onChange={e => setForm({ ...form, sala_id: e.target.value })} />

              <div style={{ display: 'flex', gap: 8, marginTop: 10 }}>
                <button type="submit">{editingId ? 'Guardar cambios' : 'Crear tarea'}</button>
                {editingId && <button type="button" onClick={() => { setEditingId(null); setForm({ titulo: '', descripcion: '', fecha_vencimiento: '', prioridad: 'baja', estado: 'Pendiente', comentario: '', sala_id: '' }); }}>Cancelar</button>}
              </div>
            </form>

            <div style={{ marginTop: 18 }}>
              <h3>Filtros</h3>
              <div className="filters-row">
                <select value={filters.estado} onChange={e => { setFilters({ ...filters, estado: e.target.value }); }}>
                  <option value="">Todos estados</option>
                  <option value="Pendiente">Pendiente</option>
                  <option value="EnProgreso">EnProgreso</option>
                  <option value="EnEspera">EnEspera</option>
                  <option value="Completado">Completado</option>
                </select>
                <select value={filters.prioridad} onChange={e => { setFilters({ ...filters, prioridad: e.target.value }); }}>
                  <option value="">Todas prioridades</option>
                  <option value="alta">alta</option>
                  <option value="media">media</option>
                  <option value="baja">baja</option>
                </select>
                <button onClick={fetchAll}>Aplicar</button>
              </div>
            </div>

            {loading ? (
              <div style={{ marginTop: 12 }}>Cargando tareas...</div>
            ) : (
              <table className="table" style={{ marginTop: 12 }}>
                <thead>
                  <tr>
                    <th>Título</th>
                    <th>Estado</th>
                    <th>Prioridad</th>
                    <th>Vence</th>
                    <th>Acciones</th>
                  </tr>
                </thead>
                <tbody>
                  {safeTareas.map(t => (
                    <tr key={t.id_tarea}>
                      <td>{t.titulo}</td>
                      <td>{t.estado}</td>
                      <td>{t.prioridad}</td>
                      <td>{t.fecha_vencimiento || '-'}</td>
                      <td>
                        <button onClick={() => startEdit(t)}>Editar</button>
                        <button onClick={() => handleDelete(t.id_tarea)} style={{ marginLeft: 8 }}>Eliminar</button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            )}

            {error && <div className="error-message" style={{ marginTop: 12 }}>{error}</div>}
          </div>
        </div>

        <div className="dashboard-right">
          <div className="card">
            <h3>Resumen</h3>
            {stats ? (
              <div>
                <div className="metrics-row">
                  <div className="metric"><small>Total tareas</small><div className="value">{safeStats.total ?? 0}</div></div>
                  <div className="metric"><small>Pendientes</small><div className="value">{safeStats.pendientes ?? 0}</div></div>
                  <div className="metric"><small>Completadas</small><div className="value">{safeStats.completadas ?? 0}</div></div>
                </div>

                <div className="chart-wrap" style={{ marginBottom: 12 }}>
                  <ResponsiveContainer width="100%" height="100%">
                    <PieChart>
                      <Pie data={[{ name: 'Pendientes', value: safeStats.pendientes || 0 },{ name: 'En Progreso', value: safeStats.en_progreso || 0 },{ name: 'En Espera', value: safeStats.en_espera || 0 },{ name: 'Completadas', value: safeStats.completadas || 0 }]} dataKey="value" nameKey="name" outerRadius={70}>
                        {['Pendientes', 'EnProgreso', 'EnEspera', 'Completadas'].map((k, i) => (<Cell key={i} fill={COLORS[i % COLORS.length]} />))}
                      </Pie>
                      <Tooltip />
                    </PieChart>
                  </ResponsiveContainer>
                </div>

                <h4>Por prioridad</h4>
                <ResponsiveContainer width="100%" height={120}>
                  <BarChart data={[{ name: 'alta', value: porPrioridad.alta || 0 },{ name: 'media', value: porPrioridad.media || 0 },{ name: 'baja', value: porPrioridad.baja || 0 }]}>
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="value" fill="#8884d8" />
                  </BarChart>
                </ResponsiveContainer>

                <h4 style={{ marginTop: 12 }}>Actividad mensual</h4>
                <div className="chart-wrap">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={monthlyData.map(m => ({ name: `${m.month}/${m.year}`, creadas: m.creadas || 0, completadas: m.completadas || 0 }))}>
                      <XAxis dataKey="name" />
                      <YAxis />
                      <Tooltip />
                      <Line type="monotone" dataKey="creadas" stroke="#82ca9d" />
                      <Line type="monotone" dataKey="completadas" stroke="#8884d8" />
                    </LineChart>
                  </ResponsiveContainer>
                </div>

                <h4 style={{ marginTop: 12 }}>Tareas recientes</h4>
                <div className="recent-list">
                  {recientesData.map(r => (
                    <div className="recent-item" key={r.id_tarea}>
                      <div style={{ fontWeight:700 }}>{r.titulo}</div>
                      <div className="muted">{r.estado} • {r.prioridad} • {r.fecha_vencimiento || 'sin fecha'}</div>
                    </div>
                  ))}
                </div>

                <div style={{ marginTop: 8 }}>
                  <div>Total: {safeStats.total ?? 0}</div>
                  <div>Vencidas: {safeStats.vencidas ?? 0}</div>
                  <div>Hoy: {safeStats.hoy ?? 0}</div>
                </div>
              </div>
            ) : (
              <div>Cargando estadísticas...</div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
