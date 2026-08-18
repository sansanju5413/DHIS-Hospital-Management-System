from app.database import db
from datetime import datetime


class VitalSign(db.Model):

    __tablename__ = "vital_signs"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    nurse_id = db.Column(
        db.String(50),
        nullable=False
    )

    blood_pressure = db.Column(
        db.String(20)
    )

    temperature = db.Column(
        db.Float
    )

    pulse_rate = db.Column(
        db.Integer
    )

    respiratory_rate = db.Column(
        db.Integer
    )

    spo2 = db.Column(
        db.Float
    )

    notes = db.Column(
        db.String(255)
    )

    recorded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<VitalSign Patient {self.patient_id}>"