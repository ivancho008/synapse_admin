import React from 'react';
import Login from '../pages/Login';
import Register from '../pages/Register';

export default function AuthModal({ open, mode, onClose }) {
  if (!open) return null;

  const content = mode === 'register' ? <Register /> : <Login />;

  return (
    <div className="auth-modal-overlay" role="dialog" aria-modal="true">
      <div className="auth-modal">
        <button className="auth-modal-close" onClick={onClose} aria-label="Cerrar">×</button>
        <div className="auth-modal-content">
          {content}
        </div>
      </div>
    </div>
  );
}
