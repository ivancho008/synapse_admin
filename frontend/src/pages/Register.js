import React, { useState } from 'react';
import api from '../services/api';
import cfg from '../services/config';
import { useNavigate } from 'react-router-dom';

export default function Register() {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [err, setErr] = useState('');
  const nav = useNavigate();

  const handle = async (e) => {
    e.preventDefault();
    setErr('');
    
    try {
      await api.post(cfg.paths.register, { name, email, password });
      nav('/login');
    } catch (error) {
      console.error(error);
      setErr(error.response?.data?.error || error.response?.data || error.message);
    }
  };

  return (
    <div>
      <h2>Register</h2>
      {err && <div style={{ color: 'crimson' }}>{err}</div>}
      
      <form onSubmit={handle}>
        <label>Nombre</label>
        <input 
          type="text" 
          value={name} 
          onChange={(e) => setName(e.target.value)} 
          required 
        />
        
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
        
        <button type="submit">Registrar</button>
      </form>
    </div>
  );
}
