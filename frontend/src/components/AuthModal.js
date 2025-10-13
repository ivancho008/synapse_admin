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
  .close-btn { position:absolute; right:10px; top:10px; border:none; background:transparent; font-size:14px; cursor:pointer; color:#6b7280; width:28px; height:28px; display:inline-flex; align-items:center; justify-content:center; border-radius:6px; }

        /* Google button */
        .google-btn { display:flex; align-items:center; gap:12px; padding:10px 14px; border-radius:999px; background: linear-gradient(90deg,#2b6ef6,#1f5fe6); color:white; border:none; width:100%; font-weight:700; cursor:pointer; box-shadow: 0 6px 18px rgba(43,110,246,0.18); }
        .google-icon { width:26px; height:26px; border-radius:99px; background:white; display:flex; align-items:center; justify-content:center; padding:2px; }
        .google-icon img { width:18px; height:18px; display:block; }

        .or-sep { text-align:center; margin:12px 0; color:#9ca3af; font-size:13px; }

  .input-wrap { display:flex; align-items:center; gap:10px; border:1px solid #e6e6ef; padding:10px; border-radius:10px; background:#fff; position:relative; }
        .input-wrap + .input-wrap { margin-top:10px; }
        .input-icon { color:#9ca3af; display:flex; align-items:center; }
  .auth-input { border:none; outline:none; font-size:14px; width:100%; background:transparent; padding-right:36px; }

  /* Eye toggle button inside input-wrap */
  .input-wrap > button[type="button"] { position: absolute; right: 8px; top: 50%; transform: translateY(-50%); background: transparent; border: none; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; width:28px; height:28px; }
  .input-wrap > button[type="button"] svg { color: #6b7280; }

  /* medium-light gray button for auth actions */
  .submit-btn { margin-top:18px; width:100%; padding:12px 14px; border-radius:12px; border:1px solid #d1d5db; background: linear-gradient(90deg,#eef0f2,#d1d5db); color:#374151; font-weight:800; cursor:pointer; box-shadow: 0 6px 18px rgba(2,6,23,0.04); font-size:15px; }
  /* hover: medium-light gray (force with important to override other styles) */
  .submit-btn:hover { background: linear-gradient(90deg,#e6e9ec,#cfcfd3) !important; color: #374151 !important; }

        .auth-footer { text-align:center; margin-top:12px; font-size:13px; color:#6b7280; }
  /* medium-light gray link */
  .switch-link { background:transparent !important; border:none !important; color:#6b7280 !important; font-weight:800; cursor:pointer; margin-top:14px; display:inline-block; font-size:14px; padding:6px 10px; border-radius:8px; }
  /* Hover: show medium-light gray pill */
  .switch-link:hover { background: linear-gradient(90deg,#eef0f2,#d1d5db) !important; color:#374151 !important; text-decoration:none; }

      `}</style>
    </div>
  );
}
