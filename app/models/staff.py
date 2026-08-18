from app.database import db


class Staff(db.Model):
    __tablename__ = "staff"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    staff_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    full_name = db.Column(
        db.String(100),
        nullable=False
    )

    designation = db.Column(
        db.String(100),
        nullable=False
    )

    department = db.Column(
        db.String(100)
    )

    phone = db.Column(
        db.String(20)
    )

    email = db.Column(
        db.String(100)
    )

    joining_date = db.Column(
        db.Date
    )

    shift = db.Column(
        db.String(50)
    )

    status = db.Column(
        db.String(50),
        default="Active"
    )

    def __repr__(self):
        return f"<Staff {self.staff_id}>"