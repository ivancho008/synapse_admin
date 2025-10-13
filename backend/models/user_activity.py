from ..extensions import db
from datetime import datetime

class UserActivity(db.Model):
    __tablename__ = 'user_activity'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('usuario.id_usuario'), nullable=False)
    action_type = db.Column(db.String(50), nullable=False)  # login, register, update, password_change, etc.
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    ip_address = db.Column(db.String(45))  # IPv6 addresses can be up to 45 characters
    user_agent = db.Column(db.String(255))
    session_id = db.Column(db.String(100))
    details = db.Column(db.JSON)  # Para almacenar detalles adicionales en formato JSON

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'action_type': self.action_type,
            'timestamp': self.timestamp.isoformat(),
            'ip_address': self.ip_address,
            'user_agent': self.user_agent,
            'session_id': self.session_id,
            'details': self.details
        }