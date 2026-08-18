from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    send_file
)
from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from app.models.patient import Patient
from app.models.appointment import Appointment
from app.models.prescription import Prescription
from app.models.laboratory import LaboratoryTest
from app.models.billing import Bill
from app.models.user import User
from app.models.role import Role

from app import bcrypt
from app.database import db




patient = Blueprint(
    "patient",
    __name__
)


# =========================================================
# PATIENT DASHBOARD
# =========================================================

@patient.route("/patient/dashboard")
def patient_dashboard():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient can access
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Logged-in user's ID
    # -----------------------------------------------------

    user_id = session["user_id"]

    # -----------------------------------------------------
    # Find patient linked to logged-in user
    # -----------------------------------------------------

    patient_record = Patient.query.filter_by(
        user_id=user_id
    ).first()

    if not patient_record:
        return "Patient profile not found."

    # -----------------------------------------------------
    # Hospital Patient ID
    # -----------------------------------------------------

    patient_id = patient_record.patient_id

    # -----------------------------------------------------
    # Patient Appointments
    # -----------------------------------------------------

    appointments = Appointment.query.filter_by(
        patient_id=patient_id
    ).all()

    # -----------------------------------------------------
    # Patient Prescriptions
    # -----------------------------------------------------

    prescriptions = Prescription.query.filter_by(
        patient_id=patient_id
    ).all()

    # -----------------------------------------------------
    # Patient Laboratory Tests
    # -----------------------------------------------------

    laboratory_tests = LaboratoryTest.query.filter(
        LaboratoryTest.patient_id == patient_id,
        LaboratoryTest.test_type.notin_(
            ["Radiology", "X-Ray"]
        )
    ).all()

    # -----------------------------------------------------
    # Patient Radiology Tests
    # -----------------------------------------------------

    radiology_tests = LaboratoryTest.query.filter(
        LaboratoryTest.patient_id == patient_id,
        LaboratoryTest.test_type.in_(
            ["Radiology", "X-Ray"]
        )
    ).all()

    # -----------------------------------------------------
    # Patient Bills
    # -----------------------------------------------------

    bills = Bill.query.filter_by(
        patient_id=patient_id
    ).all()

    # -----------------------------------------------------
    # Patient Dashboard
    # -----------------------------------------------------

    return render_template(
        "patient/dashboard.html",

        patient=patient_record,

        appointments=appointments,

        prescriptions=prescriptions,

        laboratory_tests=laboratory_tests,

        radiology_tests=radiology_tests,

        bills=bills
    )


# =========================================================
# PATIENT VIEW BILL
# =========================================================

@patient.route("/patient/bill/<int:id>")
def view_bill(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient can access
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Logged-in user
    # -----------------------------------------------------

    user_id = session["user_id"]

    # -----------------------------------------------------
    # Find patient
    # -----------------------------------------------------

    patient_record = Patient.query.filter_by(
        user_id=user_id
    ).first()

    if not patient_record:
        return "Patient profile not found.", 404

    # -----------------------------------------------------
    # Get bill
    # -----------------------------------------------------

    bill = Bill.query.get_or_404(id)

    # -----------------------------------------------------
    # Security check
    # -----------------------------------------------------

    if bill.patient_id != patient_record.patient_id:

        return (
            "You are not authorized to view this bill.",
            403
        )

    return render_template(
        "patient/view_bill.html",

        bill=bill,

        patient=patient_record
    )

# =========================================================
# PATIENT DOWNLOAD BILL AS PDF
# =========================================================

@patient.route("/patient/bill/<int:id>/download")
def download_bill(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient can access
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get logged-in patient
    # -----------------------------------------------------

    user_id = session["user_id"]

    patient_record = Patient.query.filter_by(
        user_id=user_id
    ).first()

    if not patient_record:
        return "Patient profile not found.", 404

    # -----------------------------------------------------
    # Get bill
    # -----------------------------------------------------

    bill = Bill.query.get_or_404(id)

    # -----------------------------------------------------
    # Security check
    # -----------------------------------------------------

    if bill.patient_id != patient_record.patient_id:

        return (
            "You are not authorized to download this bill.",
            403
        )

    # -----------------------------------------------------
    # Create PDF in memory
    # -----------------------------------------------------

    pdf_buffer = BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    title_style.alignment = TA_CENTER

    heading_style = styles["Heading2"]

    normal_style = styles["Normal"]

    elements = []

    # -----------------------------------------------------
    # Hospital heading
    # -----------------------------------------------------

    elements.append(
        Paragraph(
            "DHIS",
            title_style
        )
    )

    elements.append(
        Paragraph(
            "Hospital Bill",
            heading_style
        )
    )

    elements.append(
        Spacer(1, 15)
    )

    # -----------------------------------------------------
    # Patient / Bill details
    # -----------------------------------------------------

    details = [
        [
            "Bill ID",
            str(bill.bill_id)
        ],
        [
            "Patient ID",
            str(patient_record.patient_id)
        ],
        [
            "Patient Name",
            str(patient_record.full_name)
        ],
        [
            "Appointment ID",
            str(bill.appointment_id or "-")
        ],
        [
            "Bill Date",
            str(bill.bill_date)
        ]
    ]

    details_table = Table(
        details,
        colWidths=[130, 350]
    )

    details_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.lightgrey
            ),
            (
                "FONTNAME",
                (0, 0),
                (0, -1),
                "Helvetica-Bold"
            ),
            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    elements.append(
        details_table
    )

    elements.append(
        Spacer(1, 20)
    )

    # -----------------------------------------------------
    # Charges
    # -----------------------------------------------------

    elements.append(
        Paragraph(
            "Charges",
            heading_style
        )
    )

    charges = [
        ["Service", "Amount"],

        [
            "Consultation",
            f"Rs. {bill.consultation_charge or 0}"
        ],

        [
            "Pharmacy",
            f"Rs. {bill.pharmacy_charge or 0}"
        ],

        [
            "Laboratory",
            f"Rs. {bill.laboratory_charge or 0}"
        ],

        [
            "Radiology",
            f"Rs. {bill.radiology_charge or 0}"
        ],

        [
            "Bed Charge",
            f"Rs. {bill.bed_charge or 0}"
        ],

        [
            "Bed Days",
            str(bill.bed_days or 0)
        ],

        [
            "Other",
            f"Rs. {bill.other_charge or 0}"
        ],

        [
            "TOTAL",
            f"Rs. {bill.total_amount or 0}"
        ]
    ]

    charges_table = Table(
        charges,
        colWidths=[350, 130]
    )

    charges_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.lightgrey
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),
            (
                "FONTNAME",
                (0, -1),
                (-1, -1),
                "Helvetica-Bold"
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    elements.append(
        charges_table
    )

    elements.append(
        Spacer(1, 20)
    )

    # -----------------------------------------------------
    # Payment information
    # -----------------------------------------------------

    elements.append(
        Paragraph(
            "Payment Information",
            heading_style
        )
    )

    payment_details = [
        [
            "Payment Status",
            str(bill.payment_status or "-")
        ],
        [
            "Payment Method",
            str(bill.payment_method or "-")
        ],
        [
            "Remarks",
            str(bill.remarks or "-")
        ]
    ]

    payment_table = Table(
        payment_details,
        colWidths=[130, 350]
    )

    payment_table.setStyle(
        TableStyle([
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.lightgrey
            ),
            (
                "FONTNAME",
                (0, 0),
                (0, -1),
                "Helvetica-Bold"
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                7
            )
        ])
    )

    elements.append(
        payment_table
    )

    elements.append(
        Spacer(1, 30)
    )

    elements.append(
        Paragraph(
            "Thank you for choosing DHIS.",
            normal_style
        )
    )

    # -----------------------------------------------------
    # Build PDF
    # -----------------------------------------------------

    document.build(elements)

    pdf_buffer.seek(0)

    # -----------------------------------------------------
    # Send PDF to patient
    # -----------------------------------------------------

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=f"{bill.bill_id}_Bill.pdf",
        mimetype="application/pdf"
    )
# =========================================================
# PATIENT LIST
# =========================================================

@patient.route("/patients")
def patients():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Receptionist can manage patients
    # -----------------------------------------------------

    if session.get("role_name") not in ["Admin", "Receptionist"]:
        return redirect(
            url_for("auth.staff_login")
        )

    patients = Patient.query.order_by(
        Patient.id.desc()
    ).all()

    return render_template(
        "patient/patients.html",

        patients=patients
    )


# =========================================================
# GENERATE NEXT PATIENT ID
# =========================================================

def generate_patient_id():

    last_patient = Patient.query.order_by(
        Patient.id.desc()
    ).first()

    if last_patient:

        number = last_patient.id + 1

    else:

        number = 1

    return f"PAT{number:03d}"


# =========================================================
# =========================================================
# GENERATE USERNAME
# =========================================================

def generate_patient_username(full_name):

    # Convert name to lowercase
    username = full_name.lower()

    # Replace spaces with underscore
    username = username.replace(" ", "_")

    # Keep only letters, numbers and underscore
    username = "".join(
        character
        for character in username
        if character.isalnum() or character == "_"
    )

    # If name produces empty username
    if not username:
        username = "patient"

    # Check username availability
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
# ADD PATIENT
# =========================================================

@patient.route(
    "/patients/add",
    methods=["GET", "POST"]
)
def add_patient():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Receptionist
    # -----------------------------------------------------

    if session.get("role_name") not in ["Admin", "Receptionist"]:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        # -------------------------------------------------
        # Generate Patient ID
        # -------------------------------------------------

        patient_id = generate_patient_id()

        # -------------------------------------------------
        # Get patient details
        # -------------------------------------------------

        full_name = request.form[
            "full_name"
        ].strip()

        age = request.form[
            "age"
        ]

        gender = request.form[
            "gender"
        ]

        phone = request.form[
            "phone"
        ].strip()

        email = request.form[
            "email"
        ].strip()

        blood_group = request.form[
            "blood_group"
        ].strip()

        address = request.form[
            "address"
        ].strip()

        # -------------------------------------------------
        # Check email
        # -------------------------------------------------

        existing_email = User.query.filter_by(
            email=email
        ).first()

        if existing_email:

            return render_template(
                "patient/add_patient.html",
                error="Email already exists."
            )

        # -------------------------------------------------
        # Get Patient role
        # -------------------------------------------------

        patient_role = Role.query.filter_by(
            role_name="Patient"
        ).first()

        if not patient_role:

            return render_template(
                "patient/add_patient.html",
                error="Patient role not found."
            )

        # -------------------------------------------------
        # Generate username from patient name
        # -------------------------------------------------

        username = generate_patient_username(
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

        temporary_password = (
            f"{clean_name}@123"
        )

        # -------------------------------------------------
        # Hash temporary password
        # -------------------------------------------------

        hashed_password = (
            bcrypt.generate_password_hash(
                temporary_password
            ).decode("utf-8")
        )

        # -------------------------------------------------
        # Create User account
        # -------------------------------------------------

        new_user = User(

            username=username,

            email=email,

            password=hashed_password,

            full_name=full_name,

            role_id=patient_role.id,

            is_active=True,

            must_change_password=False
        )

        db.session.add(
            new_user
        )

        # -------------------------------------------------
        # Get generated User ID
        # -------------------------------------------------

        db.session.flush()

        # -------------------------------------------------
        # Create Patient profile
        # -------------------------------------------------

        new_patient = Patient(

            patient_id=patient_id,

            user_id=new_user.id,

            full_name=full_name,

            age=age,

            gender=gender,

            phone=phone,

            blood_group=blood_group,

            address=address
        )

        db.session.add(
            new_patient
        )

        # -------------------------------------------------
        # Save User + Patient
        # -------------------------------------------------

        db.session.commit()

        # -------------------------------------------------
        # Show credentials
        # -------------------------------------------------

        return render_template(
            "patient/patient_credentials.html",

            patient=new_patient,

            username=username,

            temporary_password=temporary_password
        )

    # -----------------------------------------------------
    # GET
    # -----------------------------------------------------

    return render_template(
        "patient/add_patient.html"
    )

# =========================================================
# EDIT PATIENT
# =========================================================

@patient.route(
    "/patients/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_patient(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Receptionist
    # -----------------------------------------------------

    if session.get("role_name") not in ["Admin", "Receptionist"]:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Find patient
    # -----------------------------------------------------

    patient_record = Patient.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Handle update
    # -----------------------------------------------------

    if request.method == "POST":

        # -------------------------------------------------
        # Patient ID is NOT changed
        # -------------------------------------------------

        patient_record.full_name = (
            request.form[
                "full_name"
            ].strip()
        )

        patient_record.age = (
            request.form[
                "age"
            ]
        )

        patient_record.gender = (
            request.form[
                "gender"
            ]
        )

        patient_record.phone = (
            request.form[
                "phone"
            ].strip()
        )

        patient_record.blood_group = (
            request.form[
                "blood_group"
            ].strip()
        )

        patient_record.address = (
            request.form[
                "address"
            ].strip()
        )

        # -------------------------------------------------
        # Update linked User account
        # -------------------------------------------------

        if patient_record.user_id:

            user = User.query.get(
                patient_record.user_id
            )

            if user:

                user.full_name = (
                    patient_record.full_name
                )

        # -------------------------------------------------
        # Save changes
        # -------------------------------------------------

        db.session.commit()

        return redirect(
            url_for("patient.patients")
        )

    # -----------------------------------------------------
    # Show edit page
    # -----------------------------------------------------

    return render_template(
        "patient/edit_patient.html",

        patient=patient_record
    )


# =========================================================
# PATIENT CHANGE PASSWORD
# =========================================================

@patient.route(
    "/patient/change-password",
    methods=["GET", "POST"]
)
def change_password():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.patient_login")
        )

    # -----------------------------------------------------
    # Only Patient
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":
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
            url_for("auth.patient_login")
        )

    # -----------------------------------------------------
    # Handle password change
    # -----------------------------------------------------

    if request.method == "POST":

        new_password = request.form[
            "new_password"
        ]

        confirm_password = request.form[
            "confirm_password"
        ]

        # -------------------------------------------------
        # Check password length
        # -------------------------------------------------

        if len(new_password) < 6:

            return render_template(
                "patient/change_password.html",
                error=(
                    "Password must contain "
                    "at least 6 characters."
                )
            )

        # -------------------------------------------------
        # Check passwords match
        # -------------------------------------------------

        if new_password != confirm_password:

            return render_template(
                "patient/change_password.html",
                error="Passwords do not match."
            )

        # -------------------------------------------------
        # Hash new password
        # -------------------------------------------------

        user.password = (
            bcrypt.generate_password_hash(
                new_password
            ).decode("utf-8")
        )

        # -------------------------------------------------
        # Password no longer needs changing
        # -------------------------------------------------

        user.must_change_password = False

        db.session.commit()

        # Remove temporary session flag

        session.pop(
            "password_change_required",
            None
        )

        return redirect(
            url_for(
                "patient.patient_dashboard"
            )
        )

    return render_template(
        "patient/change_password.html"
    )
# =========================================================
# DELETE PATIENT
# =========================================================

@patient.route(
    "/patients/delete/<int:id>"
)
def delete_patient(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Receptionist
    # -----------------------------------------------------

    if session.get("role_name") not in ["Admin", "Receptionist"]:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Find patient
    # -----------------------------------------------------

    patient_record = Patient.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Delete linked User account
    # -----------------------------------------------------

    if patient_record.user_id:

        user = User.query.get(
            patient_record.user_id
        )

        if user:

            db.session.delete(
                user
            )

    # -----------------------------------------------------
    # Delete patient
    # -----------------------------------------------------

    db.session.delete(
        patient_record
    )

    db.session.commit()

    return redirect(
        url_for("patient.patients")
    )