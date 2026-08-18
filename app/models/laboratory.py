from app.database import db


class LaboratoryTest(db.Model):

    __tablename__ = "laboratory_tests"

    id = db.Column(db.Integer, primary_key=True)

    test_id = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    test_name = db.Column(
        db.String(100),
        nullable=False
    )
    department = db.Column(
    db.String(50),
    nullable=False
    )

    test_type = db.Column(
        db.String(100)
    )

    test_date = db.Column(
        db.Date,
        nullable=False
    )

    result = db.Column(
        db.String(255)
    )

    status = db.Column(
        db.String(50),
        default="Pending"
    )

    remarks = db.Column(
        db.String(255)
    )

    def __repr__(self):
        return f"<LaboratoryTest {self.test_id}>"