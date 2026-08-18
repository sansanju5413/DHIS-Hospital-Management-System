from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from app.models.user import User
from app.models.role import Role
from app.models.patient import Patient
from app.database import db

from app import bcrypt


auth = Blueprint("auth", __name__)


@auth.route("/staff/login", methods=["GET", "POST"])
def staff_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Find user
        user = User.query.filter_by(
            username=username
        ).first()

        # User does not exist
        if not user:
            print("User Not Found")

            return render_template(
                "auth/staff_login.html"
            )

        

        # Check password
        stored_password = user.password.strip()

        if not bcrypt.check_password_hash(
            stored_password,
            password
        ):
            print("Wrong Password")

            return render_template(
                "auth/staff_login.html"
            )
        # Check whether account is active
        if not user.is_active:
            print("User is inactive")

            return render_template(
                "auth/staff_login.html"
            )

        # Get role
        role = Role.query.get(user.role_id)

        if not role:
            print("Role not found")

            return render_template(
                "auth/staff_login.html"
            )

        # Store login information in session
        session["user_id"] = user.id
        session["username"] = user.username
        session["role_id"] = user.role_id
        session["role_name"] = role.role_name

        # --------------------------------
        # ROLE-BASED REDIRECTION
        # --------------------------------

        if role.role_name == "Admin":

            return redirect(
                url_for(
                    "dashboard.staff_dashboard"
                )
            )

        elif role.role_name == "Doctor":

            return redirect(
                url_for(
                    "doctor.doctor_dashboard"
                )
            )

        elif role.role_name == "Patient":

            return redirect(
                url_for(
                    "patient.patient_dashboard"
                )
            )

        elif role.role_name == "Nurse":

            return redirect(
                url_for(
                    "nurse.nurse_dashboard"
                )
            )

        elif role.role_name == "Radiologist":

            return redirect(
                url_for(
                    "radiologist.radiologist_dashboard"
                )
            )

        elif role.role_name == "Receptionist":

            return redirect(
                url_for(
                    "receptionist.receptionist_dashboard"
                )
            )

        elif role.role_name == "Billing":

            return redirect(
                url_for(
                    "billing.billing_home"
                )
            )
        elif role.role_name == "Laboratory":

            return redirect(
                url_for(
                    "laboratory.laboratory_home"
                )
            )
        elif role.role_name == "Pharmacy":

            return redirect(
                url_for(
                    "pharmacy.pharmacy_home"
        )
    )

        else:

            print(
                "Unknown role:",
                role.role_name
            )

            session.clear()

            return render_template(
                "auth/staff_login.html"
            )

    # --------------------------------
    # GET REQUEST
    # --------------------------------

    return render_template(
        "auth/staff_login.html"
    )


@auth.route("/staff/logout")
def staff_logout():

    session.clear()

    return redirect(
        url_for("auth.staff_login")
    )

@auth.route("/patient/register", methods=["GET", "POST"])
def patient_register():

    if request.method == "POST":

        full_name = request.form["full_name"]
        age = request.form["age"]
        gender = request.form["gender"]
        phone = request.form["phone"]
        blood_group = request.form["blood_group"]
        address = request.form["address"]

        username = request.form["username"]
        email = request.form["email"]
        password = request.form["password"]
        confirm_password = request.form["confirm_password"]

        # Check passwords
        if password != confirm_password:
            return render_template(
                "auth/patient_register.html",
                error="Passwords do not match."
            )

        # Check username already exists
        existing_username = User.query.filter_by(
            username=username
        ).first()

        if existing_username:
            return render_template(
                "auth/patient_register.html",
                error="Username already exists."
            )

        # Check email already exists
        existing_email = User.query.filter_by(
            email=email
        ).first()

        if existing_email:
            return render_template(
                "auth/patient_register.html",
                error="Email already exists."
            )

        # Get Patient role
        patient_role = Role.query.filter_by(
            role_name="Patient"
        ).first()

        if not patient_role:
            return render_template(
                "auth/patient_register.html",
                error="Patient role not found."
            )

        # Generate patient ID
        last_patient = Patient.query.order_by(
            Patient.id.desc()
        ).first()

        if last_patient:
            next_number = last_patient.id + 1
        else:
            next_number = 1

        patient_id = f"PAT{next_number:03d}"

        # Create user account
        hashed_password = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

        user = User(
            username=username,
            email=email,
            password=hashed_password,
            full_name=full_name,
            role_id=patient_role.id,
            is_active=True,
            # Self-registered patient
            # does NOT need forced password change
            must_change_password=False
        )

        db.session.add(user)
        db.session.flush()

        # Create patient profile
        new_patient = Patient(
            patient_id=patient_id,
            user_id=user.id,
            full_name=full_name,
            age=age,
            gender=gender,
            phone=phone,
            blood_group=blood_group,
            address=address
        )

        db.session.add(new_patient)

        db.session.commit()

        return redirect(
            url_for("auth.patient_login")
        )

    return render_template(
        "auth/patient_register.html"
    )

@auth.route("/patient/login", methods=["GET", "POST"])
def patient_login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        # Find user
        user = User.query.filter_by(
            username=username
        ).first()

        if not user:
            return render_template(
                "auth/patient_login.html",
                error="Invalid username or password."
            )

        # Check password
        if not bcrypt.check_password_hash(
            user.password,
            password
        ):
            return render_template(
                "auth/patient_login.html",
                error="Invalid username or password."
            )

        # Check account status
        if not user.is_active:
            return render_template(
                "auth/patient_login.html",
                error="Your account is inactive."
            )

        # Get role
        role = Role.query.get(user.role_id)

        if not role or role.role_name != "Patient":
            return render_template(
                "auth/patient_login.html",
                error="This login is only for patients."
            )

        # Check patient profile exists
        patient_profile = Patient.query.filter_by(
            user_id=user.id
        ).first()

        if not patient_profile:
            return render_template(
                "auth/patient_login.html",
                error="Patient profile not found."
            )

        # Store patient session
        session["user_id"] = user.id
        session["username"] = user.username
        session["role_id"] = user.role_id
        session["role_name"] = role.role_name
        session["patient_id"] = patient_profile.id
        # -------------------------------------------------
        # Force password change for receptionist-created
        # patients
        # -------------------------------------------------

        if user.must_change_password:

            session["password_change_required"] = True

            return redirect(
                url_for(
                    "patient.change_password"
                )
            )

        return redirect(
            url_for("patient.patient_dashboard")
        )

    return render_template(
        "auth/patient_login.html"
    )