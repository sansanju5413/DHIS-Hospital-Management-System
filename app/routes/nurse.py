from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    session,
    request
)

from datetime import datetime

from app.models.nurse import Nurse
from app.models.patient import Patient
from app.models.user import User
from app.models.ward import Ward
from app.models.bed import Bed
from app.models.vital_sign import VitalSign
from app.models.nursing_note import NursingNote
from app.models.prescription import Prescription
from app.models.medication_administration import MedicationAdministration
from app.models.handover import ShiftHandover
from app.models.discharge import Discharge
from app.models.admission import Admission

# ---------------------------------------------------------
# BILLING / CHARGE MODELS
# ---------------------------------------------------------

from app.models.billing import Bill
from app.models.charge import Charge

from app.database import db


nurse = Blueprint("nurse", __name__)


# =========================================================
# NURSE DASHBOARD
# =========================================================

@nurse.route("/nurse/dashboard")
def nurse_dashboard():

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is a Nurse
    if session.get("role_name") != "Nurse":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get logged-in user
    user = User.query.get(
        session["user_id"]
    )

    if not user:

        session.clear()

        return redirect(
            url_for("auth.staff_login")
        )

    # Find Nurse profile
    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found. "
            "Please contact administrator.",
            404
        )

    # -----------------------------------------------------
    # Get nurse's assigned ward
    # -----------------------------------------------------

    if not nurse_profile.ward_id:

        return render_template(
            "nurse/dashboard.html",

            nurse=nurse_profile,

            wards=[],

            beds=[],

            occupied_beds=[],

            available_beds=[],

            patients=[]
        )

    # -----------------------------------------------------
    # Get only nurse's assigned ward
    # -----------------------------------------------------

    wards = Ward.query.filter_by(
        id=nurse_profile.ward_id,
        status="Active"
    ).all()

    # -----------------------------------------------------
    # Get only beds belonging to assigned ward
    # -----------------------------------------------------

    beds = Bed.query.filter_by(
        ward_id=nurse_profile.ward_id
    ).order_by(
        Bed.id.desc()
    ).all()

    # -----------------------------------------------------
    # Get occupied beds in assigned ward
    # -----------------------------------------------------

    occupied_beds = Bed.query.filter_by(
        ward_id=nurse_profile.ward_id,
        status="Occupied"
    ).all()

    # -----------------------------------------------------
    # Get available beds in assigned ward
    # -----------------------------------------------------

    available_beds = Bed.query.filter_by(
        ward_id=nurse_profile.ward_id,
        status="Available"
    ).all()

    # -----------------------------------------------------
    # Get patients currently assigned to these beds
    # -----------------------------------------------------

    patient_ids = [
        bed.patient_id
        for bed in occupied_beds
        if bed.patient_id
    ]

    if patient_ids:

        patients = Patient.query.filter(
            Patient.patient_id.in_(patient_ids)
        ).all()

    else:

        patients = []

    return render_template(
        "nurse/dashboard.html",

        nurse=nurse_profile,

        wards=wards,

        beds=beds,

        occupied_beds=occupied_beds,

        available_beds=available_beds,

        patients=patients
    )
# =========================================================
# WARD PATIENTS
# =========================================================

@nurse.route("/nurse/ward-patients")
def ward_patients():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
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
    # Find nurse profile
    # -----------------------------------------------------

    nurse_member = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_member:

        return (
            "Nurse profile not found.",
            404
        )

    # -----------------------------------------------------
    # Nurse must have assigned ward
    # -----------------------------------------------------

    if not nurse_member.ward:

        return render_template(
            "nurse/ward_patients.html",
            nurse=nurse_member,
            patients=[],
            error="No ward is currently assigned to you."
        )

    # -----------------------------------------------------
    # Get occupied beds in nurse's ward
    # -----------------------------------------------------

    occupied_beds = Bed.query.filter_by(
        ward_id=nurse_member.ward.id,
        status="Occupied"
    ).all()

    # -----------------------------------------------------
    # Get patients currently assigned to those beds
    # -----------------------------------------------------

    patients = []

    for bed in occupied_beds:

        if not bed.patient_id:
            continue

        patient = Patient.query.filter_by(
            patient_id=bed.patient_id
        ).first()

        if patient:
            patients.append(patient)

    # -----------------------------------------------------
    # Show ward patients
    # -----------------------------------------------------

    return render_template(
        "nurse/ward_patients.html",
        nurse=nurse_member,
        patients=patients
    )

# =========================================================
# VIEW PATIENT / PATIENT CARE DASHBOARD
# =========================================================

@nurse.route("/nurse/patients/<int:id>")
def view_patient(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Make sure logged-in user is a Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get patient
    # -----------------------------------------------------

    patient = Patient.query.get_or_404(id)

    # -----------------------------------------------------
    # Find patient's current bed
    # -----------------------------------------------------

    bed = Bed.query.filter_by(
        patient_id=patient.patient_id,
        status="Occupied"
    ).first()

    # -----------------------------------------------------
    # Get vital signs
    # -----------------------------------------------------

    vital_signs = VitalSign.query.filter_by(
        patient_id=patient.patient_id
    ).order_by(
        VitalSign.recorded_at.desc()
    ).all()

    # -----------------------------------------------------
    # Get nursing notes
    # -----------------------------------------------------

    notes = NursingNote.query.filter_by(
        patient_id=patient.patient_id
    ).order_by(
        NursingNote.recorded_at.desc()
    ).all()

    # -----------------------------------------------------
    # Get prescriptions
    # -----------------------------------------------------

    prescriptions = Prescription.query.filter_by(
        patient_id=patient.patient_id
    ).all()

    # -----------------------------------------------------
    # Get medication administration history
    # -----------------------------------------------------

    administrations = (
        MedicationAdministration.query
        .filter_by(
            patient_id=patient.patient_id
        )
        .order_by(
            MedicationAdministration.administered_at.desc()
        )
        .all()
    )

    return render_template(
        "nurse/view_patient.html",

        patient=patient,

        bed=bed,

        vital_signs=vital_signs,

        notes=notes,

        prescriptions=prescriptions,

        administrations=administrations
    )


# =========================================================
# ASSIGN PATIENT TO BED
# =========================================================

@nurse.route(
    "/nurse/beds/assign",
    methods=["GET", "POST"]
)
def assign_bed():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Make sure logged-in user is a Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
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
    # Find Nurse profile
    # -----------------------------------------------------

    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found. "
            "Please contact administrator.",
            404
        )

    # -----------------------------------------------------
    # Get available beds
    # -----------------------------------------------------

    available_beds = Bed.query.filter_by(
        ward_id=nurse_profile.ward_id,
        status="Available"
    ).all()

    # -----------------------------------------------------
    # Get currently admitted patients
    # -----------------------------------------------------

    admitted_patients = Admission.query.filter_by(
        status="Admitted"
    ).all()

    admitted_patient_ids = [
        admission.patient_id
        for admission in admitted_patients
    ]

    # -----------------------------------------------------
    # Get patients who already have beds
    # -----------------------------------------------------

    occupied_patient_ids = [
        bed.patient_id
        for bed in Bed.query.filter(
            Bed.status == "Occupied",
            Bed.patient_id.isnot(None)
        ).all()
    ]

    # -----------------------------------------------------
    # Remove patients who already have a bed
    # -----------------------------------------------------

    available_patient_ids = [
        patient_id
        for patient_id in admitted_patient_ids
        if patient_id not in occupied_patient_ids
    ]

    # -----------------------------------------------------
    # Get patients available for bed assignment
    # -----------------------------------------------------

    if available_patient_ids:

        patients = Patient.query.filter(
            Patient.patient_id.in_(
                available_patient_ids
            )
        ).all()

    else:

        patients = []

    # =====================================================
    # HANDLE FORM SUBMISSION
    # =====================================================

    if request.method == "POST":

        bed_id = request.form["bed_id"]
        patient_id = request.form["patient_id"]

        # -------------------------------------------------
        # Find selected bed
        # -------------------------------------------------

        bed = Bed.query.get_or_404(
            bed_id
        )

        # -------------------------------------------------
        # Make sure bed belongs to nurse's assigned ward
        # -------------------------------------------------

        if bed.ward_id != nurse_profile.ward_id:

            return render_template(
                "nurse/assign_bed.html",

                nurse=nurse_profile,

                beds=available_beds,

                patients=patients,

                error=(
                    "You can only assign patients "
                    "to beds in your assigned ward."
                )
            )

        # -------------------------------------------------
        # Make sure bed is still available
        # -------------------------------------------------

        if bed.status != "Available":

            return render_template(
                "nurse/assign_bed.html",

                nurse=nurse_profile,

                beds=available_beds,

                patients=patients,

                error=(
                    "This bed is no longer available."
                )
            )

        # -------------------------------------------------
        # Find patient
        # -------------------------------------------------

        patient = Patient.query.filter_by(
            patient_id=patient_id
        ).first()

        if not patient:

            return render_template(
                "nurse/assign_bed.html",

                nurse=nurse_profile,

                beds=available_beds,

                patients=patients,

                error="Patient not found."
            )

        # -------------------------------------------------
        # Make sure patient is admitted
        # -------------------------------------------------

        admission = Admission.query.filter_by(
            patient_id=patient.patient_id,
            status="Admitted"
        ).first()

        if not admission:

            return render_template(
                "nurse/assign_bed.html",

                nurse=nurse_profile,

                beds=available_beds,

                patients=patients,

                error=(
                    "This patient is not currently admitted."
                )
            )

        # -------------------------------------------------
        # Check whether patient already has a bed
        # -------------------------------------------------

        existing_bed = Bed.query.filter_by(
            patient_id=patient.patient_id,
            status="Occupied"
        ).first()

        if existing_bed:

            return render_template(
                "nurse/assign_bed.html",

                nurse=nurse_profile,

                beds=available_beds,

                patients=patients,

                error=(
                    "This patient is already assigned "
                    "to a bed."
                )
            )

        # -------------------------------------------------
        # Assign patient to bed
        # -------------------------------------------------

        bed.patient_id = patient.patient_id

        bed.assigned_nurse_id = (
            nurse_profile.nurse_id
        )

        bed.status = "Occupied"

        # -------------------------------------------------
        # Save changes
        # -------------------------------------------------

        db.session.commit()

        # -------------------------------------------------
        # Return to nurse dashboard
        # -------------------------------------------------

        return redirect(
            url_for(
                "nurse.nurse_dashboard"
            )
        )

    # =====================================================
    # SHOW ASSIGNMENT PAGE
    # =====================================================

    return render_template(
        "nurse/assign_bed.html",

        nurse=nurse_profile,

        beds=available_beds,

        patients=patients
    )


# =========================================================
# RELEASE BED
# =========================================================

@nurse.route(
    "/nurse/beds/release/<int:id>",
    methods=["POST"]
)
def release_bed(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Make sure logged-in user is a Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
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
    # Find Nurse profile
    # -----------------------------------------------------

    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found. "
            "Please contact administrator.",
            404
        )

    # -----------------------------------------------------
    # Make sure nurse is assigned to a ward
    # -----------------------------------------------------

    if not nurse_profile.ward_id:

        return (
            "You are not assigned to any ward.",
            403
        )

    # -----------------------------------------------------
    # Find bed
    # -----------------------------------------------------

    bed = Bed.query.get_or_404(id)

    # -----------------------------------------------------
    # Make sure bed belongs to nurse's ward
    # -----------------------------------------------------

    if bed.ward_id != nurse_profile.ward_id:

        return (
            "You can only release beds "
            "from your assigned ward.",
            403
        )

    # -----------------------------------------------------
    # Make sure bed is occupied
    # -----------------------------------------------------

    if bed.status != "Occupied":

        return redirect(
            url_for(
                "nurse.nurse_dashboard"
            )
        )

    # -----------------------------------------------------
    # Make sure a patient is actually assigned
    # -----------------------------------------------------

    if not bed.patient_id:

        return redirect(
            url_for(
                "nurse.nurse_dashboard"
            )
        )

    # -----------------------------------------------------
    # Release bed
    # -----------------------------------------------------

    bed.patient_id = None

    bed.assigned_nurse_id = None

    bed.status = "Available"

    # -----------------------------------------------------
    # Save changes
    # -----------------------------------------------------

    db.session.commit()

    # -----------------------------------------------------
    # Back to dashboard
    # -----------------------------------------------------

    return redirect(
        url_for(
            "nurse.nurse_dashboard"
        )
    )


# =========================================================
# TRANSFER PATIENT TO ANOTHER BED
# =========================================================

@nurse.route(
    "/nurse/beds/transfer",
    methods=["GET", "POST"]
)
def transfer_patient():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Make sure logged-in user is a Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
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
    # Find nurse profile
    # -----------------------------------------------------

    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found.",
            404
        )

    # -----------------------------------------------------
    # Make sure nurse is assigned to a ward
    # -----------------------------------------------------

    if not nurse_profile.ward_id:

        return render_template(
            "nurse/assign_bed.html",

            nurse=nurse_profile,

            beds=[],

            patients=[],

            error=(
                "You are not assigned to any ward. "
                "Please contact the administrator."
            )
        )

    # -----------------------------------------------------
    # Get currently occupied beds
    # -----------------------------------------------------

    occupied_beds = Bed.query.filter_by(
        ward_id=nurse_profile.ward_id,
        status="Occupied"
    ).all()

    # -----------------------------------------------------
    # Get available beds
    # -----------------------------------------------------

    available_beds = Bed.query.filter_by(
        ward_id=nurse_profile.ward_id,
        status="Available"
    ).all()

    # -----------------------------------------------------
    # Handle transfer
    # -----------------------------------------------------

    if request.method == "POST":

        current_bed_id = request.form[
            "current_bed_id"
        ]

        new_bed_id = request.form[
            "new_bed_id"
        ]

        # -----------------------------------------------
        # Find current bed
        # -----------------------------------------------

        current_bed = Bed.query.get_or_404(
            current_bed_id
        )

        # -----------------------------------------------
        # Find new bed
        # -----------------------------------------------

        new_bed = Bed.query.get_or_404(
            new_bed_id
        )

        # -----------------------------------------------
        # Make sure new bed belongs to nurse's ward
        # -----------------------------------------------

        if new_bed.ward_id != nurse_profile.ward_id:

            return render_template(
                "nurse/transfer_patient.html",

                nurse=nurse_profile,

                occupied_beds=occupied_beds,

                available_beds=available_beds,

                error=(
                    "You can only transfer patients "
                    "to beds in your assigned ward."
                )
            )

        # -----------------------------------------------
        # Validate current bed
        # -----------------------------------------------

        if current_bed.status != "Occupied":

            return render_template(
                "nurse/transfer_patient.html",

                nurse=nurse_profile,

                occupied_beds=occupied_beds,

                available_beds=available_beds,

                error=(
                    "The current bed is not occupied."
                )
            )

        # -----------------------------------------------
        # Make sure current bed belongs to nurse's ward
        # -----------------------------------------------

        if current_bed.ward_id != nurse_profile.ward_id:

            return render_template(
                "nurse/transfer_patient.html",

                nurse=nurse_profile,

                occupied_beds=occupied_beds,

                available_beds=available_beds,

                error=(
                    "You can only transfer patients "
                    "from beds in your assigned ward."
                )
            )

        # -----------------------------------------------
        # Validate new bed
        # -----------------------------------------------

        if new_bed.status != "Available":

            return render_template(
                "nurse/transfer_patient.html",

                nurse=nurse_profile,

                occupied_beds=occupied_beds,

                available_beds=available_beds,

                error=(
                    "The selected new bed is "
                    "not available."
                )
            )

        # -----------------------------------------------
        # Make sure both beds are different
        # -----------------------------------------------

        if current_bed.id == new_bed.id:

            return render_template(
                "nurse/transfer_patient.html",

                nurse=nurse_profile,

                occupied_beds=occupied_beds,

                available_beds=available_beds,

                error=(
                    "Current bed and new bed "
                    "cannot be the same."
                )
            )

        # -----------------------------------------------
        # Get patient from current bed
        # -----------------------------------------------

        patient_id = current_bed.patient_id

        if not patient_id:

            return render_template(
                "nurse/transfer_patient.html",

                nurse=nurse_profile,

                occupied_beds=occupied_beds,

                available_beds=available_beds,

                error=(
                    "No patient is assigned "
                    "to the current bed."
                )
            )

        # -----------------------------------------------
        # Transfer patient
        # -----------------------------------------------

        new_bed.patient_id = patient_id

        new_bed.assigned_nurse_id = (
            nurse_profile.nurse_id
        )

        new_bed.status = "Occupied"

        # -----------------------------------------------
        # Release old bed
        # -----------------------------------------------

        current_bed.patient_id = None

        current_bed.assigned_nurse_id = None

        current_bed.status = "Available"

        # -----------------------------------------------
        # Save changes
        # -----------------------------------------------

        db.session.commit()

        return redirect(
            url_for(
                "nurse.nurse_dashboard"
            )
        )

    # -----------------------------------------------------
    # Show transfer page
    # -----------------------------------------------------

    return render_template(
        "nurse/transfer_patient.html",

        nurse=nurse_profile,

        occupied_beds=occupied_beds,

        available_beds=available_beds
    )


# =========================================================
# RECORD VITAL SIGNS
# =========================================================

@nurse.route(
    "/nurse/vitals/<int:patient_id>",
    methods=["GET", "POST"]
)
def record_vitals(patient_id):

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is Nurse
    if session.get("role_name") != "Nurse":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get logged-in nurse
    user = User.query.get(
        session["user_id"]
    )

    if not user:

        session.clear()

        return redirect(
            url_for("auth.staff_login")
        )

    # Find nurse profile
    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found.",
            404
        )

    # Find patient
    patient = Patient.query.get_or_404(
        patient_id
    )

    # -----------------------------------------
    # SAVE VITAL SIGNS
    # -----------------------------------------

    if request.method == "POST":

        vital = VitalSign(

            patient_id=patient.patient_id,

            nurse_id=nurse_profile.nurse_id,

            blood_pressure=request.form[
                "blood_pressure"
            ],

            temperature=request.form[
                "temperature"
            ],

            pulse_rate=request.form[
                "pulse_rate"
            ],

            respiratory_rate=request.form[
                "respiratory_rate"
            ],

            spo2=request.form[
                "spo2"
            ],

            notes=request.form[
                "notes"
            ]
        )

        db.session.add(vital)

        db.session.commit()

        return redirect(
            url_for(
                "nurse.view_patient",
                id=patient.id
            )
        )

    # -----------------------------------------
    # GET PREVIOUS VITAL SIGNS
    # -----------------------------------------

    vital_signs = VitalSign.query.filter_by(
        patient_id=patient.patient_id
    ).order_by(
        VitalSign.recorded_at.desc()
    ).all()

    return render_template(
        "nurse/vitals.html",

        patient=patient,

        nurse=nurse_profile,

        vital_signs=vital_signs
    )


# =========================================================
# NURSING NOTES
# =========================================================

@nurse.route(
    "/nurse/notes/<int:patient_id>",
    methods=["GET", "POST"]
)
def nursing_notes(patient_id):

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is Nurse
    if session.get("role_name") != "Nurse":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get logged-in user
    user = User.query.get(
        session["user_id"]
    )

    if not user:

        session.clear()

        return redirect(
            url_for("auth.staff_login")
        )

    # Find nurse profile
    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found.",
            404
        )

    # Find patient
    patient = Patient.query.get_or_404(
        patient_id
    )

    # -----------------------------------------
    # SAVE NURSING NOTE
    # -----------------------------------------

    if request.method == "POST":

        note = request.form["note"].strip()

        if note:

            nursing_note = NursingNote(

                patient_id=patient.patient_id,

                nurse_id=nurse_profile.nurse_id,

                note=note
            )

            db.session.add(
                nursing_note
            )

            db.session.commit()

        return redirect(
            url_for(
                "nurse.nursing_notes",
                patient_id=patient.id
            )
        )

    # -----------------------------------------
    # GET NOTE HISTORY
    # -----------------------------------------

    notes = NursingNote.query.filter_by(
        patient_id=patient.patient_id
    ).order_by(
        NursingNote.recorded_at.desc()
    ).all()

    return render_template(
        "nurse/nursing_notes.html",

        patient=patient,

        nurse=nurse_profile,

        notes=notes
    )


# =========================================================
# MEDICATION ADMINISTRATION
# =========================================================

@nurse.route(
    "/nurse/medications/<int:patient_id>",
    methods=["GET", "POST"]
)
def medication_administration(patient_id):

    # Check login
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Make sure logged-in user is Nurse
    if session.get("role_name") != "Nurse":
        return redirect(
            url_for("auth.staff_login")
        )

    # Get logged-in user
    user = User.query.get(
        session["user_id"]
    )

    if not user:

        session.clear()

        return redirect(
            url_for("auth.staff_login")
        )

    # Find nurse profile
    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found.",
            404
        )

    # Find patient
    patient = Patient.query.get_or_404(
        patient_id
    )

    # Get patient's prescriptions
    prescriptions = Prescription.query.filter_by(
        patient_id=patient.patient_id
    ).all()

    # -----------------------------------------
    # SAVE ADMINISTRATION
    # -----------------------------------------

    if request.method == "POST":

        prescription_id = request.form[
            "prescription_id"
        ]

        status = request.form[
            "administration_status"
        ]

        notes = request.form[
            "notes"
        ].strip()

        # Find selected prescription
        prescription = Prescription.query.filter_by(
            prescription_id=prescription_id,
            patient_id=patient.patient_id
        ).first()

        if not prescription:

            return (
                "Prescription not found.",
                404
            )

        medication = MedicationAdministration(

            patient_id=patient.patient_id,

            prescription_id=prescription.prescription_id,

            nurse_id=nurse_profile.nurse_id,

            medicine_name=prescription.medicine_name,

            dosage=prescription.dosage,

            administration_status=status,

            notes=notes
        )

        db.session.add(
            medication
        )

        db.session.commit()

        return redirect(
            url_for(
                "nurse.medication_administration",
                patient_id=patient.id
            )
        )

    # -----------------------------------------
    # PREVIOUS ADMINISTRATION HISTORY
    # -----------------------------------------

    administrations = (
        MedicationAdministration.query
        .filter_by(
            patient_id=patient.patient_id
        )
        .order_by(
            MedicationAdministration.administered_at.desc()
        )
        .all()
    )

    return render_template(
        "nurse/medication_administration.html",

        patient=patient,

        nurse=nurse_profile,

        prescriptions=prescriptions,

        administrations=administrations
    )


# =========================================================
# SHIFT HANDOVER
# =========================================================

@nurse.route(
    "/nurse/handover/<int:patient_id>",
    methods=["GET", "POST"]
)
def shift_handover(patient_id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Make sure logged-in user is a Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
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
    # Find nurse profile
    # -----------------------------------------------------

    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found.",
            404
        )

    # -----------------------------------------------------
    # Find patient
    # -----------------------------------------------------

    patient = Patient.query.get_or_404(
        patient_id
    )

    # -----------------------------------------------------
    # Save handover
    # -----------------------------------------------------

    if request.method == "POST":

        shift = request.form["shift"]

        condition = request.form[
            "condition"
        ].strip()

        observations = request.form[
            "observations"
        ].strip()

        pending_care = request.form[
            "pending_care"
        ].strip()

        special_instructions = request.form[
            "special_instructions"
        ].strip()

        # -----------------------------------------------
        # Validate condition
        # -----------------------------------------------

        if not condition:

            return render_template(
                "nurse/handover.html",

                patient=patient,

                nurse=nurse_profile,

                error=(
                    "Please enter the patient's "
                    "current condition."
                )
            )

        # -----------------------------------------------
        # Create handover record
        # -----------------------------------------------

        handover = ShiftHandover(

            patient_id=patient.patient_id,

            nurse_id=nurse_profile.nurse_id,

            shift=shift,

            condition=condition,

            observations=observations,

            pending_care=pending_care,

            special_instructions=special_instructions
        )

        db.session.add(handover)

        db.session.commit()

        return redirect(
            url_for(
                "nurse.shift_handover",
                patient_id=patient.id
            )
        )

    # -----------------------------------------------------
    # Get previous handovers
    # -----------------------------------------------------

    handovers = ShiftHandover.query.filter_by(
        patient_id=patient.patient_id
    ).order_by(
        ShiftHandover.handover_time.desc()
    ).all()

    return render_template(
        "nurse/handover.html",

        patient=patient,

        nurse=nurse_profile,

        handovers=handovers
    )


# =========================================================
# GENERATE BILL ID
# =========================================================

def generate_bill_id():

    last_bill = Bill.query.order_by(
        Bill.id.desc()
    ).first()

    if last_bill:

        number = last_bill.id + 1

    else:

        number = 1

    return f"B{number:03d}"


# =========================================================
# DISCHARGE PATIENT
# =========================================================

@nurse.route(
    "/nurse/discharge/<int:patient_id>",
    methods=["GET", "POST"]
)
def discharge_patient(patient_id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Make sure logged-in user is a Nurse
    # -----------------------------------------------------

    if session.get("role_name") != "Nurse":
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
    # Find nurse profile
    # -----------------------------------------------------

    nurse_profile = Nurse.query.filter_by(
        email=user.email
    ).first()

    if not nurse_profile:

        return (
            "Nurse profile not found.",
            404
        )

    # -----------------------------------------------------
    # Get patient
    # -----------------------------------------------------

    patient = Patient.query.get_or_404(
        patient_id
    )

    # -----------------------------------------------------
    # Find current occupied bed
    # -----------------------------------------------------

    bed = Bed.query.filter_by(
        patient_id=patient.patient_id,
        status="Occupied"
    ).first()

    if not bed:

        return (
            "This patient is not currently assigned "
            "to an occupied bed.",
            400
        )

    # -----------------------------------------------------
    # Handle discharge
    # -----------------------------------------------------

    if request.method == "POST":

        discharge_reason = request.form[
            "discharge_reason"
        ].strip()

        discharge_notes = request.form[
            "discharge_notes"
        ].strip()

        # -------------------------------------------------
        # Validate discharge reason
        # -------------------------------------------------

        if not discharge_reason:

            return render_template(
                "nurse/discharge.html",

                patient=patient,

                bed=bed,

                nurse=nurse_profile,

                error=(
                    "Please enter a discharge reason."
                )
            )

        # =================================================
        # FIND CURRENT ADMISSION
        # =================================================

        admission = Admission.query.filter_by(
            patient_id=patient.patient_id,
            status="Admitted"
        ).first()

        if not admission:

            return render_template(
                "nurse/discharge.html",

                patient=patient,

                bed=bed,

                nurse=nurse_profile,

                error=(
                    "Active admission record not found."
                )
            )

        # =================================================
        # DISCHARGE DATE
        # =================================================

        discharge_date = datetime.utcnow()

        # =================================================
        # CALCULATE LENGTH OF STAY
        # =================================================

        admission_date = admission.admission_date

        stay_days = (
            discharge_date.date()
            - admission_date.date()
        ).days

        # -------------------------------------------------
        # Minimum one day charge
        # -------------------------------------------------

        if stay_days < 1:

            stay_days = 1

        # =================================================
        # FIND WARD
        # =================================================

        ward = Ward.query.get(
            bed.ward_id
        )

        if not ward:

            return render_template(
                "nurse/discharge.html",

                patient=patient,

                bed=bed,

                nurse=nurse_profile,

                error=(
                    "Ward information not found."
                )
            )

        # =================================================
        # FIND ACTIVE BED CHARGE
        # =================================================

        bed_charge_record = Charge.query.filter_by(
            charge_type="Bed",
            status="Active"
        ).first()

        if not bed_charge_record:

            return render_template(
                "nurse/discharge.html",

                patient=patient,

                bed=bed,

                nurse=nurse_profile,

                error=(
                    "No active bed charge has been "
                    "configured by the administrator."
                )
            )

        # =================================================
        # GET BED RATE
        # =================================================

        bed_rate = float(
            bed_charge_record.amount
        )

        # =================================================
        # CALCULATE TOTAL BED CHARGE
        # =================================================

        total_bed_charge = (
            bed_rate * stay_days
        )

        # =================================================
        # GENERATE BILL ID
        # =================================================

        bill_id = generate_bill_id()

        # =================================================
        # CREATE BILL
        # =================================================

        bill = Bill(

            bill_id=bill_id,

            patient_id=patient.patient_id,

            appointment_id=None,

            bill_date=discharge_date.date(),

            consultation_charge=0,

            pharmacy_charge=0,

            laboratory_charge=0,

            radiology_charge=0,

            bed_charge=total_bed_charge,

            bed_days=stay_days,

            other_charge=0,

            total_amount=total_bed_charge,

            payment_status="Pending",

            payment_method=None,

            remarks=(
                f"Bed charge for {stay_days} day(s). "
                f"Rate: ₹{bed_rate}/day. "
                f"Ward: {ward.ward_name}."
            )
        )

        db.session.add(
            bill
        )

        # =================================================
        # CREATE DISCHARGE RECORD
        # =================================================

        discharge = Discharge(

            patient_id=patient.patient_id,

            bed_id=bed.bed_id,

            nurse_id=nurse_profile.nurse_id,

            discharge_reason=discharge_reason,

            discharge_notes=discharge_notes,

            status="Discharged"
        )

        db.session.add(
            discharge
        )

        # =================================================
        # UPDATE ADMISSION
        # =================================================

        admission.status = "Discharged"

        admission.discharge_date = (
            discharge_date
        )

        # =================================================
        # RELEASE BED
        # =================================================

        bed.patient_id = None

        bed.assigned_nurse_id = None

        bed.status = "Available"

        # =================================================
        # SAVE EVERYTHING
        # =================================================

        db.session.commit()

        # =================================================
        # RETURN TO NURSE DASHBOARD
        # =================================================

        return redirect(
            url_for(
                "nurse.nurse_dashboard"
            )
        )

    # =====================================================
    # SHOW DISCHARGE PAGE
    # =====================================================

    return render_template(
        "nurse/discharge.html",

        patient=patient,

        bed=bed,

        nurse=nurse_profile
    )


# =========================================================
# ADMIN - NURSE MANAGEMENT
# =========================================================

@nurse.route("/nurse/manage")
def manage_nurses():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get all nurses
    # -----------------------------------------------------

    nurses = Nurse.query.order_by(
        Nurse.id.desc()
    ).all()

    return render_template(
        "nurse/manage_nurses.html",
        nurses=nurses
    )


# =========================================================
# ADMIN - EDIT NURSE / ASSIGN WARD
# =========================================================

@nurse.route(
    "/nurse/manage/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_nurse(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get nurse
    # -----------------------------------------------------

    nurse_record = Nurse.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Get active wards
    # -----------------------------------------------------

    wards = Ward.query.filter_by(
        status="Active"
    ).order_by(
        Ward.ward_name
    ).all()

    # -----------------------------------------------------
    # Handle update
    # -----------------------------------------------------

    if request.method == "POST":

        ward_id = request.form.get(
            "ward_id"
        )

        # -------------------------------------------------
        # Remove ward assignment
        # -------------------------------------------------

        if not ward_id:

            nurse_record.ward_id = None

        else:

            # ---------------------------------------------
            # Find selected ward
            # ---------------------------------------------

            ward = Ward.query.filter_by(
                id=ward_id,
                status="Active"
            ).first()

            if not ward:

                return render_template(
                    "nurse/edit_nurse.html",

                    nurse=nurse_record,

                    wards=wards,

                    error="Selected ward not found."
                )

            # ---------------------------------------------
            # Assign ward
            # ---------------------------------------------

            nurse_record.ward_id = ward.id

        # -------------------------------------------------
        # Save
        # -------------------------------------------------

        db.session.commit()

        return redirect(
            url_for(
                "nurse.manage_nurses"
            )
        )

    # -----------------------------------------------------
    # GET
    # -----------------------------------------------------

    return render_template(
        "nurse/edit_nurse.html",

        nurse=nurse_record,

        wards=wards
    )