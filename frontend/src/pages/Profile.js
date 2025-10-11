import React, { useEffect, useState } from 'react';
import api from '../services/api';
import cfg from '../services/config';
import { getUsuario, logout } from '../services/auth';

export default function Profile(){
  const local = getUsuario();
  const [usuario, setUsuario] = useState(local || null);
  const [tareas, setTareas] = useState([]);

  useEffect(()=>{
    async function load(){
      try{
        // intenta obtener usuario real desde backend
        const res = await api.get('/auth/me');
        setUsuario(res.data);
      }catch(e){
        // si falla, mantenemos los datos locales
        console.error(e);
      }

      try{
        const res2 = await api.get(cfg.paths.tareas);
        setTareas(Array.isArray(res2.data) ? res2.data : res2.data.results || []);
      }catch(e){ console.error(e); }
    }
    load();
  },[]);

  if(!usuario) return <div>Cargando perfil...</div>;

  return (
    <div className="card">
      <div style={{ display:'flex', alignItems:'center', gap:16 }}>
        <div style={{ width:72, height:72, borderRadius:36, background:'#8b3c86', color:'white', display:'flex', alignItems:'center', justifyContent:'center', fontSize:28 }}>{(usuario.Username||'U')[0]}</div>
        <div>
          <h2>{usuario.Username}</h2>
          <div style={{ color:'#666' }}>{usuario.correo}</div>
          <div style={{ marginTop:8, fontSize:12 }}>Miembro desde: {new Date(usuario.fecha_registro).toLocaleString()}</div>
        </div>
      </div>

      <hr />

      <h3>Resumen</h3>
      <div>Estado: {usuario.activo ? 'Activo' : 'Inactivo'}</div>
      <div>Rol id: {usuario.rol_id}</div>

      <h3 style={{ marginTop:16 }}>Tareas ({tareas.length})</h3>
      <ul>
        {tareas.slice(0,10).map(t=> (
          <li key={t.id_tarea}>{t.titulo} - {t.estado}</li>
        ))}
      </ul>

      <div style={{ marginTop:12 }}>
        <button onClick={()=>logout()}>Cerrar sesión</button>
      </div>
    </div>
  );
}
