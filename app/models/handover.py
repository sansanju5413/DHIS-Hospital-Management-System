from app.database import db


class ShiftHandover(db.Model):

    __tablename__ = "shift_handovers"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    patient_id = db.Column(
        db.String(50),
        nullable=False
    )

    nurse_id = db.Column(
        db.String(50),
        nullable=False
    )

    shift = db.Column(
        db.String(50),
        nullable=False
    )

    condition = db.Column(
        db.String(255),
        nullable=False
    )

    observations = db.Column(
        db.Text,
        nullable=True
    )

    pending_care = db.Column(
        db.Text,
        nullable=True
    )

    special_instructions = db.Column(
        db.Text,
        nullable=True
    )

    handover_time = db.Column(
        db.DateTime,
        server_default=db.func.now()
    )

    def __repr__(self):
        return (
            f"<ShiftHandover "
            f"{self.patient_id} "
            f"{self.handover_time}>"
        )