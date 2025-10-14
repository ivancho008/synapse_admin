from extensions import db
from datetime import datetime

class ConcentrationSession(db.Model):
    __tablename__ = 'sessions'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.String(36), db.ForeignKey('usuario.id_usuario'), nullable=False)
    technique = db.Column(db.String(50), nullable=False)
    duration = db.Column(db.Integer, nullable=False) # Duración en minutos
    effectiveness = db.Column(db.Integer, default=0) # Porcentaje 0-100
    completed = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text, nullable=True)
    started_at = db.Column(db.DateTime, nullable=True)
    completed_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    usuario = db.relationship('Usuario', backref=db.backref('concentration_sessions', lazy=True))

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'technique': self.technique,
            'duration': self.duration,
            'effectiveness': self.effectiveness,
            'completed': self.completed,
            'notes': self.notes,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }