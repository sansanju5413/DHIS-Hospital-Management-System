from app.database import db


class DoctorHoliday(db.Model):

    __tablename__ = "doctor_holidays"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    doctor_id = db.Column(
        db.String(50),
        nullable=False
    )

    holiday_date = db.Column(
        db.Date,
        nullable=False
    )

    reason = db.Column(
        db.String(255)
    )

    def __repr__(self):

        return (
            f"<DoctorHoliday "
            f"{self.doctor_id} "
            f"{self.holiday_date}>"
        )