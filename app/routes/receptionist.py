from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from datetime import datetime

from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from app.models.admission import Admission
from app.models.doctor_schedule import DoctorSchedule
from app.models.doctor_holiday import DoctorHoliday
from app.models.admission_request import AdmissionRequest

from app.routes.appointment import check_doctor_availability

from app.database import db


receptionist = Blueprint(
    "receptionist",
    __name__
)


# ============================================================
# RECEPTIONIST DASHBOARD
# ============================================================

@receptionist.route("/receptionist/dashboard")
def receptionist_dashboard():

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get data
    # --------------------------------------------------------

    patients = Patient.query.all()

    doctors = Doctor.query.all()

    appointments = Appointment.query.order_by(
        Appointment.id.desc()
    ).all()
    admission_requests = AdmissionRequest.query.order_by(
        AdmissionRequest.id.desc()
    ).all()

    # --------------------------------------------------------
    # Dashboard
    # --------------------------------------------------------

    return render_template(
        "receptionist/dashboard.html",
        patients=patients,
        doctors=doctors,
        appointments=appointments,
        admission_requests=admission_requests

    )
# ============================================================
# APPROVE DOCTOR ADMISSION REQUEST
# ============================================================

@receptionist.route(
    "/receptionist/admission-requests/approve/<int:id>"
)
def approve_admission_request(id):

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get request
    # --------------------------------------------------------

    admission_request = AdmissionRequest.query.get_or_404(
        id
    )

    # --------------------------------------------------------
    # Request must be pending
    # --------------------------------------------------------

    if admission_request.status != "Pending":

        return redirect(
            url_for(
                "receptionist.receptionist_dashboard"
            )
        )

    # --------------------------------------------------------
    # Check whether patient is already admitted
    # --------------------------------------------------------

    existing_admission = Admission.query.filter_by(
        patient_id=admission_request.patient_id,
        status="Admitted"
    ).first()

    if existing_admission:

        admission_request.status = "Rejected"
        admission_request.processed_date = datetime.utcnow()

        db.session.commit()

        return redirect(
            url_for(
                "receptionist.receptionist_dashboard"
            )
        )

    # --------------------------------------------------------
    # Generate Admission ID
    # --------------------------------------------------------

    last_admission = Admission.query.order_by(
        Admission.id.desc()
    ).first()

    if last_admission:

        number = last_admission.id + 1

    else:

        number = 1

    admission_id = f"ADM{number:03d}"

    # --------------------------------------------------------
    # Create actual admission
    # --------------------------------------------------------

    admission = Admission(

        admission_id=admission_id,

        patient_id=admission_request.patient_id,

        doctor_id=admission_request.doctor_id,

        admission_type=admission_request.admission_type,

        reason=admission_request.reason,

        status="Admitted",

        remarks=admission_request.remarks
    )

    db.session.add(
        admission
    )

    # --------------------------------------------------------
    # Update request
    # --------------------------------------------------------

    admission_request.status = "Approved"

    admission_request.processed_date = datetime.utcnow()

    # --------------------------------------------------------
    # Save both
    # --------------------------------------------------------

    db.session.commit()

    return redirect(
        url_for(
            "receptionist.receptionist_dashboard"
        )
    )
# ============================================================
# REJECT DOCTOR ADMISSION REQUEST
# ============================================================

@receptionist.route(
    "/receptionist/admission-requests/reject/<int:id>"
)
def reject_admission_request(id):

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get request
    # --------------------------------------------------------

    admission_request = AdmissionRequest.query.get_or_404(
        id
    )

    # --------------------------------------------------------
    # Only pending requests can be rejected
    # --------------------------------------------------------

    if admission_request.status == "Pending":

        admission_request.status = "Rejected"

        admission_request.processed_date = (
            datetime.utcnow()
        )

        db.session.commit()

    return redirect(
        url_for(
            "receptionist.receptionist_dashboard"
        )
    )

# ============================================================
# RECEPTIONIST BOOK APPOINTMENT
# ============================================================

@receptionist.route(
    "/receptionist/appointments/book",
    methods=["GET", "POST"]
)
def receptionist_book_appointment():

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get patients and doctors
    # --------------------------------------------------------

    patients = Patient.query.all()

    doctors = Doctor.query.all()

    # --------------------------------------------------------
    # Handle form submission
    # --------------------------------------------------------

    if request.method == "POST":

        patient_id = request.form["patient_id"]

        doctor_id = request.form["doctor_id"]

        # ----------------------------------------------------
        # Parse date
        # ----------------------------------------------------

        try:

            appointment_date = datetime.strptime(
                request.form["appointment_date"],
                "%Y-%m-%d"
            ).date()

        except ValueError:

            return render_template(
                "receptionist/book_appointment.html",
                patients=patients,
                doctors=doctors,
                error="Invalid appointment date."
            )

        # ----------------------------------------------------
        # Parse time
        # ----------------------------------------------------

        try:

            appointment_time = datetime.strptime(
                request.form["appointment_time"],
                "%H:%M"
            ).time()

        except ValueError:

            return render_template(
                "receptionist/book_appointment.html",
                patients=patients,
                doctors=doctors,
                error="Invalid appointment time."
            )

        reason = request.form[
            "reason"
        ].strip()

        # ====================================================
        # GET PATIENT
        # ====================================================

        patient = Patient.query.filter_by(
            patient_id=patient_id
        ).first()

        if not patient:

            return render_template(
                "receptionist/book_appointment.html",
                patients=patients,
                doctors=doctors,
                error="Patient not found."
            )

        # ====================================================
        # GET DOCTOR
        # ====================================================

        doctor = Doctor.query.filter_by(
            doctor_id=doctor_id
        ).first()

        if not doctor:

            return render_template(
                "receptionist/book_appointment.html",
                patients=patients,
                doctors=doctors,
                error="Doctor not found."
            )

        # ====================================================
        # CHECK PATIENT ACTIVE APPOINTMENT
        # ====================================================

        active_statuses = [
            "Pending",
            "Awaiting Patient Confirmation",
            "Confirmed",
            "Scheduled"
        ]

        existing_patient_appointment = Appointment.query.filter(
            Appointment.patient_id == patient.patient_id,
            Appointment.status.in_(active_statuses)
        ).first()

        if existing_patient_appointment:

            return render_template(
                "receptionist/book_appointment.html",
                patients=patients,
                doctors=doctors,
                error=(
                    "This patient already has an active "
                    "appointment. The appointment must be "
                    "completed or cancelled before booking "
                    "another appointment."
                )
            )

        # ====================================================
        # CHECK DOCTOR AVAILABILITY
        # ====================================================

        available, error = check_doctor_availability(
            doctor_id,
            appointment_date,
            appointment_time
        )

        if not available:

            return render_template(
                "receptionist/book_appointment.html",
                patients=patients,
                doctors=doctors,
                error=error
            )

        # ====================================================
        # GENERATE APPOINTMENT ID
        # ====================================================

        last_appointment = Appointment.query.order_by(
            Appointment.id.desc()
        ).first()

        if last_appointment:

            number = last_appointment.id + 1

        else:

            number = 1

        appointment_id = f"AP{number:03d}"

        # ====================================================
        # CREATE APPOINTMENT
        # ====================================================

        new_appointment = Appointment(

            appointment_id=appointment_id,

            patient_id=patient.patient_id,

            doctor_id=doctor.doctor_id,

            appointment_date=appointment_date,

            appointment_time=appointment_time,

            reason=reason,

            # Patient must confirm
            status="Awaiting Patient Confirmation"
        )

        db.session.add(
            new_appointment
        )

        # ====================================================
        # IMPORTANT
        # ====================================================
        #
        # DO NOT CREATE CONSULTATION BILL HERE.
        #
        # Consultation fee will be generated only when
        # the doctor completes the consultation.
        #
        # ====================================================

        db.session.commit()

        # ====================================================
        # RETURN TO RECEPTIONIST DASHBOARD
        # ====================================================

        return redirect(
            url_for(
                "receptionist.receptionist_dashboard"
            )
        )

    # ========================================================
    # SHOW BOOKING FORM
    # ========================================================

    return render_template(
        "receptionist/book_appointment.html",
        patients=patients,
        doctors=doctors
    )


# ============================================================
# DOCTOR AVAILABILITY MANAGEMENT
# ============================================================

@receptionist.route(
    "/receptionist/doctor-availability",
    methods=["GET", "POST"]
)
def doctor_availability():

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get doctors
    # --------------------------------------------------------

    doctors = Doctor.query.order_by(
        Doctor.doctor_id
    ).all()

    # --------------------------------------------------------
    # Selected doctor
    # --------------------------------------------------------

    selected_doctor_id = request.args.get(
        "doctor_id"
    )

    selected_doctor = None

    schedules = []

    if selected_doctor_id:

        selected_doctor = Doctor.query.filter_by(
            doctor_id=selected_doctor_id
        ).first()

        if selected_doctor:

            schedules = DoctorSchedule.query.filter_by(
                doctor_id=selected_doctor_id
            ).order_by(
                DoctorSchedule.id
            ).all()

    # ========================================================
    # SAVE SCHEDULE
    # ========================================================

    if request.method == "POST":

        doctor_id = request.form[
            "doctor_id"
        ]

        selected_doctor = Doctor.query.filter_by(
            doctor_id=doctor_id
        ).first()

        if not selected_doctor:

            return render_template(
                "receptionist/doctor_availability.html",
                doctors=doctors,
                selected_doctor=None,
                schedules=[],
                error="Doctor not found."
            )

        days = [
            "Monday",
            "Tuesday",
            "Wednesday",
            "Thursday",
            "Friday",
            "Saturday",
            "Sunday"
        ]

        # ----------------------------------------------------
        # Process every day
        # ----------------------------------------------------

        for day in days:

            available = request.form.get(
                f"available_{day}"
            )

            start_time_string = request.form.get(
                f"start_{day}"
            )

            end_time_string = request.form.get(
                f"end_{day}"
            )

            # ------------------------------------------------
            # Find existing schedule
            # ------------------------------------------------

            schedule = DoctorSchedule.query.filter_by(
                doctor_id=doctor_id,
                day_of_week=day
            ).first()

            # ------------------------------------------------
            # Create if not exists
            # ------------------------------------------------

            if not schedule:

                schedule = DoctorSchedule(
                    doctor_id=doctor_id,
                    day_of_week=day
                )

                db.session.add(schedule)

            # =================================================
            # AVAILABLE
            # =================================================

            if available == "on":

                if (
                    not start_time_string
                    or not end_time_string
                ):

                    return render_template(
                        "receptionist/doctor_availability.html",
                        doctors=doctors,
                        selected_doctor=selected_doctor,
                        schedules=schedules,
                        error=(
                            f"Please provide working hours "
                            f"for {day}."
                        )
                    )

                try:

                    schedule.start_time = datetime.strptime(
                        start_time_string,
                        "%H:%M"
                    ).time()

                    schedule.end_time = datetime.strptime(
                        end_time_string,
                        "%H:%M"
                    ).time()

                except ValueError:

                    return render_template(
                        "receptionist/doctor_availability.html",
                        doctors=doctors,
                        selected_doctor=selected_doctor,
                        schedules=schedules,
                        error=(
                            f"Invalid time format for "
                            f"{day}."
                        )
                    )

                # ------------------------------------------------
                # Validate time range
                # ------------------------------------------------

                if (
                    schedule.start_time
                    >= schedule.end_time
                ):

                    return render_template(
                        "receptionist/doctor_availability.html",
                        doctors=doctors,
                        selected_doctor=selected_doctor,
                        schedules=schedules,
                        error=(
                            f"End time must be later "
                            f"than start time for {day}."
                        )
                    )

                schedule.is_available = True

            # =================================================
            # NOT AVAILABLE
            # =================================================

            else:

                schedule.is_available = False

                schedule.start_time = None

                schedule.end_time = None

        # ----------------------------------------------------
        # Save
        # ----------------------------------------------------

        db.session.commit()

        # ----------------------------------------------------
        # Reload schedules
        # ----------------------------------------------------

        saved_schedules = DoctorSchedule.query.filter_by(
            doctor_id=doctor_id
        ).order_by(
            DoctorSchedule.id
        ).all()

        return render_template(
            "receptionist/doctor_availability.html",
            doctors=doctors,
            selected_doctor=selected_doctor,
            schedules=saved_schedules,
            success="Doctor availability saved successfully."
        )

    # ========================================================
    # SHOW PAGE
    # ========================================================

    return render_template(
        "receptionist/doctor_availability.html",
        doctors=doctors,
        selected_doctor=selected_doctor,
        schedules=schedules
    )


# ============================================================
# DOCTOR HOLIDAYS
# ============================================================

@receptionist.route(
    "/receptionist/doctor-holidays",
    methods=["GET", "POST"]
)
def doctor_holidays():

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get doctors
    # --------------------------------------------------------

    doctors = Doctor.query.order_by(
        Doctor.doctor_id
    ).all()

    # ========================================================
    # ADD HOLIDAY
    # ========================================================

    if request.method == "POST":

        doctor_id = request.form[
            "doctor_id"
        ]

        holiday_date_string = request.form[
            "holiday_date"
        ]

        reason = request.form[
            "reason"
        ].strip()

        # ----------------------------------------------------
        # Check doctor
        # ----------------------------------------------------

        doctor = Doctor.query.filter_by(
            doctor_id=doctor_id
        ).first()

        if not doctor:

            return render_template(
                "receptionist/doctor_holidays.html",
                doctors=doctors,
                holidays=[],
                error="Doctor not found."
            )

        # ----------------------------------------------------
        # Parse date
        # ----------------------------------------------------

        try:

            holiday_date = datetime.strptime(
                holiday_date_string,
                "%Y-%m-%d"
            ).date()

        except ValueError:

            return render_template(
                "receptionist/doctor_holidays.html",
                doctors=doctors,
                holidays=[],
                error="Invalid holiday date."
            )

        # ----------------------------------------------------
        # Prevent duplicate holiday
        # ----------------------------------------------------

        existing_holiday = DoctorHoliday.query.filter_by(
            doctor_id=doctor_id,
            holiday_date=holiday_date
        ).first()

        if existing_holiday:

            holidays = DoctorHoliday.query.order_by(
                DoctorHoliday.holiday_date.desc()
            ).all()

            return render_template(
                "receptionist/doctor_holidays.html",
                doctors=doctors,
                holidays=holidays,
                error=(
                    "A holiday already exists for "
                    "this doctor on this date."
                )
            )

        # ----------------------------------------------------
        # Create holiday
        # ----------------------------------------------------

        holiday = DoctorHoliday(

            doctor_id=doctor_id,

            holiday_date=holiday_date,

            reason=reason
        )

        db.session.add(
            holiday
        )

        db.session.commit()

        return redirect(
            url_for(
                "receptionist.doctor_holidays"
            )
        )

    # ========================================================
    # GET HOLIDAYS
    # ========================================================

    holidays = DoctorHoliday.query.order_by(
        DoctorHoliday.holiday_date.desc()
    ).all()

    return render_template(
        "receptionist/doctor_holidays.html",
        doctors=doctors,
        holidays=holidays
    )


# ============================================================
# DELETE DOCTOR HOLIDAY
# ============================================================

@receptionist.route(
    "/receptionist/doctor-holidays/delete/<int:id>"
)
def delete_doctor_holiday(id):

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get holiday
    # --------------------------------------------------------

    holiday = DoctorHoliday.query.get_or_404(
        id
    )

    # --------------------------------------------------------
    # Delete
    # --------------------------------------------------------

    db.session.delete(
        holiday
    )

    db.session.commit()

    return redirect(
        url_for(
            "receptionist.doctor_holidays"
        )
    )


# ============================================================
# PATIENT ADMISSION
# ============================================================

@receptionist.route(
    "/receptionist/admissions",
    methods=["GET", "POST"]
)
def admissions():

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Receptionist"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get patients and doctors
    # --------------------------------------------------------

    patients = Patient.query.all()

    doctors = Doctor.query.all()

    # ========================================================
    # HANDLE ADMISSION
    # ========================================================

    if request.method == "POST":

        patient_id = request.form[
            "patient_id"
        ]

        doctor_id = request.form[
            "doctor_id"
        ]

        admission_type = request.form[
            "admission_type"
        ]

        reason = request.form[
            "reason"
        ].strip()

        remarks = request.form[
            "remarks"
        ].strip()

        # ----------------------------------------------------
        # Check patient
        # ----------------------------------------------------

        patient = Patient.query.filter_by(
            patient_id=patient_id
        ).first()

        if not patient:

            return render_template(
                "receptionist/admissions.html",
                patients=patients,
                doctors=doctors,
                error="Patient not found."
            )

        # ----------------------------------------------------
        # Check existing admission
        # ----------------------------------------------------

        existing_admission = Admission.query.filter_by(
            patient_id=patient.patient_id,
            status="Admitted"
        ).first()

        if existing_admission:

            return render_template(
                "receptionist/admissions.html",
                patients=patients,
                doctors=doctors,
                error=(
                    "This patient is already admitted."
                )
            )

        # ----------------------------------------------------
        # Check doctor
        # ----------------------------------------------------

        doctor = None

        if doctor_id:

            doctor = Doctor.query.filter_by(
                doctor_id=doctor_id
            ).first()

            if not doctor:

                return render_template(
                    "receptionist/admissions.html",
                    patients=patients,
                    doctors=doctors,
                    error="Doctor not found."
                )

        # ----------------------------------------------------
        # Generate Admission ID
        # ----------------------------------------------------

        last_admission = Admission.query.order_by(
            Admission.id.desc()
        ).first()

        if last_admission:

            number = last_admission.id + 1

        else:

            number = 1

        admission_id = f"ADM{number:03d}"

        # ----------------------------------------------------
        # Create admission
        # ----------------------------------------------------

        admission = Admission(

            admission_id=admission_id,

            patient_id=patient.patient_id,

            doctor_id=(
                doctor.doctor_id
                if doctor
                else None
            ),

            admission_type=admission_type,

            reason=reason,

            status="Admitted",

            remarks=remarks
        )

        db.session.add(
            admission
        )

        db.session.commit()

        return redirect(
            url_for(
                "receptionist.admission_history"
            )
        )

    # ========================================================
    # ADMISSION HISTORY
    # ========================================================

    admission_history = Admission.query.order_by(
        Admission.id.desc()
    ).all()

    return render_template(
        "receptionist/admissions.html",
        patients=patients,
        doctors=doctors,
        admissions=admission_history
    )


# ============================================================
# ADMISSION HISTORY
# ============================================================

@receptionist.route(
    "/receptionist/admissions/history"
)
def admission_history():

    # --------------------------------------------------------
    # Check login
    # --------------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Only Receptionist
    # --------------------------------------------------------

    if session.get("role_name") != "Receptionist":
        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------------
    # Get admissions
    # --------------------------------------------------------

    admissions = Admission.query.order_by(
        Admission.id.desc()
    ).all()

    return render_template(
        "receptionist/admission_history.html",
        admissions=admissions
    )

