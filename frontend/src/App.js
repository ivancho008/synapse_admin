import React, { useState } from 'react';
import { Routes, Route } from 'react-router-dom';
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import HomePage from './pages/HomePage';
import PrivateRoute from './components/PrivateRoute'; 
import AuthModal from './components/AuthModal';
import Navbar from './components/Navbar';


export default function App(){
  const [authOpen, setAuthOpen] = useState(false);
  const [authMode, setAuthMode] = useState('login');

  const openAuth = (mode = 'login') => { setAuthMode(mode); setAuthOpen(true); };
  const closeAuth = () => setAuthOpen(false);

  return (
    <>
      <Navbar onAuthClick={openAuth} />
      <AuthModal open={authOpen} mode={authMode} onClose={closeAuth} />

      <Routes>
        <Route path="/login" element={<div className="container"><Login/></div>} />
        <Route path="/register" element={<div className="container"><Register/></div>} />
        <Route path="/dashboard" element={<div className="container"><PrivateRoute><Dashboard/></PrivateRoute></div>} />
        {/* HomePage should render edge-to-edge (full width to the right of the sidebar) */}
        <Route path="/" element={<div className="container container-full"><HomePage onAuthClick={openAuth} /></div>} />
      </Routes>
    </>
  );
}
