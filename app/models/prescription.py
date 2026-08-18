from app.database import db


class Prescription(db.Model):

    __tablename__ = "prescriptions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    prescription_id = db.Column(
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

    medicine_id = db.Column(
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

    frequency = db.Column(
        db.String(100),
        nullable=False
    )

    duration = db.Column(
        db.String(100),
        nullable=False
    )
    quantity = db.Column(
        db.Integer,
        nullable=False
    )
    instructions = db.Column(
        db.String(255)
    )

    prescribed_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Prescribed"
    )

    def __repr__(self):
        return f"<Prescription {self.prescription_id}>"