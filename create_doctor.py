from app import create_app, bcrypt
from app.database import db
from app.models.user import User

app = create_app()

with app.app_context():

    doctor = User(
        username="doctor",
        email="doctor@dhis.com",
        password=bcrypt.generate_password_hash("doctor123").decode("utf-8"),
        full_name="Dr. John",
        role_id=2,
        is_active=True
    )

    db.session.add(doctor)
    db.session.commit()

    print("Doctor user created successfully!")
    print("Username: doctor")
    print("Password: doctor123")