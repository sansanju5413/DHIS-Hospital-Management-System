from app.database import db
from datetime import datetime


class Discharge(db.Model):

    __tablename__ = "discharges"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    bed_id = db.Column(
        db.String(50),
        nullable=True
    )

    nurse_id = db.Column(
        db.String(50),
        nullable=False
    )

    discharge_date = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    discharge_reason = db.Column(
        db.String(255),
        nullable=False
    )

    discharge_notes = db.Column(
        db.Text,
        nullable=True
    )

    status = db.Column(
        db.String(50),
        default="Discharged"
    )

    def __repr__(self):
        return (
            f"<Discharge "
            f"{self.patient_id} "
            f"{self.discharge_date}>"
        )