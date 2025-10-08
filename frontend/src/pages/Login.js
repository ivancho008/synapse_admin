import React, { useState } from 'react';
import api from '../services/api';
import cfg from '../services/config';
import { saveToken, saveUsuario } from '../services/auth';
import { useNavigate } from 'react-router-dom';

export default function Login() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [err, setErr] = useState('');
  const nav = useNavigate();

  const handle = async (e) => {
    e.preventDefault();
    setErr('');
    // Validaciones front-end
    if (!email || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) {
      setErr('Por favor ingresa un correo válido');
      return;
    }
    if (!password || password.length < 6) {
      setErr('La contraseña debe tener al menos 6 caracteres');
      return;
    }
    
    try {
      const res = await api.post(cfg.paths.login, { email, password });
      const data = res.data || {};
      const token = data[cfg.tokenField] || data.access_token || data.access;
      const usuario = data[cfg.usuarioField] || data.usuario || null;

      if (!token) {
        setErr('No se encontró access_token en la respuesta');
        console.error(data);
        return;
      }

      saveToken(token);
      // set axios default header immediately to avoid race condition with interceptor
      try {
        const api = require('../services/api').default;
        api.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      } catch (err) {
        // ignore if module resolution fails in some environments
        console.warn('Could not set api default Authorization header:', err);
      }
      if (usuario) saveUsuario(usuario);
      nav('/');
    } catch (error) {
      console.error(error);
      setErr(error.response?.data?.error || error.response?.data || error.message);
    }
  };

  return (
    <div className="login-container">
      <h2>Login</h2>
      {err && <div className="error-message">{err}</div>}
      
      <form onSubmit={handle} className="login-form">
        <label>Correo</label>
        <input 
          type="email" 
          value={email} 
          onChange={(e) => setEmail(e.target.value)} 
          required 
        />
        
        <label>Contraseña</label>
        <input 
          type="password" 
          value={password} 
          onChange={(e) => setPassword(e.target.value)} 
          required 
        />
        
        <button type="submit">Iniciar sesión</button>
      </form>
    </div>
  );
}
