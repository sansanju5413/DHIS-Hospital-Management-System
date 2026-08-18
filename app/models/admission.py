from app.database import db
from datetime import datetime


class Admission(db.Model):

    __tablename__ = "admissions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    admission_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    doctor_id = db.Column(
        db.String(50),
        nullable=True
    )

    admission_date = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    # ---------------------------------------------------------
    # DISCHARGE DATE
    # ---------------------------------------------------------

    discharge_date = db.Column(
        db.DateTime,
        nullable=True
    )

    admission_type = db.Column(
        db.String(50),
        nullable=False
    )

    reason = db.Column(
        db.String(255),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Admitted"
    )

    remarks = db.Column(
        db.Text
    )

    def __repr__(self):

        return f"<Admission {self.admission_id}>"