from app.database import db


class Medicine(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    medicine_id = db.Column(db.String(50), nullable=False, unique=True)

    medicine_name = db.Column(db.String(100), nullable=False)

    category = db.Column(db.String(100))

    manufacturer = db.Column(db.String(100))

    quantity = db.Column(db.Integer, default=0)

    price = db.Column(db.Float, nullable=False)

    expiry_date = db.Column(db.Date)

    description = db.Column(db.String(255))

    def __repr__(self):
        return f"<Medicine {self.medicine_id}>"