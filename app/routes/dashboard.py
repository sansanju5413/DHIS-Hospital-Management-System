from flask import Blueprint, session, redirect, url_for, render_template

from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.appointment import Appointment
from app.models.medicine import Medicine
from app.models.laboratory import LaboratoryTest
from app.models.billing import Bill
from app.models.staff import Staff


dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/staff/dashboard")
def staff_dashboard():

    if "user_id" not in session:
        return redirect(url_for("auth.staff_login"))

    username = session["username"]

    total_patients = Patient.query.count()
    total_doctors = Doctor.query.count()
    total_appointments = Appointment.query.count()
    total_medicines = Medicine.query.count()
    total_lab_tests = LaboratoryTest.query.count()
    total_bills = Bill.query.count()
    total_staff = Staff.query.count()

    pending_bills = Bill.query.filter(
        Bill.payment_status != "Paid"
    ).count()

    return render_template(
        "dashboard/dashboard.html",
        username=username,
        total_patients=total_patients,
        total_doctors=total_doctors,
        total_appointments=total_appointments,
        total_medicines=total_medicines,
        total_lab_tests=total_lab_tests,
        total_bills=total_bills,
        total_staff=total_staff,
        pending_bills=pending_bills
    )