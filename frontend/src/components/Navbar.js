import React, { useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { Home, Target, CheckCircle, User, LogIn, UserPlus } from "lucide-react";
import isotipo from "../static/IMG/isotipo.png";

export default function Navbar({ user, onAuthClick, onLogout }) {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const [expanded, setExpanded] = useState(false); // control hover-expanded state
  const location = useLocation();

  const navItems = [
    { path: '/', label: 'Home', icon: <Home size={18} /> },
    { path: '/pomodoro', label: 'Pomodoro', icon: <Target size={18} /> },
    { path: '/meditacion', label: 'Meditación', icon: <CheckCircle size={18} />, requiresAuth: true },
    { path: '/sesion-grupal', label: 'Sesión Grupal', icon: <CheckCircle size={18} />, requiresAuth: true },
    { path: '/perfil', label: 'Perfil', icon: <User size={18} />, requiresAuth: true },
  ];

  return (
    <>
      <aside
        className={`sidebar ${isMenuOpen ? 'open' : ''} ${expanded ? 'expanded' : 'collapsed'}`}
        aria-label="Main navigation"
        onMouseEnter={() => setExpanded(true)}
        onMouseLeave={() => setExpanded(false)}
      >
        <div className="sidebar-top">
          <Link to="/" className="nav-logo">
            <img src={isotipo} alt="Logo" className="logo-img" />
            <span className="logo-text">Synapse</span>
          </Link>
        </div>

        <nav>
          <ul className="sidebar-menu">
            {navItems.map(item => {
              const isActive = location.pathname === item.path;
              return (
                <li key={item.path}>
                  <Link to={item.path} className={`sidebar-link ${isActive ? 'active' : ''}`} aria-current={isActive ? 'page' : undefined}>
                    <span className="link-icon">{item.icon}</span>
                    <span className="link-label">{item.label}</span>
                  </Link>
                </li>
              );
            })}
          </ul>
        </nav>

        <div className="sidebar-bottom">
          {!user ? (
            <>
              <button onClick={() => onAuthClick('login')} className="btn-login">
                <LogIn size={16} className="btn-icon" />
                <span className="btn-label">Iniciar Sesión</span>
              </button>
              <button onClick={() => onAuthClick('register')} className="btn-register">
                <UserPlus size={16} className="btn-icon" />
                <span className="btn-label">Registrarse</span>
              </button>
            </>
          ) : (
            <>
              <Link to="/perfil" className="sidebar-link"><User size={18} /><span className="link-label">Mi Cuenta</span></Link>
              <button onClick={onLogout} className="btn-register">
                <User size={16} className="btn-icon" />
                <span className="btn-label">Salir</span>
              </button>
            </>
          )}
        </div>
      </aside>

      <style>{`
        .sidebar {
          position: fixed;
          left: 0;
          top: 0;
          bottom: 0;
          width: 64px; /* collapsed width */
          background: #d1d5db; /* gray background as requested */
          backdrop-filter: blur(4px);
          border-right: 1px solid rgba(0,0,0,0.06);
          border-bottom: none !important;
          box-shadow: none !important;
          padding: 1rem 0.6rem;
          display: flex;
          flex-direction: column;
          justify-content: space-between;
          gap: 1rem;
          z-index: 1000;
          transition: width 200ms ease, background 200ms ease;
          overflow: visible;
        }

        .sidebar.expanded { width: 220px; padding-left: 1rem; padding-right: 1rem; }
  .sidebar .nav-logo { display:flex; align-items:center; gap:0.65rem; text-decoration:none; }
  .sidebar .logo-img { width:36px; height:36px; object-fit:cover; border-radius:8px; }
  .sidebar .logo-text { font-weight:800; color: #111827; font-size:0.95rem; }
  /* hide logo text when collapsed */
  .sidebar.collapsed .logo-text { display: none; }

  .sidebar-menu { list-style:none; padding:0; margin: 0.75rem 0; display:flex; flex-direction:column; gap:0.5rem; }
  .sidebar-link { display:flex; align-items:center; gap:0.75rem; color: #111827; text-decoration:none; padding:0.5rem 0.6rem; border-radius:10px; font-weight:600; transition: all 0.18s ease; outline: none; }
  .sidebar-link .link-icon { display:inline-flex; width:28px; height:28px; align-items:center; justify-content:center; color: #111827; }
  .sidebar-link .link-label { color: #111827; }
  /* Hide labels when collapsed */
  .sidebar.collapsed .link-label { display: none; }
  .sidebar.expanded .link-label { display: inline-block; }
  .sidebar-link:hover, .sidebar-link:focus, .sidebar-link:active { background: rgba(0,0,0,0.04); color:#111827; transform: none; outline: none; }
  .sidebar-link.active { background: transparent; color: #ffffff; }
  .sidebar-link.active { background: rgba(0,0,0,0.06); }
  .sidebar-link.active .link-icon { color: #111827; }

  .sidebar-bottom { display:flex; flex-direction:column; gap:0.5rem; }
  .btn-login { background:transparent; border:1px solid transparent; color:#111827; padding:0.5rem; text-align:left; cursor:pointer; border-radius:8px; display:flex; align-items:center; gap:0.5rem; }
  .btn-login:hover { background: rgba(0,0,0,0.04); }
  .btn-register { background: linear-gradient(90deg,#7c3aed,#667eea); color:white; border:none; padding:0.55rem 0.9rem; border-radius:999px; cursor:pointer; box-shadow: 0 6px 18px rgba(99,102,241,0.12); display:flex; align-items:center; gap:0.5rem; }
  .btn-icon { color: #111827; }
  .btn-label { display: inline-block; }
  /* hide labels when collapsed */
  .sidebar.collapsed .btn-label { display: none; }

  /* Keep the bottom area visually pinned on tall sidebars */
  .sidebar-bottom { margin-top: auto; }

        /* Responsive: collapse sidebar to top bar on small screens */
        @media (max-width: 900px) {
          .sidebar { position: fixed; width: 100%; height: 70px; bottom: auto; left: 0; right:0; display:flex; flex-direction:row; align-items:center; padding:0.5rem 1rem; }
          .sidebar-menu { flex-direction:row; gap:1rem; margin:0; }
          .sidebar-bottom { flex-direction:row; gap:0.5rem; margin-left:auto; }
          .sidebar .logo-text { display:none; }
          .sidebar .link-label { display:none; }
        }
      `}</style>
    </>
  );
}
