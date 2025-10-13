import React from 'react';
import { getUsuario } from '../../services/auth';

export default function Overview() {
  const usuario = getUsuario();
  const stats = {
    concentracion: {
      hoy: '+12%',
      valor: '45min',
      label: 'Concentración hoy'
    },
    sesiones: {
      valor: '23',
      label: 'Sesiones completadas'
    },
    tareas: {
      valor: '18',
      label: 'Tareas completadas'
    },
    practica: {
      valor: '7 días',
      label: 'Práctica continua'
    }
  };

  return (
    <div className="overview-section">
      <div className="welcome-header">
        <h1>¡Bienvenid@ de vuelta, {usuario?.nombre_completo || usuario?.Username}!</h1>
        <p>Aquí tienes un resumen de tu progreso y actividades recientes.</p>
      </div>

      <div className="stats-grid">
        {Object.entries(stats).map(([key, stat]) => (
          <div key={key} className="stat-card">
            {stat.hoy && <div className="trend">{stat.hoy}</div>}
            <div className="value">{stat.valor}</div>
            <div className="label">{stat.label}</div>
          </div>
        ))}
      </div>

      <div className="charts-section">
        <div className="progress-chart">
          <h3>Progreso Semanal</h3>
          {/* Aquí irá el componente del gráfico */}
        </div>
        <div className="distribution-chart">
          <h3>Distribución de Actividades</h3>
          {/* Aquí irá el componente del gráfico circular */}
        </div>
      </div>

      <div className="recent-sessions">
        <div className="section-header">
          <h3>Sesiones Recientes</h3>
          <button className="link-button">Ver todas</button>
        </div>
        {/* Lista de sesiones recientes */}
      </div>

      <div className="monthly-goals">
        <div className="section-header">
          <h3>Objetivos del Mes</h3>
          <button className="link-button">Editar</button>
        </div>
        {/* Barras de progreso de objetivos */}
      </div>
    </div>
  );
}