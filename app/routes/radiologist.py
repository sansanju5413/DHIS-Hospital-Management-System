from flask import (
    Blueprint,
    render_template,
    session,
    redirect,
    url_for,
    request
)

from app.models.laboratory import LaboratoryTest
from app.models.billing import Bill
from app.database import db

radiologist = Blueprint("radiologist", __name__)
RADIOLOGY_CHARGE = 350


@radiologist.route("/radiologist/dashboard")
def radiologist_dashboard():

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    if session.get("role_name") not in [
        "Admin",
        "Radiologist"
    ]:
        return redirect(
            url_for("auth.staff_login")
        )

    username = session["username"]

    radiology_tests = LaboratoryTest.query.filter_by(
        department="Radiology"
    ).all()

    return render_template(
        "radiologist/dashboard.html",
        username=username,
        radiology_tests=radiology_tests
    )


@radiologist.route(
    "/radiologist/update/<int:id>",
    methods=["GET", "POST"]
)
def update_report(id):

    # --------------------------------------------------
    # Check login
    # --------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # --------------------------------------------------
    # Only Radiologist can update
    # --------------------------------------------------

    if session.get("role_name") != "Radiologist":

        return render_template(
            "errors/access_denied.html",
            message=(
                "Only Radiologists can update "
                "radiology reports."
            )
        ), 403

    # --------------------------------------------------
    # Get test
    # --------------------------------------------------

    test = LaboratoryTest.query.get_or_404(id)

    # --------------------------------------------------
    # Make sure this is a Radiology test
    # --------------------------------------------------

    if test.department != "Radiology":

        return (
            "Invalid radiology test.",
            400
        )

    # --------------------------------------------------
    # Handle update
    # --------------------------------------------------

    if request.method == "POST":

        new_status = request.form["status"]

        # =================================================
        # COMPLETING REPORT FOR THE FIRST TIME
        # =================================================

        if (
            test.status != "Completed"
            and new_status == "Completed"
        ):

            # ------------------------------------------------
            # Find pending bill BEFORE changing the test
            # ------------------------------------------------

            bill = Bill.query.filter_by(
                patient_id=test.patient_id,
                payment_status="Pending"
            ).order_by(
                Bill.id.desc()
            ).first()

            # ------------------------------------------------
            # No pending bill
            # ------------------------------------------------

            if not bill:

                return render_template(
                    "radiologist/update_report.html",
                    test=test,
                    error=(
                        "No pending bill found for this patient. "
                        "The radiology report was not completed."
                    )
                )

            # ------------------------------------------------
            # Update report
            # ------------------------------------------------

            test.result = request.form["result"]

            test.status = "Completed"

            test.remarks = request.form["remarks"]

            # ------------------------------------------------
            # Add radiology charge
            # ------------------------------------------------

            bill.radiology_charge = (
                float(
                    bill.radiology_charge or 0
                )
                + RADIOLOGY_CHARGE
            )

            # ------------------------------------------------
            # Recalculate total
            # ------------------------------------------------

            bill.total_amount = (

                float(
                    bill.consultation_charge or 0
                )

                + float(
                    bill.pharmacy_charge or 0
                )

                + float(
                    bill.laboratory_charge or 0
                )

                + float(
                    bill.radiology_charge or 0
                )

                + float(
                    bill.bed_charge or 0
                )

                + float(
                    bill.other_charge or 0
                )
            )

            db.session.commit()

        # =================================================
        # NORMAL REPORT UPDATE
        # =================================================

        else:

            test.result = request.form["result"]

            test.status = new_status

            test.remarks = request.form["remarks"]

            db.session.commit()

        return redirect(
            url_for(
                "radiologist.radiologist_dashboard"
            )
        )

    # --------------------------------------------------
    # Show update form
    # --------------------------------------------------

    return render_template(
        "radiologist/update_report.html",
        test=test
    )