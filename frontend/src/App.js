import React, { useState } from 'react';
import { Routes, Route, useNavigate, Navigate, useLocation } from 'react-router-dom';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import HomePage from './pages/HomePage';
import PrivateRoute from './components/PrivateRoute'; 
import PublicRoute from './components/PublicRoute';
import AuthModal from './components/AuthModal';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import Topbar from './components/Topbar';
import { logout as doLogout, getUsuario } from './services/auth';


export default function App(){
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [usuario, setUsuario] = useState(getUsuario());
  const nav = useNavigate();
  const location = useLocation();

  const openAuth = (mode = 'login') => { setAuthMode(mode); setAuthOpen(true); };
  const closeAuth = () => setAuthOpen(false);

  const handleLogout = () => {
    setAuthOpen(false);
    try { doLogout(); } catch (e) { window.location.href = '/'; }
  };

  const onAuthSuccess = (fromMode) => {
    if (fromMode === 'register') {
      setAuthMode('login');
      setAuthOpen(true);
      return;
    }
    setAuthOpen(false);
    try { nav('/dashboard', { replace: true }); } catch (e) { /* ignore */ }
    // Refresh local user state after successful auth
    try { setUsuario(getUsuario()); } catch (e) { /* ignore */ }
  };

  return (
    <>
  <div className="app-debug-banner">APP RENDER OK</div>
  {/* Oculta la barra superior en la ruta raíz (Home) si el usuario lo desea */}
  {location.pathname !== '/' && (
    <Topbar user={usuario} onAuthClick={openAuth} onLogout={() => { doLogout(); setUsuario(null); handleLogout(); }} />
  )}
  <Navbar onAuthClick={openAuth} onLogout={() => { doLogout(); setUsuario(null); handleLogout(); }} />
  <AuthModal open={authOpen} mode={authMode} onClose={closeAuth} onAuthSuccess={onAuthSuccess} openAuth={openAuth} />

      <Routes>
        <Route path="/login" element={<div className="container"><PublicRoute><Navigate to="/" replace /></PublicRoute></div>} />
        <Route path="/register" element={<div className="container"><PublicRoute><Navigate to="/" replace /></PublicRoute></div>} />
  <Route path="/dashboard" element={<div className="container"><PrivateRoute><Dashboard/></PrivateRoute></div>} />
  <Route path="/" element={<div className="container container-full"><PublicRoute><HomePage user={usuario} onAuthClick={openAuth} /></PublicRoute></div>} />
      </Routes>
      <Footer />
    </>
  );
}
