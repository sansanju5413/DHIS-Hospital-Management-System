from app.database import db


class Charge(db.Model):

    __tablename__ = "charges"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    charge_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    charge_name = db.Column(
        db.String(100),
        nullable=False
    )

    charge_type = db.Column(
        db.String(50),
        nullable=False
    )

    amount = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    unit = db.Column(
        db.String(50),
        nullable=False
    )

    status = db.Column(
        db.String(50),
        default="Active"
    )

    description = db.Column(
        db.String(255),
        nullable=True
    )

    def __repr__(self):

        return f"<Charge {self.charge_id}>"