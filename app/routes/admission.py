from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from datetime import datetime

from app.models.admission import Admission
from app.models.patient import Patient
from app.models.doctor import Doctor

from app.database import db


admission = Blueprint(
    "admission",
    __name__
)
# =========================================================
# GENERATE ADMISSION ID
# =========================================================

def generate_admission_id():

    last_admission = Admission.query.order_by(
        Admission.id.desc()
    ).first()

    if not last_admission:
        number = 1
    else:
        number = last_admission.id + 1

    return f"ADM{number:03d}"

# =========================================================
# ADMISSION HOME
# =========================================================

@admission.route("/admissions")
def admission_home():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Receptionist can manage admissions
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Receptionist"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    admissions = Admission.query.order_by(
        Admission.id.desc()
    ).all()

    return render_template(
        "admission/admissions.html",
        admissions=admissions
    )


# =========================================================
# ADD ADMISSION
# =========================================================

@admission.route(
    "/admissions/add",
    methods=["GET", "POST"]
)
def add_admission():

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

    if session.get("role_name") not in [
        "Admin",
        "Receptionist"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    patients = Patient.query.all()

    doctors = Doctor.query.all()

    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        patient_id = request.form["patient_id"]

        doctor_id = request.form.get(
            "doctor_id"
        )

        admission_type = request.form[
            "admission_type"
        ]

        reason = request.form[
            "reason"
        ].strip()

        remarks = request.form[
            "remarks"
        ].strip()

        # -------------------------------------------------
        # Validate patient
        # -------------------------------------------------

        patient = Patient.query.filter_by(
            patient_id=patient_id
        ).first()

        if not patient:

            return render_template(
                "admission/add_admission.html",

                patients=patients,

                doctors=doctors,

                error="Patient not found."
            )

        # -------------------------------------------------
        # Check whether patient is already admitted
        # -------------------------------------------------

        existing_admission = Admission.query.filter_by(
            patient_id=patient.patient_id,
            status="Admitted"
        ).first()

        if existing_admission:

            return render_template(
                "admission/add_admission.html",

                patients=patients,

                doctors=doctors,

                error=(
                    "This patient is already admitted."
                )
            )

        # -------------------------------------------------
        # Validate doctor if selected
        # -------------------------------------------------

        if doctor_id:

            doctor = Doctor.query.filter_by(
                doctor_id=doctor_id
            ).first()

            if not doctor:

                return render_template(
                    "admission/add_admission.html",

                    patients=patients,

                    doctors=doctors,

                    error="Doctor not found."
                )

        # -------------------------------------------------
        # Validate reason
        # -------------------------------------------------

        if not reason:

            return render_template(
                "admission/add_admission.html",

                patients=patients,

                doctors=doctors,

                error=(
                    "Please enter the admission reason."
                )
            )

       
        # -------------------------------------------------
        # Generate Admission ID
        # -------------------------------------------------

        admission_id = generate_admission_id()
        # -------------------------------------------------
        # Create Admission
        # -------------------------------------------------

        new_admission = Admission(

            admission_id=admission_id,

            patient_id=patient.patient_id,

            doctor_id=doctor_id or None,

            admission_date=datetime.utcnow(),

            admission_type=admission_type,

            reason=reason,

            status="Admitted",

            remarks=remarks
        )

        db.session.add(
            new_admission
        )

        db.session.commit()

        return redirect(
            url_for(
                "admission.admission_home"
            )
        )

    # -----------------------------------------------------
    # Show form
    # -----------------------------------------------------

    return render_template(
        "admission/add_admission.html",

        patients=patients,

        doctors=doctors
    )


# =========================================================
# EDIT ADMISSION
# =========================================================

@admission.route(
    "/admissions/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_admission(id):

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

    if session.get("role_name") not in [
        "Admin",
        "Receptionist"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    admission_record = Admission.query.get_or_404(
        id
    )

    patients = Patient.query.all()

    doctors = Doctor.query.all()

    # -----------------------------------------------------
    # Handle update
    # -----------------------------------------------------

    if request.method == "POST":

        patient_id = request.form[
            "patient_id"
        ]

        doctor_id = request.form.get(
            "doctor_id"
        )

        admission_type = request.form[
            "admission_type"
        ]

        reason = request.form[
            "reason"
        ].strip()

        status = request.form[
            "status"
        ]

        remarks = request.form[
            "remarks"
        ].strip()

        # -------------------------------------------------
        # Validate patient
        # -------------------------------------------------

        patient = Patient.query.filter_by(
            patient_id=patient_id
        ).first()

        if not patient:

            return render_template(
                "admission/edit_admission.html",

                admission=admission_record,

                patients=patients,

                doctors=doctors,

                error="Patient not found."
            )

        # -------------------------------------------------
        # Validate reason
        # -------------------------------------------------

        if not reason:

            return render_template(
                "admission/edit_admission.html",

                admission=admission_record,

                patients=patients,

                doctors=doctors,

                error=(
                    "Please enter the admission reason."
                )
            )

        # -------------------------------------------------
        # Update admission
        # -----------------------------------------------------

        admission_record.patient_id = (
            patient.patient_id
        )

        admission_record.doctor_id = (
            doctor_id or None
        )

        admission_record.admission_type = (
            admission_type
        )

        admission_record.reason = reason

        admission_record.status = status

        admission_record.remarks = remarks

        db.session.commit()

        return redirect(
            url_for(
                "admission.admission_home"
            )
        )

    return render_template(
        "admission/edit_admission.html",

        admission=admission_record,

        patients=patients,

        doctors=doctors
    )


# =========================================================
# DELETE ADMISSION
# =========================================================

@admission.route(
    "/admissions/delete/<int:id>"
)
def delete_admission(id):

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

    if session.get("role_name") not in [
        "Admin",
        "Receptionist"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    admission_record = Admission.query.get_or_404(
        id
    )

    db.session.delete(
        admission_record
    )

    db.session.commit()

    return redirect(
        url_for(
            "admission.admission_home"
        )
    )