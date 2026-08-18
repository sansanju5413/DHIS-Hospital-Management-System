from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from app.models.billing import Bill
from app.database import db


billing = Blueprint("billing", __name__)


@billing.route("/billing")
def billing_home():

    # Check whether user is logged in
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Only Billing staff can access Billing
    if session.get("role_name") not in [
        "Admin",
        "Billing"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    bills = Bill.query.order_by(
        Bill.id.desc()
    ).all()

    return render_template(
        "billing/bills.html",
        bills=bills
    )
@billing.route(
    "/billing/pay/<int:id>",
    methods=["GET", "POST"]
)
def collect_payment(id):

    # Check whether user is logged in
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Only Billing staff can collect payment
    if session.get("role_name") != "Billing":
        return render_template(
            "errors/access_denied.html",
            message="Only Billing staff can collect payments."
    ), 403

    # Get bill
    bill = Bill.query.get_or_404(id)

    # If already paid, don't allow another payment
    if bill.payment_status == "Paid":
        return redirect(
            url_for("billing.billing_home")
        )

    if request.method == "POST":

        payment_method = request.form["payment_method"]

        # Validate payment method
        if payment_method not in [
            "Cash",
            "Card",
            "UPI",
            "Bank Transfer"
        ]:
            return render_template(
                "billing/collect_payment.html",
                bill=bill,
                error="Invalid payment method."
            )

        # Update payment details
        bill.payment_status = "Paid"
        bill.payment_method = payment_method

        db.session.commit()

        return redirect(
            url_for("billing.billing_home")
        )

    return render_template(
        "billing/collect_payment.html",
        bill=bill
    )
@billing.route("/billing/bill/<int:id>")
def view_bill(id):

    # Check whether user is logged in
    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # Only Billing staff can view bills here
    if session.get("role_name") not in [
        "Admin",
        "Billing"
    ]:
        return render_template(
            "errors/access_denied.html",
            message="You do not have permission to view billing information."
    ), 403

    bill = Bill.query.get_or_404(id)

    return render_template(
        "billing/view_bill.html",
        bill=bill
    )
# =========================================================
# ADD BILL
# =========================================================

@billing.route(
    "/billing/add",
    methods=["GET", "POST"]
)
def add_bill():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Billing staff
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Billing"
    ]:
        return render_template(
            "errors/access_denied.html",
            message="You do not have permission to create bills."
    ), 403
    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        patient_id = request.form[
            "patient_id"
        ].strip()

        appointment_id = request.form[
            "appointment_id"
        ].strip()

        bill_date = request.form[
            "bill_date"
        ]

        consultation = float(
            request.form[
                "consultation_charge"
            ] or 0
        )

        pharmacy = float(
            request.form[
                "pharmacy_charge"
            ] or 0
        )

        laboratory = float(
            request.form[
                "laboratory_charge"
            ] or 0
        )

        radiology = float(
            request.form[
                "radiology_charge"
            ] or 0
        )
        bed_charge = float(
            request.form[
                "bed_charge"
            ] or 0
        )

        bed_days = int(
            request.form[
                "bed_days"
            ] or 0
        )

        other = float(
            request.form[
                "other_charge"
            ] or 0
        )

        payment_status = request.form[
            "payment_status"
        ]

        payment_method = request.form.get(
            "payment_method"
        ) or None

        remarks = request.form[
            "remarks"
        ].strip()

        # -------------------------------------------------
        # Generate Bill ID automatically
        # -------------------------------------------------

        last_bill = Bill.query.order_by(
            Bill.id.desc()
        ).first()

        if last_bill:

            number = last_bill.id + 1

        else:

            number = 1

        bill_id = f"B{number:03d}"

        # -------------------------------------------------
        # Calculate total
        # -------------------------------------------------

        total = (
            consultation
            + pharmacy
            + laboratory
            + radiology
            +bed_charge
            + other
        )

        # -------------------------------------------------
        # Create Bill
        # -------------------------------------------------

        bill = Bill(

            bill_id=bill_id,

            patient_id=patient_id,

            appointment_id=(
                appointment_id
                if appointment_id
                else None
            ),

            bill_date=bill_date,

            consultation_charge=consultation,

            pharmacy_charge=pharmacy,

            laboratory_charge=laboratory,

            radiology_charge=radiology,
            bed_charge=bed_charge,
            bed_days=bed_days,

            other_charge=other,

            total_amount=total,

            payment_status=payment_status,

            payment_method=payment_method,

            remarks=remarks
        )

        db.session.add(bill)

        db.session.commit()

        return redirect(
            url_for(
                "billing.billing_home"
            )
        )

    # -----------------------------------------------------
    # Show form
    # -----------------------------------------------------

    return render_template(
        "billing/add_bill.html"
    )
@billing.route("/billing/edit/<int:id>", methods=["GET", "POST"])
def edit_bill(id):
    if session.get("role_name") not in [
        "Admin",
        "Billing"
    ]:
        return render_template(
            "errors/access_denied.html",
            message="You do not have permission to modify bills."
    ), 403

    bill = Bill.query.get_or_404(id)

    if request.method == "POST":

        consultation = float(
            request.form["consultation_charge"] or 0
        )

        pharmacy = float(
            request.form["pharmacy_charge"] or 0
        )

        laboratory = float(
            request.form["laboratory_charge"] or 0
        )
        radiology = float(
        request.form["radiology_charge"] or 0
        )

        other = float(
            request.form["other_charge"] or 0
        )

        total = (
            consultation
            + pharmacy
            + laboratory
            +radiology
            + other
        )

        bill.patient_id = request.form["patient_id"]
        bill.appointment_id = request.form["appointment_id"]
        bill.bill_date = request.form["bill_date"]

        bill.consultation_charge = consultation
        bill.pharmacy_charge = pharmacy
        bill.laboratory_charge = laboratory
        bill.radiology_charge = radiology
        bill.other_charge = other

        bill.total_amount = total

        bill.payment_status = request.form["payment_status"]
        bill.payment_method = request.form["payment_method"]
        bill.remarks = request.form["remarks"]

        db.session.commit()

        return redirect(url_for("billing.billing_home"))

    return render_template(
        "billing/edit_bill.html",
        bill=bill
    )
@billing.route("/billing/delete/<int:id>")
def delete_bill(id):

    if session.get("role_name") not in [
        "Admin",
        "Billing"
    ]:
        return render_template(
            "errors/access_denied.html",
            message="You do not have permission to modify bills."
    ), 403

    bill = Bill.query.get_or_404(id)

    db.session.delete(bill)
    db.session.commit()

    return redirect(url_for("billing.billing_home"))