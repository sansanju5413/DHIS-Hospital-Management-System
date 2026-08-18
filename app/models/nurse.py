from app.database import db


class Nurse(db.Model):

    __tablename__ = "nurses"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    nurse_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    department = db.Column(
        db.String(100),
        nullable=False
    )

    phone = db.Column(
        db.String(20),
        nullable=False
    )

    email = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    qualification = db.Column(
        db.String(100),
        nullable=False
    )

    experience = db.Column(
        db.Integer,
        nullable=False
    )

    shift = db.Column(
        db.String(50),
        nullable=False
    )
    ward_id = db.Column(
        db.Integer,
        db.ForeignKey("wards.id"),
        nullable=True
    )

    ward = db.relationship(
        "Ward",
        backref="nurses"
    )

    # ---------------------------------------------------------
    # ASSIGNED WARD
    # ---------------------------------------------------------

    ward_id = db.Column(
        db.Integer,
        db.ForeignKey("wards.id"),
        nullable=True
    )

    # ---------------------------------------------------------
    # WARD RELATIONSHIP
    # ---------------------------------------------------------

    ward = db.relationship(
        "Ward",
        backref="nurses"
    )

    def __repr__(self):
        return f"<Nurse {self.nurse_id}>"