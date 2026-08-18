from app import create_app, bcrypt
from app.database import db
from app.models.user import User
from app.models.role import Role
from app.models.nurse import Nurse


app = create_app()

with app.app_context():

    # =========================================
    # 1. Find Nurse role
    # =========================================

    nurse_role = Role.query.filter_by(
        role_name="Nurse"
    ).first()

    # Create role if it doesn't exist
    if not nurse_role:

        nurse_role = Role(
            role_name="Nurse"
        )

        db.session.add(nurse_role)
        db.session.flush()

        print("Nurse role created.")

    else:

        print("Nurse role already exists.")


    # =========================================
    # 2. Check Nurse user
    # =========================================

    existing_user = User.query.filter_by(
        username="nurse001"
    ).first()

    if existing_user:

        print("Nurse user already exists.")

    else:

        password = "Nurse@123"

        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        user = User(
            username="nurse001",
            email="nurse001@dhis.com",
            password=hashed_password,
            full_name="Anitha Nurse",
            role_id=nurse_role.id,
            is_active=True
        )

        db.session.add(user)
        db.session.flush()

        print("Nurse login account created.")


    # =========================================
    # 3. Create Nurse profile
    # =========================================

    existing_nurse = Nurse.query.filter_by(
        email="nurse001@dhis.com"
    ).first()

    if existing_nurse:

        print("Nurse profile already exists.")

    else:

        nurse_profile = Nurse(

            nurse_id="NUR001",

            full_name="Anitha Nurse",

            department="General Ward",

            phone="9876543210",

            email="nurse001@dhis.com",

            qualification="B.Sc Nursing",

            experience=3,

            shift="Morning"
        )

        db.session.add(nurse_profile)

        print("Nurse profile created.")


    # =========================================
    # 4. Save everything
    # =========================================

    db.session.commit()

    print()
    print("====================================")
    print("NURSE ACCOUNT READY")
    print("====================================")
    print("Username : nurse001")
    print("Password : Nurse@123")
    print("Email    : nurse001@dhis.com")
    print("Nurse ID : NUR001")
    print("====================================")