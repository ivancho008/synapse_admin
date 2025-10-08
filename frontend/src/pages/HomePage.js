import React, { useEffect, useState } from 'react';
import { Clock, Leaf, CheckCircle, Star, Users, User, Target, TrendingUp } from 'lucide-react';
import Footer from '../components/Footer';
import Navbar from '../components/Navbar';
import api from '../services/api';

export default function HomePage({ user, onAuthClick }) {
  const [backendUp, setBackendUp] = useState(null);
  const [stats, setStats] = useState(null);
  const [loadingStats, setLoadingStats] = useState(false);
  const [error, setError] = useState('');

  useEffect(() => {
    let mounted = true;

    async function checkBackend() {
      try {
        const res = await api.get('/home');
        if (!mounted) return;
        setBackendUp(true);
        setError('');
      } catch (e) {
        console.error('Backend /home check failed', e);
        if (!mounted) return;
        setBackendUp(false);
        setError('No se pudo conectar con el backend');
      }
    }

    async function loadStats() {
      setLoadingStats(true);
      try {
        const r = await api.get('/tarea/estadisticas');
        if (!mounted) return;
        setStats(r.data || null);
      } catch (e) {
        console.info('No stats endpoint or failed to fetch stats', e.message);
        if (!mounted) return;
        setStats(null);
      } finally {
        if (mounted) setLoadingStats(false);
      }
    }

    checkBackend();
    loadStats();

    const interval = setInterval(checkBackend, 30000);
    return () => { mounted = false; clearInterval(interval); };
  }, []);

  // Lista de técnicas disponibles
  const tecnicas = [
    { id: 1, nombre: 'Pomodoro', descripcion: 'Mejora tu productividad trabajando en bloques de tiempo con pausas estratégicas.', ruta: '/pomodoro', Icon: Clock, color: '#667eea' },
    { id: 2, nombre: 'Meditación', descripcion: 'Reduce el estrés y aumenta tu claridad mental con prácticas guiadas de mindfulness.', ruta: '/meditacion', Icon: Leaf, color: '#764ba2' },
    { id: 3, nombre: 'Tareas', descripcion: 'Organiza y gestiona tus pendientes fácilmente.', ruta: '/tareas', Icon: CheckCircle, color: '#22c55e' },
    { id: 4, nombre: 'Recompensas', descripcion: 'Gana logros y puntos por tus hábitos.', ruta: '/recompensas', Icon: Star, color: '#eab308' },
    { id: 5, nombre: 'Sesiones Grupales', descripcion: 'Conéctate con otros usuarios en tiempo real.', ruta: '/sesion-grupal', Icon: Users, color: '#3b82f6' },
    { id: 6, nombre: 'Perfil', descripcion: 'Configura y revisa tu progreso personal.', ruta: '/perfil', Icon: User, color: '#8b5cf6' }
  ];

  // Manejo de autenticación
  const handleAuth = (mode) => { if (onAuthClick) onAuthClick(mode); };

  // Manejo de navegación a técnicas
  const handleTecnicaClick = (ruta) => { window.location.href = ruta; };

  return (
    <>
      <Navbar user={user} onAuthClick={onAuthClick} />
      <main className="main-with-sidebar">
        <div className="content-frame">
          <div className="homepage-root">
      <style>{`
        @keyframes float { 0%, 100% { transform: translateY(0px); } 50% { transform: translateY(-20px); } }
        @keyframes pulse { 0%, 100% { opacity: 1; transform: scale(1); } 50% { opacity: 0.7; transform: scale(1.05); } }
        @keyframes gradientMove { 0% { background-position: 0% 50%; } 50% { background-position: 100% 50%; } 100% { background-position: 0% 50%; } }
        .animate-float { animation: float 3s ease-in-out infinite; }
        .animate-pulse { animation: pulse 2s ease-in-out infinite; }
        * { margin: 0; padding: 0; box-sizing: border-box; }
        .homepage-root { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif; overflow-x: hidden; }
        .status-badge { display:inline-block; padding:6px 10px; border-radius:9999px; font-weight:600; font-size:0.85rem; }
      `}</style>

      <section className="homepage-hero-fullbleed hero-section">
        <div className="hero-inner">
          <div className="hero-grid">
            <div className="hero-text" style={{ color: 'white' }}>
              <h1>Potencia tu <span style={{ color: '#ffd700', position: 'relative', display: 'inline-block' }}>Mente</span></h1>
              <p>Entrena tu concentración, medita con propósito y transforma tu productividad con técnicas científicamente probadas.</p>
              <div style={{ marginTop: '1rem', marginBottom: '1rem' }}>
                {backendUp === null ? (
                  <span className="status-badge" style={{ background: '#ffe58a', color: '#663c00' }}>Comprobando backend...</span>
                ) : backendUp ? (
                  <span className="status-badge" style={{ background: '#d1fae5', color: '#065f46' }}>Backend conectado</span>
                ) : (
                  <span className="status-badge" style={{ background: '#fecaca', color: '#7f1d1d' }}>Backend desconectado</span>
                )}
              </div>

              <div className="hero-ctas">
                <button className="btn-hero primary" onClick={() => handleAuth('register')}>Registrarse</button>
                <button className="btn-hero ghost" onClick={() => handleAuth('login')}>Iniciar Sesión</button>
              </div>
            </div>

            <div className="hero-visual animate-float">
              <div className="pulse animate-pulse"></div>
              <div className="ring"></div>
              <div className="dot"></div>
            </div>
          </div>
        </div>
      </section>

      <section style={{ padding: '6rem 0', background: '#f8fafc' }}>
        <div className="content-inner">
          <div style={{ textAlign: 'center', marginBottom: '4rem' }}>
            <h2 style={{ fontSize: 'clamp(1.875rem, 4vw, 2.25rem)', fontWeight: '700', marginBottom: '1rem', color: '#1f2937' }}>Características que <span style={{ color: '#667eea' }}>Transforman</span></h2>
            <p style={{ fontSize: 'clamp(1rem, 2vw, 1.25rem)', color: '#6b7280', maxWidth: '42rem', margin: '0 auto' }}>Todo lo que necesitas para entrenar tu mente más fuerte y productiva.</p>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
            <div className="feature-card" style={{ textAlign: 'center', transition: 'all 0.3s ease' }}>
              <div style={{ width: '5rem', height: '5rem', margin: '0 auto 2rem', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}>
                <Target size={32} color="white" />
              </div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>Entrenamiento de Concentración</h3>
              <p style={{ color: '#6b7280', lineHeight: '1.6' }}>Ejercicios personalizados para mejorar tu enfoque mental.</p>
            </div>
            <div className="feature-card" style={{ textAlign: 'center', transition: 'all 0.3s ease' }}>
              <div style={{ width: '5rem', height: '5rem', margin: '0 auto 2rem', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' }}>
                <Leaf size={32} color="white" />
              </div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>Meditación Inteligente</h3>
              <p style={{ color: '#6b7280', lineHeight: '1.6' }}>Sesiones guiadas con biofeedback y adaptación en tiempo real.</p>
            </div>
            <div className="feature-card" style={{ textAlign: 'center', transition: 'all 0.3s ease' }}>
              <div style={{ width: '5rem', height: '5rem', margin: '0 auto 2rem', borderRadius: '50%', display: 'flex', alignItems: 'center', justifyContent: 'center', background: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' }}>
                <TrendingUp size={32} color="white" />
              </div>
              <h3 style={{ fontSize: '1.25rem', fontWeight: '600', marginBottom: '1rem', color: '#1f2937' }}>Análisis Avanzado</h3>
              <p style={{ color: '#6b7280', lineHeight: '1.6' }}>Reportes detallados para maximizar tu desarrollo.</p>
            </div>
          </div>
        </div>
      </section>

      <section style={{ padding: '4rem 1rem', background: 'white' }}>
        <div className="content-inner">
          <h2 style={{ fontSize: 'clamp(1.875rem, 4vw, 2.25rem)', fontWeight: '700', marginBottom: '3rem', color: '#1f2937', textAlign: 'center' }}>Técnicas Disponibles</h2>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(280px, 1fr))', gap: '2rem' }}>
            {tecnicas.map((tecnica) => {
              const { Icon } = tecnica;
              return (
                <div key={tecnica.id} style={{ background: 'white', padding: '2rem', borderRadius: '0.5rem', boxShadow: '0 1px 3px rgba(0,0,0,0.1)', display: 'flex', flexDirection: 'column', alignItems: 'center', transition: 'all 0.3s ease' }}>
                  <div style={{ marginBottom: '1rem' }}><Icon size={40} color={tecnica.color} /></div>
                  <h3 style={{ fontSize: '1.25rem', fontWeight: '600', marginBottom: '0.5rem', color: '#1f2937' }}>{tecnica.nombre}</h3>
                  <p style={{ color: '#6b7280', marginBottom: '1rem', textAlign: 'center', lineHeight: '1.5', flexGrow: 1 }}>{tecnica.descripcion}</p>
                  <button onClick={() => handleTecnicaClick(tecnica.ruta)} style={{ background: '#3b82f6', color: 'white', fontWeight: '600', padding: '0.5rem 1.5rem', borderRadius: '9999px', border: 'none', cursor: 'pointer', transition: 'all 0.3s ease' }} onMouseOver={(e) => { e.currentTarget.style.background = '#2563eb'; e.currentTarget.style.transform = 'scale(1.05)'; }} onMouseOut={(e) => { e.currentTarget.style.background = '#3b82f6'; e.currentTarget.style.transform = 'scale(1)'; }}>Ir a {tecnica.nombre}</button>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      <section style={{ padding: '6rem 0', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', color: 'white', textAlign: 'center' }}>
        <div className="content-inner">
          <h2 style={{ fontSize: 'clamp(1.875rem, 4vw, 2.25rem)', fontWeight: '700', marginBottom: '3rem' }}>Resultados que <span style={{ color: '#ffd700' }}>Inspiran</span></h2>

          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))', gap: '2rem' }}>
            <div>
              <h3 style={{ fontSize: 'clamp(2.5rem, 5vw, 3rem)', fontWeight: '700', color: '#ffd700', marginBottom: '0.5rem' }}>+127%</h3>
              <p style={{ fontSize: 'clamp(0.875rem, 2vw, 1rem)', opacity: 0.9 }}>Mejora en concentración</p>
            </div>
            <div>
              <h3 style={{ fontSize: 'clamp(2.5rem, 5vw, 3rem)', fontWeight: '700', color: '#ffd700', marginBottom: '0.5rem' }}>89%</h3>
              <p style={{ fontSize: 'clamp(0.875rem, 2vw, 1rem)', opacity: 0.9 }}>Reducción del estrés</p>
            </div>
            <div>
              <h3 style={{ fontSize: 'clamp(2.5rem, 5vw, 3rem)', fontWeight: '700', color: '#ffd700', marginBottom: '0.5rem' }}>15k+</h3>
              <p style={{ fontSize: 'clamp(0.875rem, 2vw, 1rem)', opacity: 0.9 }}>Usuarios activos</p>
            </div>
            <div>
              <h3 style={{ fontSize: 'clamp(2.5rem, 5vw, 3rem)', fontWeight: '700', color: '#ffd700', marginBottom: '0.5rem' }}>4.9 ★</h3>
              <p style={{ fontSize: 'clamp(0.875rem, 2vw, 1rem)', opacity: 0.9 }}>Valoración promedio</p>
            </div>
          </div>

          <div style={{ marginTop: '2rem' }}>
            {loadingStats ? (
              <div style={{ color: 'white' }}>Cargando estadísticas...</div>
            ) : stats ? (
              <div style={{ color: 'white' }}>
                <strong>Estadísticas:</strong>
                <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(160px, 1fr))', gap: '0.75rem', marginTop: '1rem' }}>
                  {typeof stats === 'object' && !Array.isArray(stats) ? (
                    Object.entries(stats).map(([k, v]) => (
                      <div key={k} style={{ background: 'rgba(255,255,255,0.08)', padding: '0.75rem 1rem', borderRadius: '0.5rem' }}>
                        <div style={{ fontSize: '0.85rem', opacity: 0.9 }}>{k}</div>
                        <div style={{ fontSize: '1.25rem', fontWeight: 700 }}>{String(v)}</div>
                      </div>
                    ))
                  ) : (
                    <pre style={{ whiteSpace: 'pre-wrap', margin: 0 }}>{JSON.stringify(stats, null, 2)}</pre>
                  )}
                </div>
              </div>
            ) : (
              <div style={{ color: 'white' }}>Sin estadísticas disponibles</div>
            )}
          </div>
        </div>
      </section>

      <section style={{ padding: '6rem 0', background: '#1a202c', color: 'white', textAlign: 'center' }}>
        <div style={{ maxWidth: '48rem', margin: '0 auto', padding: '0 1.5rem' }}>
          <h2 style={{ fontSize: 'clamp(1.875rem, 4vw, 2.25rem)', fontWeight: '700', marginBottom: '1.5rem' }}>¿Listo para <span style={{ color: '#ffd700' }}>Transformar tu Mente?</span></h2>
          <p style={{ fontSize: 'clamp(1rem, 2vw, 1.25rem)', lineHeight: '1.6', marginBottom: '3rem', opacity: 0.9 }}>Únete a miles de personas entrenando su mente para alcanzar su máximo potencial.</p>
          <button onClick={() => handleAuth('register')} style={{ padding: '1rem 2rem', border: 'none', background: 'linear-gradient(135deg, #ff6b6b 0%, #ff8e8e 100%)', color: 'white', borderRadius: '9999px', fontWeight: '600', cursor: 'pointer', fontSize: '1rem', boxShadow: '0 10px 25px rgba(255,107,107,0.3)', transition: 'all 0.3s ease' }} onMouseOver={(e) => { e.currentTarget.style.transform = 'scale(1.05)'; e.currentTarget.style.boxShadow = '0 15px 35px rgba(255, 107, 107, 0.4)'; }} onMouseOut={(e) => { e.currentTarget.style.transform = 'scale(1)'; e.currentTarget.style.boxShadow = '0 10px 25px rgba(255, 107, 107, 0.3)'; }}>Comenzar Ahora</button>
        </div>
      </section>

          <Footer />
          </div>
        </div>
      </main>
    </>
  );
}
