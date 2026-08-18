from app import create_app, bcrypt
from app.database import db
from app.models.user import User
from app.models.role import Role


app = create_app()

with app.app_context():

    # Find Radiologist role
    role = Role.query.filter_by(
        role_name="Radiologist"
    ).first()

    if not role:
        print("Radiologist role not found.")
        exit()

    # Check whether user already exists
    existing_user = User.query.filter_by(
        username="radiologist"
    ).first()

    if existing_user:
        print("Radiologist user already exists.")
        exit()

    # Create Radiologist user
    password_hash = bcrypt.generate_password_hash(
        "radio123"
    ).decode("utf-8")

    user = User(
        username="radiologist",
        email="radiologist@dhis.com",
        password=password_hash,
        full_name="Radiologist",
        role_id=role.id,
        is_active=True
    )

    db.session.add(user)
    db.session.commit()

    print("Radiologist user created successfully!")
    print("Username: radiologist")
    print("Password: radio123")
    print("Role: Radiologist")