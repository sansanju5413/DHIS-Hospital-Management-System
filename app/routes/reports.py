from flask import Blueprint, session, redirect, url_for, render_template

from app.database import db

from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from app.models.medicine import Medicine
from app.models.laboratory import LaboratoryTest
from app.models.billing import Bill
from app.models.staff import Staff
from app.models.billing import Bill


reports = Blueprint("reports", __name__)


@reports.route("/reports")
def reports_home():

    if "user_id" not in session:
        return redirect(url_for("auth.staff_login"))

    username = session["username"]

    # Total records
    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_appointments = Appointment.query.count()
    total_medicines = Medicine.query.count()
    total_lab_tests = LaboratoryTest.query.filter(
        LaboratoryTest.test_type != "Radiology"
    ).count()

    total_radiology_tests = LaboratoryTest.query.filter(
        LaboratoryTest.test_type == "Radiology"
    ).count()

    total_bills = Bill.query.count()
    total_staff = Staff.query.count()

    # Paid bills
    paid_bills = Bill.query.filter(
        Bill.payment_status == "Paid"
    ).count()

    # Pending bills
    pending_bills = Bill.query.filter(
        Bill.payment_status != "Paid"
    ).count()

    # Total revenue from paid bills
    total_revenue = db.session.query(
        db.func.coalesce(
            db.func.sum(Bill.total_amount),
            0
        )
    ).filter(
        Bill.payment_status == "Paid"
    ).scalar()

    return render_template(
        "reports/reports.html",
        username=username,
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        total_medicines=total_medicines,
        total_lab_tests=total_lab_tests,
        total_radiology_tests=total_radiology_tests,
        total_bills=total_bills,
        total_staff=total_staff,
        paid_bills=paid_bills,
        pending_bills=pending_bills,
        total_revenue=total_revenue
    )