import React from 'react';

export default function Footer() {
  return (
    <footer className="app-footer">
      <div>© {new Date().getFullYear()} CRUD Tareas. Todos los derechos reservados.</div>
    </footer>
  );
}
