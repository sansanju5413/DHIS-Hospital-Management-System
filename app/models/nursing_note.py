from app.database import db
from datetime import datetime


class NursingNote(db.Model):

    __tablename__ = "nursing_notes"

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

    note = db.Column(
        db.Text,
        nullable=False
    )

    recorded_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return f"<NursingNote Patient {self.patient_id}>"