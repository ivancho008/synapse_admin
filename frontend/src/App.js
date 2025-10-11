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
  };

  return (
    <>
      <div className="app-debug-banner">APP RENDER OK</div>
      <Navbar onAuthClick={openAuth} onLogout={handleLogout} />
      <AuthModal open={authOpen} mode={authMode} onClose={closeAuth} onAuthSuccess={onAuthSuccess} openAuth={openAuth} />

      <Routes>
        <Route path="/login" element={<div className="container"><PublicRoute><Navigate to="/" replace /></PublicRoute></div>} />
        <Route path="/register" element={<div className="container"><PublicRoute><Navigate to="/" replace /></PublicRoute></div>} />
        <Route path="/dashboard" element={<div className="container"><PrivateRoute><Dashboard/></PrivateRoute></div>} />
        <Route path="/" element={<div className="container container-full"><PublicRoute><HomePage onAuthClick={openAuth} /></PublicRoute></div>} />
      </Routes>
      <Footer />
    </>
  );
}
