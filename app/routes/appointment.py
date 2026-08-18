from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from datetime import datetime, date

from app.models.appointment import Appointment
from app.models.user import User
from app.models.doctor import Doctor
from app.models.patient import Patient
from app.models.doctor_schedule import DoctorSchedule
from app.models.doctor_holiday import DoctorHoliday
from app.models.billing import Bill

from app.database import db


appointment = Blueprint(
    "appointment",
    __name__
)


# =========================================================
# GENERATE APPOINTMENT ID
# =========================================================

def generate_appointment_id():

    last_appointment = Appointment.query.order_by(
        Appointment.id.desc()
    ).first()

    if not last_appointment:
        number = 1
    else:
        number = last_appointment.id + 1

    return f"AP{number:03d}"


# =========================================================
# CHECK DOCTOR AVAILABILITY
# =========================================================

def check_doctor_availability(
    doctor_id,
    appointment_date,
    appointment_time,
    exclude_appointment_id=None
):

    # -----------------------------------------------------
    # Find doctor
    # -----------------------------------------------------

    doctor = Doctor.query.filter_by(
        doctor_id=doctor_id
    ).first()

    if not doctor:
        return False, "Doctor not found."

    # -----------------------------------------------------
    # Do not allow past dates
    # -----------------------------------------------------

    if appointment_date < date.today():

        return False, (
            "Appointment date cannot be in the past."
        )

    # -----------------------------------------------------
    # Check doctor holiday
    # -----------------------------------------------------

    holiday = DoctorHoliday.query.filter_by(
        doctor_id=doctor_id,
        holiday_date=appointment_date
    ).first()

    if holiday:

        reason = holiday.reason or (
            "Doctor is unavailable."
        )

        return False, (
            "Doctor is unavailable on this date. "
            f"Reason: {reason}"
        )

    # -----------------------------------------------------
    # Get weekday
    # -----------------------------------------------------

    day_name = appointment_date.strftime("%A")

    # -----------------------------------------------------
    # Find weekly schedule
    # -----------------------------------------------------

    schedule = DoctorSchedule.query.filter_by(
        doctor_id=doctor_id,
        day_of_week=day_name
    ).first()

    # -----------------------------------------------------
    # No schedule / unavailable
    # -----------------------------------------------------

    if not schedule or not schedule.is_available:

        return False, (
            f"Doctor is not available on {day_name}."
        )

    # -----------------------------------------------------
    # Check working hours
    # -----------------------------------------------------

    if (
        not schedule.start_time
        or not schedule.end_time
    ):

        return False, (
            "Doctor working hours are not configured."
        )

    # -----------------------------------------------------
    # Check time is inside working hours
    # -----------------------------------------------------

    if (
        appointment_time < schedule.start_time
        or appointment_time > schedule.end_time
    ):

        start = schedule.start_time.strftime(
            "%I:%M %p"
        )

        end = schedule.end_time.strftime(
            "%I:%M %p"
        )

        return False, (
            "Please select a time between "
            f"{start} and {end}."
        )

    # -----------------------------------------------------
    # Check doctor slot
    # -----------------------------------------------------

    query = Appointment.query.filter(
        Appointment.doctor_id == doctor_id,

        Appointment.appointment_date == appointment_date,

        Appointment.appointment_time == appointment_time,

        Appointment.status.in_([
            "Pending",
            "Awaiting Patient Confirmation",
            "Confirmed",
            "Scheduled"
        ])
    )

    # -----------------------------------------------------
    # IMPORTANT:
    # When editing/rescheduling an existing appointment,
    # exclude that same appointment from the search.
    # -----------------------------------------------------

    if exclude_appointment_id is not None:

        query = query.filter(
            Appointment.id != exclude_appointment_id
        )

    existing_appointment = query.first()

    if existing_appointment:

        return False, (
            "This doctor is already booked "
            "at this date and time."
        )

    # -----------------------------------------------------
    # Available
    # -----------------------------------------------------

    return True, None


# =========================================================
# CHECK PATIENT ACTIVE APPOINTMENT
# =========================================================

def patient_has_active_appointment(patient_id):

    active_statuses = [
        "Pending",
        "Awaiting Patient Confirmation",
        "Confirmed",
        "Scheduled"
    ]

    existing = Appointment.query.filter(
        Appointment.patient_id == patient_id,
        Appointment.status.in_(active_statuses)
    ).first()

    return existing


# =========================================================
# ADMIN / GENERAL APPOINTMENTS
# =========================================================

@appointment.route("/appointments")
def appointments():

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    appointments = Appointment.query.order_by(
        Appointment.id.desc()
    ).all()

    return render_template(
        "appointment/appointments.html",
        appointments=appointments
    )


# =========================================================
# DOCTOR APPOINTMENTS
# =========================================================

@appointment.route("/doctor/appointments")
def doctor_appointments():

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
    # Find doctor profile
    # -----------------------------------------------------

    doctor = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor:

        return (
            "Doctor profile not found.",
            404
        )

    # -----------------------------------------------------
    # Doctor sees ONLY receptionist-confirmed
    # appointments and completed appointments.
    # -----------------------------------------------------

    appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.doctor_id,
        Appointment.status.in_([
            "Confirmed",
            "Completed"
        ])
    ).order_by(
        Appointment.appointment_date,
        Appointment.appointment_time
    ).all()

    return render_template(
        "appointment/doctor_appointments.html",
        appointments=appointments
    )


# =========================================================
# PATIENT APPOINTMENTS
# =========================================================

@appointment.route("/patient/appointments")
def patient_appointments():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get user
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
    # Find patient
    # -----------------------------------------------------

    patient = Patient.query.filter_by(
        user_id=user.id
    ).first()

    if not patient:

        return (
            "Patient profile not found.",
            404
        )

    # -----------------------------------------------------
    # Get patient's appointments
    # -----------------------------------------------------

    appointments = Appointment.query.filter_by(
        patient_id=patient.patient_id
    ).order_by(
        Appointment.id.desc()
    ).all()

    return render_template(
        "appointment/patient_appointments.html",
        appointments=appointments
    )


# =========================================================
# PATIENT BOOK APPOINTMENT
# =========================================================

@appointment.route(
    "/patient/appointments/book",
    methods=["GET", "POST"]
)
def patient_book_appointment():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get user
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
    # Find patient
    # -----------------------------------------------------

    patient = Patient.query.filter_by(
        user_id=user.id
    ).first()

    if not patient:

        return (
            "Patient profile not found.",
            404
        )

    # -----------------------------------------------------
    # Get doctors
    # -----------------------------------------------------

    doctors = Doctor.query.all()

    # -----------------------------------------------------
    # Handle booking
    # -----------------------------------------------------

    if request.method == "POST":

        # -------------------------------------------------
        # IMPORTANT:
        # One patient can have only one active appointment.
        # -------------------------------------------------

        existing_patient_appointment = (
            patient_has_active_appointment(
                patient.patient_id
            )
        )

        if existing_patient_appointment:

            return render_template(
                "appointment/book_appointment.html",
                patient=patient,
                doctors=doctors,
                error=(
                    "You already have an active appointment. "
                    "Please complete or cancel it before "
                    "booking another appointment."
                )
            )

        # -------------------------------------------------
        # Read form
        # -------------------------------------------------

        doctor_id = request.form[
            "doctor_id"
        ]

        try:

            appointment_date = datetime.strptime(
                request.form["appointment_date"],
                "%Y-%m-%d"
            ).date()

            appointment_time = datetime.strptime(
                request.form["appointment_time"],
                "%H:%M"
            ).time()

        except ValueError:

            return render_template(
                "appointment/book_appointment.html",
                patient=patient,
                doctors=doctors,
                error="Invalid appointment date or time."
            )

        reason = request.form[
            "reason"
        ].strip()

        # -------------------------------------------------
        # Check doctor availability
        #
        # IMPORTANT:
        # No exclude_appointment_id here because this is
        # a BRAND-NEW appointment.
        # -------------------------------------------------

        available, error = check_doctor_availability(
            doctor_id,
            appointment_date,
            appointment_time
        )

        if not available:

            return render_template(
                "appointment/book_appointment.html",
                patient=patient,
                doctors=doctors,
                error=error
            )

        # -------------------------------------------------
        # Generate appointment ID
        # -------------------------------------------------

        appointment_id = generate_appointment_id()

        # -------------------------------------------------
        # Create Pending appointment
        # -------------------------------------------------

        new_appointment = Appointment(

            appointment_id=appointment_id,

            patient_id=patient.patient_id,

            doctor_id=doctor_id,

            appointment_date=appointment_date,

            appointment_time=appointment_time,

            reason=reason,

            status="Pending"
        )

        db.session.add(
            new_appointment
        )

        # -------------------------------------------------
        # IMPORTANT:
        # Consultation fee is NOT generated here.
        #
        # It will be generated when the doctor completes
        # the consultation.
        # -------------------------------------------------

        db.session.commit()

        return redirect(
            url_for(
                "appointment.patient_appointments"
            )
        )

    # -----------------------------------------------------
    # Show booking form
    # -----------------------------------------------------

    return render_template(
        "appointment/book_appointment.html",
        patient=patient,
        doctors=doctors
    )


# =========================================================
# RECEPTIONIST / ADMIN ADD APPOINTMENT
# =========================================================

@appointment.route(
    "/appointments/add",
    methods=["GET", "POST"]
)
def add_appointment():

    if request.method == "POST":

        patient_id = request.form[
            "patient_id"
        ]

        doctor_id = request.form[
            "doctor_id"
        ]

        try:

            appointment_date = datetime.strptime(
                request.form["appointment_date"],
                "%Y-%m-%d"
            ).date()

            appointment_time = datetime.strptime(
                request.form["appointment_time"],
                "%H:%M"
            ).time()

        except ValueError:

            return render_template(
                "appointment/add_appointment.html",
                error="Invalid date or time."
            )

        reason = request.form[
            "reason"
        ].strip()

        status = request.form[
            "status"
        ]

        # -------------------------------------------------
        # Check doctor availability
        # -------------------------------------------------

        available, error = check_doctor_availability(
            doctor_id,
            appointment_date,
            appointment_time
        )

        if not available:

            return render_template(
                "appointment/add_appointment.html",
                error=error
            )

        # -------------------------------------------------
        # Generate ID
        # -------------------------------------------------

        appointment_id = generate_appointment_id()

        # -------------------------------------------------
        # Create appointment
        # -------------------------------------------------

        new_appointment = Appointment(

            appointment_id=appointment_id,

            patient_id=patient_id,

            doctor_id=doctor_id,

            appointment_date=appointment_date,

            appointment_time=appointment_time,

            reason=reason,

            status=status
        )

        db.session.add(
            new_appointment
        )

        db.session.commit()

        return redirect(
            url_for(
                "appointment.appointments"
            )
        )

    return render_template(
        "appointment/add_appointment.html"
    )


# =========================================================
# RECEPTIONIST CONFIRM REQUESTED TIME
# =========================================================

@appointment.route(
    "/appointments/confirm/<int:id>"
)
def confirm_appointment(id):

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

    if session.get("role_name") != "Receptionist":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get appointment
    # -----------------------------------------------------

    appointment_record = Appointment.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Only Pending appointments can be accepted
    # -----------------------------------------------------

    if appointment_record.status != "Pending":

        return redirect(
            url_for(
                "receptionist.receptionist_dashboard"
            )
        )

    # -----------------------------------------------------
    # Re-check availability
    # -----------------------------------------------------

    available, error = check_doctor_availability(

        appointment_record.doctor_id,

        appointment_record.appointment_date,

        appointment_record.appointment_time,

        exclude_appointment_id=appointment_record.id
    )

    if not available:

        return render_template(

            "receptionist/dashboard.html",

            patients=Patient.query.all(),

            doctors=Doctor.query.all(),

            appointments=Appointment.query.order_by(
                Appointment.id.desc()
            ).all(),

            error=(
                "Appointment cannot be confirmed: "
                + error
            )
        )

    # -----------------------------------------------------
    # Receptionist accepts requested slot.
    #
    # Patient must now confirm.
    # -----------------------------------------------------

    appointment_record.status = (
        "Awaiting Patient Confirmation"
    )

    db.session.commit()

    return redirect(
        url_for(
            "receptionist.receptionist_dashboard"
        )
    )


# =========================================================
# REJECT APPOINTMENT
# =========================================================

@appointment.route(
    "/appointments/reject/<int:id>"
)
def reject_appointment(id):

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

    if session.get("role_name") != "Receptionist":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get appointment
    # -----------------------------------------------------

    appointment_record = Appointment.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Reject only Pending requests
    # -----------------------------------------------------

    if appointment_record.status == "Pending":

        appointment_record.status = "Rejected"

        db.session.commit()

    return redirect(
        url_for(
            "receptionist.receptionist_dashboard"
        )
    )


# =========================================================
# RESCHEDULE APPOINTMENT
# =========================================================

@appointment.route(
    "/appointments/reschedule/<int:id>",
    methods=["GET", "POST"]
)
def reschedule_appointment(id):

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

    if session.get("role_name") != "Receptionist":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get appointment
    # -----------------------------------------------------

    appointment_record = Appointment.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Only these statuses can be rescheduled
    # -----------------------------------------------------

    if appointment_record.status not in [
        "Pending",
        "Awaiting Patient Confirmation"
    ]:

        return redirect(
            url_for(
                "receptionist.receptionist_dashboard"
            )
        )

    doctors = Doctor.query.all()

    # -----------------------------------------------------
    # Handle reschedule
    # -----------------------------------------------------

    if request.method == "POST":

        doctor_id = request.form[
            "doctor_id"
        ]

        try:

            appointment_date = datetime.strptime(
                request.form["appointment_date"],
                "%Y-%m-%d"
            ).date()

            appointment_time = datetime.strptime(
                request.form["appointment_time"],
                "%H:%M"
            ).time()

        except ValueError:

            return render_template(
                "appointment/reschedule_appointment.html",

                appointment=appointment_record,

                doctors=doctors,

                error="Invalid date or time."
            )

        # -------------------------------------------------
        # Check availability
        #
        # IMPORTANT:
        # Exclude the appointment currently being
        # rescheduled.
        # -------------------------------------------------

        available, error = check_doctor_availability(

            doctor_id,

            appointment_date,

            appointment_time,

            exclude_appointment_id=appointment_record.id
        )

        if not available:

            return render_template(
                "appointment/reschedule_appointment.html",

                appointment=appointment_record,

                doctors=doctors,

                error=error
            )

        # -------------------------------------------------
        # Update appointment
        # -------------------------------------------------

        appointment_record.doctor_id = doctor_id

        appointment_record.appointment_date = (
            appointment_date
        )

        appointment_record.appointment_time = (
            appointment_time
        )

        # -------------------------------------------------
        # Patient must confirm the new appointment
        # -------------------------------------------------

        appointment_record.status = (
            "Awaiting Patient Confirmation"
        )

        db.session.commit()

        return redirect(
            url_for(
                "receptionist.receptionist_dashboard"
            )
        )

    # -----------------------------------------------------
    # Show reschedule form
    # -----------------------------------------------------

    return render_template(
        "appointment/reschedule_appointment.html",

        appointment=appointment_record,

        doctors=doctors
    )


# =========================================================
# PATIENT CONFIRM APPOINTMENT
# =========================================================

@appointment.route(
    "/patient/appointments/confirm/<int:id>"
)
def patient_confirm_appointment(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get user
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
    # Find patient
    # -----------------------------------------------------

    patient = Patient.query.filter_by(
        user_id=user.id
    ).first()

    if not patient:

        return (
            "Patient profile not found.",
            404
        )

    # -----------------------------------------------------
    # Get appointment
    # -----------------------------------------------------

    appointment_record = Appointment.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Security
    # -----------------------------------------------------

    if appointment_record.patient_id != patient.patient_id:

        return (
            "You are not authorized to confirm "
            "this appointment.",
            403
        )

    # -----------------------------------------------------
    # Patient confirmation
    # -----------------------------------------------------

    if appointment_record.status == (
        "Awaiting Patient Confirmation"
    ):

        # Re-check availability one final time

        available, error = check_doctor_availability(

            appointment_record.doctor_id,

            appointment_record.appointment_date,

            appointment_record.appointment_time,

            exclude_appointment_id=appointment_record.id
        )

        if not available:

            return (
                "Appointment is no longer available: "
                + error,
                409
            )

        appointment_record.status = "Confirmed"

        db.session.commit()

    return redirect(
        url_for(
            "appointment.patient_appointments"
        )
    )


# =========================================================
# PATIENT CANCEL APPOINTMENT
# =========================================================

@appointment.route(
    "/patient/appointments/cancel/<int:id>"
)
def patient_cancel_appointment(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Patient
    # -----------------------------------------------------

    if session.get("role_name") != "Patient":

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get user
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
    # Find patient
    # -----------------------------------------------------

    patient = Patient.query.filter_by(
        user_id=user.id
    ).first()

    if not patient:

        return (
            "Patient profile not found.",
            404
        )

    # -----------------------------------------------------
    # Get appointment
    # -----------------------------------------------------

    appointment_record = Appointment.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Security
    # -----------------------------------------------------

    if appointment_record.patient_id != patient.patient_id:

        return (
            "You are not authorized to cancel "
            "this appointment.",
            403
        )

    # -----------------------------------------------------
    # Patient can cancel before completion
    # -----------------------------------------------------

    if appointment_record.status in [
        "Pending",
        "Awaiting Patient Confirmation",
        "Confirmed"
    ]:

        appointment_record.status = "Cancelled"

        db.session.commit()

    return redirect(
        url_for(
            "appointment.patient_appointments"
        )
    )


# =========================================================
# DOCTOR COMPLETE CONSULTATION
# =========================================================

@appointment.route(
    "/appointments/complete/<int:id>"
)
def complete_consultation(id):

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
    # Find doctor
    # -----------------------------------------------------

    doctor = Doctor.query.filter_by(
        email=user.email
    ).first()

    if not doctor:

        return (
            "Doctor profile not found.",
            404
        )

    # -----------------------------------------------------
    # Get appointment
    # -----------------------------------------------------

    appointment_record = Appointment.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Security:
    # Appointment must belong to this doctor
    # -----------------------------------------------------

    if appointment_record.doctor_id != doctor.doctor_id:

        return (
            "You are not authorized to complete "
            "this appointment.",
            403
        )

    # -----------------------------------------------------
    # Only confirmed appointments can be completed
    # -----------------------------------------------------

    if appointment_record.status != "Confirmed":

        return redirect(
            url_for(
                "appointment.doctor_appointments"
            )
        )

    # -----------------------------------------------------
    # Mark appointment completed
    # -----------------------------------------------------

    appointment_record.status = "Completed"

    # -----------------------------------------------------
    # Find existing bill
    # -----------------------------------------------------

    bill = Bill.query.filter_by(
        appointment_id=appointment_record.appointment_id
    ).first()

    # -----------------------------------------------------
    # Consultation fee
    # -----------------------------------------------------

    consultation_fee = doctor.consultation_fee or 0

    # -----------------------------------------------------
    # Create bill ONLY when consultation is completed
    # -----------------------------------------------------

    if not bill:

        last_bill = Bill.query.order_by(
            Bill.id.desc()
        ).first()

        if last_bill:

            bill_number = last_bill.id + 1

        else:

            bill_number = 1

        bill_id = f"B{bill_number:03d}"

        bill = Bill(

            bill_id=bill_id,

            patient_id=appointment_record.patient_id,

            appointment_id=appointment_record.appointment_id,

            bill_date=appointment_record.appointment_date,

            consultation_charge=consultation_fee,

            pharmacy_charge=0,

            laboratory_charge=0,

            radiology_charge=0,

            other_charge=0,

            total_amount=consultation_fee,

            payment_status="Pending",

            payment_method=None,

            remarks="Consultation charge"
        )

        db.session.add(bill)

    else:

        # -------------------------------------------------
        # Existing bill:
        # Do not create another bill.
        # -------------------------------------------------

        if not bill.consultation_charge:

            bill.consultation_charge = consultation_fee

        # -------------------------------------------------
        # Recalculate total correctly
        # -------------------------------------------------

        bill.total_amount = (

            (bill.consultation_charge or 0)

            + (bill.pharmacy_charge or 0)

            + (bill.laboratory_charge or 0)

            + (bill.radiology_charge or 0)

            + (bill.other_charge or 0)
        )

    # -----------------------------------------------------
    # Save everything
    # -----------------------------------------------------

    db.session.commit()

    # -----------------------------------------------------
    # Return to doctor appointments
    # -----------------------------------------------------

    return redirect(
        url_for(
            "appointment.doctor_appointments"
        )
    )


# =========================================================
# EDIT APPOINTMENT
# =========================================================

@appointment.route(
    "/appointments/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_appointment(id):

    appointment_record = Appointment.query.get_or_404(
        id
    )

    if request.method == "POST":

        appointment_record.patient_id = (
            request.form["patient_id"]
        )

        appointment_record.doctor_id = (
            request.form["doctor_id"]
        )

        appointment_record.appointment_date = (
            request.form["appointment_date"]
        )

        appointment_record.appointment_time = (
            request.form["appointment_time"]
        )

        appointment_record.reason = (
            request.form["reason"]
        )

        appointment_record.status = (
            request.form["status"]
        )

        db.session.commit()

        return redirect(
            url_for(
                "appointment.appointments"
            )
        )

    return render_template(
        "appointment/edit_appointment.html",
        appointment=appointment_record
    )


# =========================================================
# DELETE APPOINTMENT
# =========================================================

@appointment.route(
    "/appointments/delete/<int:id>"
)
def delete_appointment(id):

    appointment_record = Appointment.query.get_or_404(
        id
    )

    db.session.delete(
        appointment_record
    )

    db.session.commit()

    return redirect(
        url_for(
            "appointment.appointments"
        )
    )