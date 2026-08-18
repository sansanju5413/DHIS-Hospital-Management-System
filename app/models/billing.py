from app.database import db


class Bill(db.Model):

    __tablename__ = "bills"

    id = db.Column(db.Integer, primary_key=True)

    bill_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    appointment_id = db.Column(
        db.String(50)
    )

    bill_date = db.Column(
        db.Date,
        nullable=False
    )

    consultation_charge = db.Column(
        db.Numeric(10, 2),
        default=0
    )

    pharmacy_charge = db.Column(
        db.Numeric(10, 2),
        default=0
    )

    laboratory_charge = db.Column(
        db.Numeric(10, 2),
        default=0
    )
    radiology_charge = db.Column(
        db.Numeric(10, 2),
        default=0
    )
    bed_charge = db.Column(
        db.Numeric(10, 2),
        default=0
    )

    bed_days = db.Column(
        db.Integer,
        default=0
    )

    other_charge = db.Column(
        db.Numeric(10, 2),
        default=0
    )

    total_amount = db.Column(
        db.Numeric(10, 2),
        default=0
    )

    payment_status = db.Column(
        db.String(50),
        default="Pending"
    )

    payment_method = db.Column(
        db.String(50)
    )

    remarks = db.Column(
        db.String(255)
    )

    def __repr__(self):
        return f"<Bill {self.bill_id}>"