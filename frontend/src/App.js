import React, { useState } from 'react';
import { Routes, Route, useNavigate, Navigate } from 'react-router-dom';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import HomePage from './pages/HomePage';
import PrivateRoute from './components/PrivateRoute'; 
import PublicRoute from './components/PublicRoute';
import AuthModal from './components/AuthModal';
import Navbar from './components/Navbar';
import Footer from './components/Footer';
import { logout as doLogout } from './services/auth';


export default function App(){
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const nav = useNavigate();

  const openAuth = (mode = 'login') => { setAuthMode(mode); setAuthOpen(true); };
  const closeAuth = () => setAuthOpen(false);

  const handleLogout = () => {
    // ensure modal closed and then clear storage + redirect via auth service
    setAuthOpen(false);
    try { doLogout(); } catch (e) { window.location.href = '/'; }
  };

  const onAuthSuccess = (fromMode) => {
    // If user just registered, switch modal to login so they can enter credentials
    if (fromMode === 'register') {
      setAuthMode('login');
      setAuthOpen(true);
      return;
    }
  // otherwise, close modal (login success)
  setAuthOpen(false);
  // navigate to dashboard after successful login, replacing history so Back won't return to Home
  try { nav('/dashboard', { replace: true }); } catch (e) { /* ignore if navigation not available */ }
  };

  return (
    <>
      <div className="app-debug-banner">APP RENDER OK</div>
  <Navbar onAuthClick={openAuth} onLogout={handleLogout} />
  <AuthModal open={authOpen} mode={authMode} onClose={closeAuth} onAuthSuccess={onAuthSuccess} openAuth={openAuth} />

      <Routes>
  {/* Prevent standalone login/register pages — always show Home and use modal for auth */}
  <Route path="/login" element={<div className="container"><PublicRoute><Navigate to="/" replace /></PublicRoute></div>} />
  <Route path="/register" element={<div className="container"><PublicRoute><Navigate to="/" replace /></PublicRoute></div>} />
        <Route path="/dashboard" element={<div className="container"><PrivateRoute><Dashboard/></PrivateRoute></div>} />
        {/* HomePage should render edge-to-edge (full width to the right of the sidebar) */}
  <Route path="/" element={<div className="container container-full"><PublicRoute><HomePage onAuthClick={openAuth} /></PublicRoute></div>} />
      </Routes>
      {/* Footer global: full-bleed background across the viewport */}
      <Footer />
    </>
  );
}
