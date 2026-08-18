from app.database import db


class Bed(db.Model):

    __tablename__ = "beds"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    bed_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    bed_number = db.Column(
        db.String(50),
        nullable=False
    )

    ward_id = db.Column(
        db.Integer,
        db.ForeignKey("wards.id"),
        nullable=False
    )

    patient_id = db.Column(
        db.String(50),
        nullable=True
    )

    assigned_nurse_id = db.Column(
        db.String(50),
        nullable=True
    )

    status = db.Column(
        db.String(50),
        default="Available"
    )

    ward = db.relationship(
        "Ward",
        backref=db.backref(
            "beds",
            lazy=True
        )
    )

    def __repr__(self):
        return f"<Bed {self.bed_id}>"