from app.database import db


class Ward(db.Model):

    __tablename__ = "wards"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    ward_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    ward_name = db.Column(
        db.String(100),
        nullable=False
    )

    ward_type = db.Column(
        db.String(100),
        nullable=False
    )

    floor = db.Column(
        db.String(50)
    )

    number_of_beds = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    status = db.Column(
        db.String(50),
        default="Active"
    )

    def __repr__(self):
        return f"<Ward {self.ward_id}>"