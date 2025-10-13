import React, { useState, useEffect } from 'react';
import api from '../../services/api';

export default function Meditation() {
  const [stats, setStats] = useState({
    sesionesCompletadas: 2,
    minutosTotales: 33,
    diasConsecutivos: 7,
    nivelCalma: '92%'
  });

  const [activeTab, setActiveTab] = useState('biblioteca');

  const meditaciones = [
    {
      id: 1,
      titulo: 'Respiración Consciente',
      descripcion: 'Una práctica básica para centrarte en tu respiración y calmar tu mente.',
      duracion: '10 min',
      categoria: 'Respiración',
      etiquetas: ['Principiante', 'Mindfulness']
    },
    {
      id: 2,
      titulo: 'Mindfulness Matutino',
      descripcion: 'Comienza tu día con una práctica de atención plena.',
      duracion: '15 min',
      categoria: 'Mindfulness',
      etiquetas: ['Guiada', 'Mañana']
    },
    {
      id: 3,
      titulo: 'Meditación para el Estrés',
      descripcion: 'Libera las tensiones acumuladas del día con esta práctica guiada.',
      duracion: '20 min',
      categoria: 'Estrés',
      etiquetas: ['Guiada', 'Relajación']
    }
  ];

  useEffect(() => {
    // Cargar estadísticas del backend
    const fetchStats = async () => {
      try {
        const response = await api.get('/meditacion/stats');
        setStats(response.data);
      } catch (error) {
        console.error('Error cargando estadísticas:', error);
      }
    };
    fetchStats();
  }, []);

  return (
    <div className="meditation-section">
      <div className="section-header">
        <h1>Meditación y Mindfulness</h1>
        <p>Encuentra la paz interior con nuestras prácticas de meditación guiada</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="value">{stats.sesionesCompletadas}</div>
          <div className="label">Sesiones completadas</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.minutosTotales}</div>
          <div className="label">Minutos totales</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.diasConsecutivos}</div>
          <div className="label">Días consecutivos</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.nivelCalma}</div>
          <div className="label">Nivel de calma</div>
        </div>
      </div>

      <div className="tabs">
        <button 
          className={activeTab === 'biblioteca' ? 'active' : ''} 
          onClick={() => setActiveTab('biblioteca')}
        >
          Biblioteca
        </button>
        <button 
          className={activeTab === 'progreso' ? 'active' : ''} 
          onClick={() => setActiveTab('progreso')}
        >
          Mi Progreso
        </button>
      </div>

      <div className="meditation-grid">
        {meditaciones.map(meditacion => (
          <div key={meditacion.id} className="meditation-card">
            <h3>{meditacion.titulo}</h3>
            <p>{meditacion.descripcion}</p>
            <div className="meditation-meta">
              <span className="duration">{meditacion.duracion}</span>
              <div className="tags">
                {meditacion.etiquetas.map(tag => (
                  <span key={tag} className="tag">{tag}</span>
                ))}
              </div>
            </div>
            <button className="start-btn">Iniciar</button>
          </div>
        ))}
      </div>
    </div>
  );
}