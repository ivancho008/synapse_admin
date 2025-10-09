import React from 'react';
import Login from '../pages/Login';
import Register from '../pages/Register';

export default function AuthModal({ open, mode, onClose, onAuthSuccess, openAuth }) {
  if (!open) return null;

  const handleSwitch = (nextMode) => {
    if (openAuth) openAuth(nextMode);
  };

  const content = mode === 'register'
    ? <Register onSuccess={() => onAuthSuccess && onAuthSuccess('register')} onSwitchMode={() => handleSwitch('login')} />
    : <Login onSuccess={() => onAuthSuccess && onAuthSuccess('login')} onSwitchMode={() => handleSwitch('register')} />;

  return (
    <div className="auth-modal-overlay" role="dialog" aria-modal="true">
      <div className="auth-card">
        <button className="close-btn" onClick={onClose} aria-label="Cerrar">×</button>
        <div className="auth-card-content">
          {content}
        </div>
      </div>

      <style>{`
        .auth-modal-overlay{ position:fixed; inset:0; display:flex; align-items:center; justify-content:center; z-index:2000; background: rgba(7,10,25,0.45); padding:20px; }
        .auth-card { width: 392px; background: linear-gradient(180deg, rgba(255,255,255,0.98), #fff); border-radius: 14px; padding: 22px; box-shadow: 0 12px 40px rgba(8,15,40,0.35); position: relative; transform: translateY(0); animation: popIn 220ms ease; }
        @keyframes popIn { from { transform: translateY(8px); opacity: 0 } to { transform: translateY(0); opacity: 1 } }
        .close-btn { position:absolute; right:12px; top:12px; border:none; background:transparent; font-size:18px; cursor:pointer; color:#6b7280; }

        /* Google button */
        .google-btn { display:flex; align-items:center; gap:12px; padding:10px 14px; border-radius:999px; background: linear-gradient(90deg,#2b6ef6,#1f5fe6); color:white; border:none; width:100%; font-weight:700; cursor:pointer; box-shadow: 0 6px 18px rgba(43,110,246,0.18); }
        .google-icon { width:26px; height:26px; border-radius:99px; background:white; display:flex; align-items:center; justify-content:center; padding:2px; }
        .google-icon img { width:18px; height:18px; display:block; }

        .or-sep { text-align:center; margin:12px 0; color:#9ca3af; font-size:13px; }

        .input-wrap { display:flex; align-items:center; gap:10px; border:1px solid #e6e6ef; padding:10px; border-radius:10px; background:#fff; }
        .input-wrap + .input-wrap { margin-top:10px; }
        .input-icon { color:#9ca3af; display:flex; align-items:center; }
        .auth-input { border:none; outline:none; font-size:14px; width:100%; background:transparent; }

        .submit-btn { margin-top:12px; width:100%; padding:10px 12px; border-radius:10px; border:none; background: linear-gradient(90deg,#7c3aed,#667eea); color:white; font-weight:800; cursor:pointer; box-shadow: 0 8px 24px rgba(102,126,234,0.18); }

        .auth-footer { text-align:center; margin-top:12px; font-size:13px; color:#6b7280; }
        .switch-link { background:transparent; border:none; color:#6d28d9; font-weight:700; cursor:pointer; }

      `}</style>
    </div>
  );
}
