import React, { useEffect, useState } from 'react';
import cfg from '../services/config';
import api from '../services/api';
import { getUsuario, logout } from '../services/auth';
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from 'recharts';

const COLORS = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042'];

export default function Dashboard(){
  const usuario = getUsuario();
  const [tareas, setTareas] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [stats, setStats] = useState(null);
  const [filters, setFilters] = useState({ estado:'', prioridad:'' });

  useEffect(()=>{ fetchAll(); fetchStats(); }, []);

  async function fetchAll(){
    setLoading(true); setError('');
    try{
      const q = new URLSearchParams(filters).toString();
      const path = cfg.paths.tareas + (q?('?'+q):'');
      const res = await api.get(path);
      setTareas(Array.isArray(res.data)? res.data : res.data.results || []);
    }catch(e){ console.error(e); setError('Error cargando tareas'); }
    setLoading(false);
  }

  async function fetchStats(){
    try{ const res = await api.get(cfg.paths.estadisticas); setStats(res.data); }catch(e){ console.error(e); }
  }

  function handleLogout(){ logout(); window.location.href = '/login'; }

  return (
    <div style={{ display:'grid', gridTemplateColumns:'1fr 420px', gap:20 }}>
      <div className="card">
        <div style={{ backgroundColor:'#c5a4ebec', padding:'10px 20px', borderRadius:8, display:'flex', justifyContent:'space-between', alignItems:'center' }}>
          <h2 style={{ margin:0 }}>Tareas</h2>
          <div>
            <strong>{usuario?.Username || usuario?.username || usuario?.correo}</strong>
            <button onClick={()=> window.location.href = '/perfil'} style={{ marginLeft:8, backgroundColor:'#4a6fa3', color:'white', border:'none', padding:'6px 12px', borderRadius:4 }}>Ver perfil</button>
            <button onClick={handleLogout} style={{ marginLeft:8, backgroundColor:'#8b3c86ff', color:'white', border:'none', padding:'6px 12px', borderRadius:4 }}>Cerrar sesión</button>
          </div>
        </div>

        <div style={{ marginTop:12 }}>
          { loading ? (<div>Cargando tareas...</div>) : (
            <table className="table">
              <thead><tr><th>Título</th><th>Estado</th><th>Prioridad</th><th>Vence</th></tr></thead>
              <tbody>{tareas.map(t=> (<tr key={t.id_tarea}><td>{t.titulo}</td><td>{t.estado}</td><td>{t.prioridad}</td><td>{t.fecha_vencimiento||'-'}</td></tr>))}</tbody>
            </table>
          )}
          { error && <div style={{ color:'crimson' }}>{error}</div> }
        </div>
      </div>

      <div className="card">
        <h3>Estadísticas</h3>
        { stats ? (
          <div>
            <div style={{ height:220 }}>
              <ResponsiveContainer width="100%" height={200}>
                <PieChart>
                  <Pie data={[{ name:'Pendientes', value:stats.pendientes },{ name:'EnProgreso', value:stats.en_progreso },{ name:'EnEspera', value:stats.en_espera },{ name:'Completadas', value:stats.completadas }]} dataKey="value" nameKey="name" outerRadius={80}>
                    {['Pendientes','EnProgreso','EnEspera','Completadas'].map((k,i)=>(<Cell key={i} fill={COLORS[i%COLORS.length]}/>))}
                  </Pie>
                  <Tooltip />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div style={{ marginTop:12 }}><div>Total: {stats.total}</div><div>Vencidas: {stats.vencidas}</div><div>Hoy: {stats.hoy}</div></div>
          </div>
        ) : (<div>Cargando estadísticas...</div>) }
      </div>
    </div>
  );
}
