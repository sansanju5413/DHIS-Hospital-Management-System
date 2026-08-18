from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)
from datetime import date

from app.models.prescription import Prescription
from app.models.medicine import Medicine
from app.models.doctor import Doctor
from app.models.laboratory import LaboratoryTest
from app.models.patient import Patient
from app.models.appointment import Appointment
from app.models.user import User

from app.models.doctor_schedule import DoctorSchedule
from app.models.doctor_holiday import DoctorHoliday
from app.models.admission import Admission
from app.models.admission_request import AdmissionRequest

from app.database import db
from app import bcrypt
from app.models.role import Role


doctor = Blueprint("doctor", __name__)


# =========================================================
# DOCTOR DASHBOARD
# =========================================================

@doctor.route("/doctor/dashboard")
def doctor_dashboard():

    # Make sure user is logged in
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is a Doctor
    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    username = session["username"]

    # Get all radiology reports
    radiology_reports = LaboratoryTest.query.filter_by(
        test_type="Radiology"
    ).all()

    return render_template(
        "doctor/dashboard.html",
        username=username,
        radiology_reports=radiology_reports
    )


# =========================================================
# DOCTOR LIST
# =========================================================

@doctor.route("/doctors")
def doctors():

    doctors = Doctor.query.all()

    return render_template(
        "doctor/doctors.html",
        doctors=doctors
    )

# =========================================================
# GENERATE DOCTOR USERNAME
# =========================================================

def generate_doctor_username(full_name):

    username = full_name.lower()

    username = username.replace(" ", "_")

    username = "".join(
        character
        for character in username
        if character.isalnum() or character == "_"
    )

    if not username:
        username = "doctor"

    original_username = username
    counter = 1

    while User.query.filter_by(
        username=username
    ).first():

        username = f"{original_username}{counter}"

        counter += 1

    return username
# =========================================================
# GENERATE NEXT DOCTOR ID
# =========================================================

def generate_doctor_id():

    last_doctor = Doctor.query.order_by(
        Doctor.id.desc()
    ).first()

    if last_doctor:

        number = last_doctor.id + 1

    else:

        number = 1

    return f"DOC{number:03d}"
# =========================================================
# GENERATE DOCTOR USERNAME
# =========================================================

def generate_doctor_username(full_name):

    username = full_name.lower()

    username = username.replace(
        " ",
        "_"
    )

    username = "".join(
        character
        for character in username
        if character.isalnum()
        or character == "_"
    )

    if not username:

        username = "doctor"

    original_username = username

    counter = 1

    while User.query.filter_by(
        username=username
    ).first():

        username = (
            f"{original_username}{counter}"
        )

        counter += 1

    return username
# =========================================================
# ADD DOCTOR
# =========================================================

@doctor.route(
    "/doctors/add",
    methods=["GET", "POST"]
)
def add_doctor():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin can add doctors
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":

        return redirect(
            url_for("auth.staff_login")
        )

    # =====================================================
    # HANDLE FORM SUBMISSION
    # =====================================================

    if request.method == "POST":

        # -------------------------------------------------
        # Generate Doctor ID automatically
        # -------------------------------------------------

        doctor_id = generate_doctor_id()

        # -------------------------------------------------
        # Get doctor details
        # -------------------------------------------------

        full_name = request.form[
            "full_name"
        ].strip()

        specialization = request.form[
            "specialization"
        ].strip()

        phone = request.form[
            "phone"
        ].strip()

        email = request.form[
            "email"
        ].strip()

        experience = request.form[
            "experience"
        ]

        qualification = request.form[
            "qualification"
        ].strip()

        consultation_fee = request.form[
            "consultation_fee"
        ]

        # -------------------------------------------------
        # Check email
        # -------------------------------------------------

        existing_email = User.query.filter_by(
            email=email
        ).first()

        if existing_email:

            return render_template(
                "doctor/add_doctor.html",
                error="Email already exists."
            )

        # -------------------------------------------------
        # Get Doctor role
        # -------------------------------------------------

        doctor_role = Role.query.filter_by(
            role_name="Doctor"
        ).first()

        if not doctor_role:

            return render_template(
                "doctor/add_doctor.html",
                error="Doctor role not found."
            )

        # -------------------------------------------------
        # Generate username automatically
        # -------------------------------------------------

        username = generate_doctor_username(
            full_name
        )

        # -------------------------------------------------
        # Generate temporary password
        # -------------------------------------------------

        clean_name = "".join(
            character
            for character in full_name.lower()
            if character.isalnum()
        )

        if not clean_name:

            clean_name = "doctor"

        temporary_password = (
            f"{clean_name}@123"
        )

        # -------------------------------------------------
        # Hash password
        # -------------------------------------------------

        hashed_password = (
            bcrypt.generate_password_hash(
                temporary_password
            ).decode("utf-8")
        )

        # =================================================
        # CREATE USER ACCOUNT
        # =================================================

        new_user = User(

            username=username,

            email=email,

            password=hashed_password,

            full_name=full_name,

            role_id=doctor_role.id,

            is_active=True,

            must_change_password=False
        )

        db.session.add(
            new_user
        )

        # Get generated User ID
        db.session.flush()

        # =================================================
        # CREATE DOCTOR PROFILE
        # =================================================

        new_doctor = Doctor(

            doctor_id=doctor_id,

            full_name=full_name,

            specialization=specialization,

            phone=phone,

            email=email,

            experience=experience,

            qualification=qualification,

            consultation_fee=consultation_fee
        )

        db.session.add(
            new_doctor
        )

        # -------------------------------------------------
        # Save User + Doctor
        # -------------------------------------------------

        db.session.commit()

        # =================================================
        # SHOW GENERATED CREDENTIALS
        # =================================================

        return render_template(
            "doctor/doctor_credentials.html",

            doctor=new_doctor,

            username=username,

            temporary_password=temporary_password
        )

    # =====================================================
    # SHOW ADD DOCTOR FORM
    # =====================================================

    return render_template(
        "doctor/add_doctor.html"
    )

# =========================================================
# EDIT DOCTOR
# =========================================================

@doctor.route(
    "/doctors/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_doctor(id):

    doctor_record = Doctor.query.get_or_404(id)

    if request.method == "POST":

        doctor_record.doctor_id = request.form[
            "doctor_id"
        ].strip()

        doctor_record.full_name = request.form[
            "full_name"
        ].strip()

        doctor_record.specialization = request.form[
            "specialization"
        ].strip()

        doctor_record.phone = request.form[
            "phone"
        ].strip()

        doctor_record.email = request.form[
            "email"
        ].strip()

        doctor_record.experience = request.form[
            "experience"
        ]

        doctor_record.qualification = request.form[
            "qualification"
        ].strip()

        doctor_record.consultation_fee = request.form[
            "consultation_fee"
        ]

        # -------------------------------------------------
        # Update linked User account
        # -------------------------------------------------

        user = User.query.filter_by(
            email=doctor_record.email
        ).first()

        if user:

            user.full_name = doctor_record.full_name

        db.session.commit()

        return redirect(
            url_for("doctor.doctors")
        )

    return render_template(
        "doctor/edit_doctor.html",
        doctor=doctor_record
    )


# =========================================================
# DELETE DOCTOR
# =========================================================

@doctor.route("/doctors/delete/<int:id>")
def delete_doctor(id):

    doctor = Doctor.query.get_or_404(id)

    db.session.delete(doctor)
    db.session.commit()

    return redirect(
        url_for("doctor.doctors")
    )


@doctor.route("/doctor/patients")
def doctor_patients():

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is a Doctor
    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get logged-in user
    user = User.query.get(session["user_id"])

    if not user:
        session.clear()
        return redirect(
            url_for("auth.staff_login")
        )

    # Find Doctor profile using email
    doctor_profile = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor_profile:
        return "Doctor profile not found. Please contact administrator."

    # Get appointments belonging to this doctor
    appointments = Appointment.query.filter_by(
        doctor_id=doctor_profile.doctor_id
    ).all()

    # Get patient IDs from those appointments
    patient_ids = [
        appointment.patient_id
        for appointment in appointments
    ]

    # Get only those patients
    if patient_ids:

        patients = Patient.query.filter(
            Patient.patient_id.in_(patient_ids)
        ).all()

    else:

        patients = []

    return render_template(
        "doctor/patients.html",
        patients=patients
    )

@doctor.route("/doctor/patients/<int:id>")
def view_patient(id):

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is a Doctor
    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get logged-in user
    user = User.query.get(session["user_id"])

    if not user:
        session.clear()
        return redirect(
            url_for("auth.staff_login")
        )

    # Find doctor profile
    doctor_profile = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor_profile:
        return (
            "Doctor profile not found. "
            "Please contact administrator.",
            404
        )

    # Get patient
    patient = Patient.query.get_or_404(id)

    # Check whether this patient is assigned to this doctor
    appointment = Appointment.query.filter_by(
        doctor_id=doctor_profile.doctor_id,
        patient_id=patient.patient_id
    ).first()

    if not appointment:
        return "You are not authorized to view this patient.", 403
    prescriptions = Prescription.query.filter_by(
        patient_id=patient.patient_id,
        doctor_id=doctor_profile.doctor_id
    ).all()

    laboratory_tests = LaboratoryTest.query.filter_by(
        patient_id=patient.patient_id
    ).all()

    return render_template(
        "doctor/view_patient.html",
        patient=patient,
        prescriptions=prescriptions,
        laboratory_tests=laboratory_tests
    )
@doctor.route(
    "/doctor/patients/<int:id>/prescribe",
    methods=["GET", "POST"]
)
def prescribe_medicine(id):

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is a Doctor
    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get patient
    patient = Patient.query.get_or_404(id)

    # Get logged-in user
    user = User.query.get(session["user_id"])

    if not user:
        session.clear()
        return redirect(
            url_for("auth.staff_login")
        )

    # Find doctor profile
    doctor_profile = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor_profile:
        return (
            "Doctor profile not found. "
            "Please contact administrator.",
            404
        )

    # Make sure this patient belongs to this doctor
    appointment = Appointment.query.filter_by(
        doctor_id=doctor_profile.doctor_id,
        patient_id=patient.patient_id
    ).first()

    if not appointment:
        return (
            "You are not authorized to prescribe "
            "medicine for this patient.",
            403
        )

    # Get medicines
    medicines = Medicine.query.all()

    if request.method == "POST":

        medicine = Medicine.query.get_or_404(
            request.form["medicine_id"]
        )

        # ----------------------------------------------------
        # Generate Prescription ID automatically
        # ----------------------------------------------------

        last_prescription = Prescription.query.order_by(
            Prescription.id.desc()
        ).first()

        if last_prescription:
            number = last_prescription.id + 1
        else:
            number = 1

        prescription_id = f"PRE{number:03d}"

        # ----------------------------------------------------
        # Create Prescription
        # ----------------------------------------------------

        prescription = Prescription(

            prescription_id=prescription_id,

            patient_id=patient.patient_id,

            doctor_id=doctor_profile.doctor_id,

            medicine_id=medicine.medicine_id,

            medicine_name=medicine.medicine_name,

            dosage=request.form["dosage"],

            frequency=request.form["frequency"],

            duration=request.form["duration"],

            quantity=request.form["quantity"],

            instructions=request.form["instructions"],

            prescribed_date=date.today(),

            status="Prescribed"
        )

        db.session.add(prescription)

        db.session.commit()

        return redirect(
            url_for(
                "doctor.view_patient",
                id=patient.id
            )
        )

    return render_template(
        "doctor/prescribe_medicine.html",
        patient=patient,
        medicines=medicines
    )


@doctor.route(
    "/doctor/patients/<int:id>/lab-test",
    methods=["GET", "POST"]
)
@doctor.route(
    "/doctor/patients/<int:id>/diagnostic-test",
    methods=["GET", "POST"]
)
def order_diagnostic_test(id):

    # =====================================================
    # CHECK LOGIN
    # =====================================================

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # =====================================================
    # ONLY DOCTOR
    # =====================================================

    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    # =====================================================
    # GET PATIENT
    # =====================================================

    patient = Patient.query.get_or_404(id)

    # =====================================================
    # GET LOGGED-IN USER
    # =====================================================

    user = User.query.get(
        session["user_id"]
    )

    if not user:

        session.clear()

        return redirect(
            url_for("auth.staff_login")
        )

    # =====================================================
    # FIND DOCTOR PROFILE
    # =====================================================

    doctor_profile = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor_profile:

        return (
            "Doctor profile not found. "
            "Please contact administrator.",
            404
        )

    # =====================================================
    # CHECK PATIENT BELONGS TO THIS DOCTOR
    # =====================================================

    appointment = Appointment.query.filter_by(
        doctor_id=doctor_profile.doctor_id,
        patient_id=patient.patient_id
    ).first()

    if not appointment:

        return (
            "You are not authorized to order "
            "a diagnostic test for this patient.",
            403
        )

    # =====================================================
    # HANDLE FORM SUBMISSION
    # =====================================================

    if request.method == "POST":

        department = request.form["department"]

        test_type = request.form["test_type"]

        test_name = request.form["test_name"].strip()

        remarks = request.form["remarks"].strip()

        # -------------------------------------------------
        # Validate department
        # -------------------------------------------------

        if department not in [
            "Laboratory",
            "Radiology"
        ]:

            return (
                "Invalid diagnostic department.",
                400
            )

        # -------------------------------------------------
        # Generate Test ID automatically
        # -------------------------------------------------

        if department == "Laboratory":

            prefix = "LAB"

        else:

            prefix = "RAD"

        # -------------------------------------------------
        # Find existing IDs with same prefix
        # -------------------------------------------------

        existing_tests = LaboratoryTest.query.all()

        numbers = []

        for existing_test in existing_tests:

            existing_id = existing_test.test_id

            if not existing_id:
                continue

            existing_id = existing_id.upper()

            if existing_id.startswith(prefix):

                number_part = existing_id[
                    len(prefix):
                ]

                if number_part.isdigit():

                    numbers.append(
                        int(number_part)
                    )

        # -------------------------------------------------
        # Generate next number
        # -------------------------------------------------

        if numbers:

            next_number = max(numbers) + 1

        else:

            next_number = 1

        test_id = f"{prefix}{next_number:03d}"

        # -------------------------------------------------
        # Create diagnostic test
        # -------------------------------------------------

        test = LaboratoryTest(

            test_id=test_id,

            patient_id=patient.patient_id,

            test_name=test_name,

            department=department,

            test_type=test_type,

            test_date=date.today(),

            result=None,

            status="Pending",

            remarks=remarks

        )

        db.session.add(test)

        db.session.commit()

        # -------------------------------------------------
        # Go back to patient
        # -------------------------------------------------

        return redirect(
            url_for(
                "doctor.view_patient",
                id=patient.id
            )
        )

    # =====================================================
    # SHOW FORM
    # =====================================================

    return render_template(
        "doctor/order_diagnostic_test.html",
        patient=patient
    )

@doctor.route("/doctor/prescription/<int:id>")
def view_prescription(id):

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is a Doctor
    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get prescription
    prescription = Prescription.query.get_or_404(id)

    # Get patient
    patient = Patient.query.filter_by(
        patient_id=prescription.patient_id
    ).first()

    # Get doctor
    doctor_profile = Doctor.query.filter_by(
        doctor_id=prescription.doctor_id
    ).first()

    return render_template(
        "doctor/view_prescription.html",
        prescription=prescription,
        patient=patient,
        doctor=doctor_profile
    )

# =========================================================
# DOCTOR REQUEST PATIENT ADMISSION
# =========================================================

@doctor.route(
    "/doctor/patients/<int:id>/request-admission",
    methods=["GET", "POST"]
)
def request_admission(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Doctor
    # -----------------------------------------------------

    if session.get("role_name") != "Doctor":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get logged-in user
    # -----------------------------------------------------

    user = User.query.get(
        session["user_id"]
    )

    if not user:
        session.clear()

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get doctor profile
    # -----------------------------------------------------

    doctor_profile = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor_profile:
        return (
            "Doctor profile not found. "
            "Please contact administrator.",
            404
        )

    # -----------------------------------------------------
    # Get patient
    # -----------------------------------------------------

    patient = Patient.query.get_or_404(id)

    # -----------------------------------------------------
    # Make sure doctor is associated with patient
    # -----------------------------------------------------

    appointment = Appointment.query.filter(
        Appointment.doctor_id == doctor_profile.doctor_id,
        Appointment.patient_id == patient.patient_id,
        Appointment.status.in_([
            "Confirmed",
            "Completed"
        ])
    ).order_by(
        Appointment.id.desc()
    ).first()

    if not appointment:

        return (
            "You are not authorized to request admission "
            "for this patient.",
            403
        )

    # -----------------------------------------------------
    # Check existing active admission request
    # -----------------------------------------------------

    existing_request = AdmissionRequest.query.filter(
        AdmissionRequest.patient_id == patient.patient_id,
        AdmissionRequest.status == "Pending"
    ).first()

    if existing_request:

        return render_template(
            "doctor/request_admission.html",
            patient=patient,
            error=(
                "An admission request for this patient "
                "is already pending."
            )
        )

    # -----------------------------------------------------
    # Handle request
    # -----------------------------------------------------

    if request.method == "POST":

        admission_type = request.form.get(
            "admission_type"
        )

        reason = request.form.get(
            "reason",
            ""
        ).strip()

        remarks = request.form.get(
            "remarks",
            ""
        ).strip()

        # -------------------------------------------------
        # Validate admission type
        # -------------------------------------------------

        allowed_types = [
            "Planned",
            "Referral",
            "Observation"
        ]

        if admission_type not in allowed_types:

            return render_template(
                "doctor/request_admission.html",
                patient=patient,
                error="Invalid admission type."
            )

        # -------------------------------------------------
        # Validate reason
        # -------------------------------------------------

        if not reason:

            return render_template(
                "doctor/request_admission.html",
                patient=patient,
                error=(
                    "Please enter the reason for admission."
                )
            )

        # -------------------------------------------------
        # Generate Request ID
        # -------------------------------------------------

        last_request = AdmissionRequest.query.order_by(
            AdmissionRequest.id.desc()
        ).first()

        if last_request:

            number = last_request.id + 1

        else:

            number = 1

        request_id = f"AR{number:03d}"

        # -------------------------------------------------
        # Create admission request
        # -------------------------------------------------

        admission_request = AdmissionRequest(

            request_id=request_id,

            patient_id=patient.patient_id,

            doctor_id=doctor_profile.doctor_id,

            admission_type=admission_type,

            reason=reason,

            remarks=remarks,

            status="Pending"
        )

        db.session.add(
            admission_request
        )

        db.session.commit()

        return redirect(
            url_for(
                "doctor.view_patient",
                id=patient.id
            )
        )

    # -----------------------------------------------------
    # Show request form
    # -----------------------------------------------------

    return render_template(
        "doctor/request_admission.html",
        patient=patient
    )