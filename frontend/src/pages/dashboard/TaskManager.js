import React, { useState, useEffect } from 'react';
import api from '../../services/api';

export default function TaskManager() {
  const [stats, setStats] = useState({
    totalTareas: 5,
    completadas: 2,
    paraHoy: 3,
    efectividad: '40%'
  });

  const [tareas, setTareas] = useState([]);
  const [activeTab, setActiveTab] = useState('misTareas');
  const [newTask, setNewTask] = useState({
    titulo: '',
    descripcion: '',
    prioridad: 'media',
    categoria: 'personal',
    fechaVencimiento: ''
  });

  useEffect(() => {
    fetchTareas();
    fetchStats();
  }, []);

  const fetchTareas = async () => {
    try {
      const response = await api.get('/tareas');
      setTareas(response.data);
    } catch (error) {
      console.error('Error cargando tareas:', error);
    }
  };

  const fetchStats = async () => {
    try {
      const response = await api.get('/tareas/stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error cargando estadísticas:', error);
    }
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    try {
      await api.post('/tareas', newTask);
      setNewTask({
        titulo: '',
        descripcion: '',
        prioridad: 'media',
        categoria: 'personal',
        fechaVencimiento: ''
      });
      await fetchTareas();
      await fetchStats();
    } catch (error) {
      console.error('Error creando tarea:', error);
    }
  };

  const handleTaskStatusChange = async (taskId, newStatus) => {
    try {
      await api.put(`/tareas/${taskId}`, { estado: newStatus });
      await fetchTareas();
      await fetchStats();
    } catch (error) {
      console.error('Error actualizando tarea:', error);
    }
  };

  return (
    <div className="task-manager-section">
      <div className="section-header">
        <h1>Gestión de Tareas</h1>
        <p>Organiza y completa tus actividades de manera eficiente</p>
        <button className="new-task-btn">+ Nueva Tarea</button>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="value">{stats.totalTareas}</div>
          <div className="label">Total de tareas</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.completadas}</div>
          <div className="label">Completadas</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.paraHoy}</div>
          <div className="label">Para hoy</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.efectividad}</div>
          <div className="label">Efectividad</div>
        </div>
      </div>

      <div className="tabs">
        <button 
          className={activeTab === 'misTareas' ? 'active' : ''} 
          onClick={() => setActiveTab('misTareas')}
        >
          Mis Tareas
        </button>
        <button 
          className={activeTab === 'estadisticas' ? 'active' : ''} 
          onClick={() => setActiveTab('estadisticas')}
        >
          Estadísticas
        </button>
      </div>

      <div className="task-list">
        {tareas.map(tarea => (
          <div key={tarea.id} className={`task-card priority-${tarea.prioridad}`}>
            <div className="task-header">
              <h3>{tarea.titulo}</h3>
              <span className={`tag category-${tarea.categoria}`}>{tarea.categoria}</span>
            </div>
            <p>{tarea.descripcion}</p>
            <div className="task-meta">
              <span className="due-date">{tarea.fechaVencimiento}</span>
              <div className="task-actions">
                <button onClick={() => handleTaskStatusChange(tarea.id, 'completada')}>
                  Completar
                </button>
                <button>Editar</button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}