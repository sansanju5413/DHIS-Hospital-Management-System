from app.database import db
from datetime import datetime


class AdmissionRequest(db.Model):

    __tablename__ = "admission_requests"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    request_id = db.Column(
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
        nullable=False
    )

    admission_type = db.Column(
        db.String(50),
        nullable=False,
        default="Planned"
    )

    reason = db.Column(
        db.String(255),
        nullable=False
    )

    remarks = db.Column(
        db.Text
    )

    status = db.Column(
        db.String(50),
        nullable=False,
        default="Pending"
    )

    requested_date = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    processed_date = db.Column(
        db.DateTime,
        nullable=True
    )

    def __repr__(self):

        return f"<AdmissionRequest {self.request_id}>"