from app.database import db


class DoctorSchedule(db.Model):

    __tablename__ = "doctor_schedules"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    doctor_id = db.Column(
        db.String(50),
        nullable=False
    )

    day_of_week = db.Column(
        db.String(20),
        nullable=False
    )

    start_time = db.Column(
        db.Time,
        nullable=True
    )

    end_time = db.Column(
        db.Time,
        nullable=True
    )

    is_available = db.Column(
        db.Boolean,
        default=True
    )

    def __repr__(self):

        return (
            f"<DoctorSchedule "
            f"{self.doctor_id} "
            f"{self.day_of_week}>"
        )