from app.database import db


class Patient(db.Model):

    __tablename__ = "patients"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    patient_id = db.Column(
        db.String(20),
        unique=True,
        nullable=False
    )

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    age = db.Column(
        db.Integer,
        nullable=False
    )

    gender = db.Column(
        db.String(10),
        nullable=False
    )

    phone = db.Column(
        db.String(15),
        nullable=False
    )

    blood_group = db.Column(
        db.String(5)
    )

    address = db.Column(
        db.Text
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        unique=True,
        nullable=True
    )

    def __repr__(self):
        return f"<Patient {self.patient_id}>"