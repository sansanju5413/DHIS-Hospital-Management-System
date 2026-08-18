from app.database import db
from datetime import datetime


class MedicationAdministration(db.Model):

    __tablename__ = "medication_administrations"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    prescription_id = db.Column(
        db.String(50),
        nullable=False
    )

    nurse_id = db.Column(
        db.String(50),
        nullable=False
    )

    medicine_name = db.Column(
        db.String(100),
        nullable=False
    )

    dosage = db.Column(
        db.String(100),
        nullable=False
    )

    administration_status = db.Column(
        db.String(50),
        nullable=False,
        default="Given"
    )

    notes = db.Column(
        db.String(255)
    )

    administered_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    def __repr__(self):
        return (
            f"<MedicationAdministration "
            f"{self.patient_id} "
            f"{self.medicine_name}>"
        )