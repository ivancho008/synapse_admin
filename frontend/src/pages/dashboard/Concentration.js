import React, { useState, useEffect } from 'react';
import api from '../../services/api';

export default function Concentration() {
  const [stats, setStats] = useState({
    tiempoSemana: '127min',
    sesionesCompletadas: 23,
    diasConsecutivos: 7,
    efectividad: '89%'
  });
  const [activeTab, setActiveTab] = useState('sesion');

  const [timer, setTimer] = useState({
    minutes: 25,
    seconds: 0,
    isActive: false
  });

  useEffect(() => {
    // Cargar estadísticas del backend
    const fetchStats = async () => {
      try {
        const response = await api.get('/concentracion/stats');
        setStats(response.data);
      } catch (error) {
        console.error('Error cargando estadísticas:', error);
      }
    };
    fetchStats();
  }, []);

  const startTimer = () => {
    // Lógica para iniciar el temporizador
  };

  const pauseTimer = () => {
    // Lógica para pausar el temporizador
  };

  const resetTimer = () => {
    // Lógica para resetear el temporizador
  };

  return (
    <div className="concentration-section">
      <div className="section-header">
        <h1>Entrenamiento de Concentración</h1>
        <p>Fortalece tu capacidad de atención con técnicas científicamente probadas</p>
      </div>

      <div className="stats-grid">
        <div className="stat-card">
          <div className="value">{stats.tiempoSemana}</div>
          <div className="label">Esta semana</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.sesionesCompletadas}</div>
          <div className="label">Sesiones completadas</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.diasConsecutivos}</div>
          <div className="label">Días consecutivos</div>
        </div>
        <div className="stat-card">
          <div className="value">{stats.efectividad}</div>
          <div className="label">Efectividad</div>
        </div>
      </div>

      <div className="tabs">
        <button 
          className={activeTab === 'sesion' ? 'active' : ''} 
          onClick={() => setActiveTab('sesion')}
        >
          Sesión Activa
        </button>
        <button 
          className={activeTab === 'progreso' ? 'active' : ''} 
          onClick={() => setActiveTab('progreso')}
        >
          Mi Progreso
        </button>
        <button 
          className={activeTab === 'historial' ? 'active' : ''} 
          onClick={() => setActiveTab('historial')}
        >
          Historial
        </button>
      </div>

      <div className="timer-section">
        <h2>Pomodoro Clásico</h2>
        <p>Mantén tu concentración durante 25 minutos</p>

        <div className="timer-display">
          <div className="time">
            {String(timer.minutes).padStart(2, '0')}:{String(timer.seconds).padStart(2, '0')}
          </div>
          <div className="timer-label">Concentración</div>
          <div className="session-count">Sesión 1</div>
        </div>

        <div className="timer-controls">
          <button onClick={resetTimer} className="reset-btn">
            Reiniciar
          </button>
          <button onClick={timer.isActive ? pauseTimer : startTimer} className="main-btn">
            {timer.isActive ? 'Pausar' : 'Iniciar'}
          </button>
        </div>

        <div className="technique-controls">
          <button className="secondary-btn">Cambiar Técnica</button>
          <button className="primary-btn">Iniciar Sesión</button>
        </div>
      </div>
    </div>
  );
}