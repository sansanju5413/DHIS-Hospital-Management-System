from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from app.models.laboratory import LaboratoryTest
from app.models.billing import Bill
from app.database import db


laboratory = Blueprint("laboratory", __name__)

LABORATORY_CHARGE = 350


# =========================================================
# LABORATORY ACCESS HELPERS
# =========================================================

def laboratory_page_access():

    if "user_id" not in session:
        return False

    return session.get("role_name") in [
        "Admin",
        "Laboratory"
    ]


def laboratory_operation_access():

    if "user_id" not in session:
        return False

    return session.get("role_name") in [
        "Admin",
        "Laboratory"
    ]


# =========================================================
# GENERATE LABORATORY TEST ID
# =========================================================

def generate_lab_test_id():

    last_test = LaboratoryTest.query.order_by(
        LaboratoryTest.id.desc()
    ).first()

    if not last_test:
        number = 1
    else:
        number = last_test.id + 1

    return f"LAB{number:03d}"


# =========================================================
# LABORATORY HOME
# =========================================================

@laboratory.route("/laboratory")
def laboratory_home():

    # -----------------------------------------------------
    # Login check
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Admin + Laboratory can view
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Laboratory"
    ]:

        return (
            "🚫 Access Denied. "
            "Only Admin or Laboratory staff can access "
            "the Laboratory module.",
            403
        )

    tests = LaboratoryTest.query.filter_by(
        department="Laboratory"
    ).order_by(
        LaboratoryTest.id.desc()
    ).all()

    return render_template(
        "laboratory/tests.html",
        tests=tests
    )


# =========================================================
# ADD LABORATORY TEST
# =========================================================

@laboratory.route(
    "/laboratory/add",
    methods=["GET", "POST"]
)
def add_test():

    # -----------------------------------------------------
    # Login check
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin + Laboratory
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Laboratory"
    ]:

        return (
            "🚫 Access Denied. "
            "Only Admin or Laboratory staff can add "
            "laboratory tests.",
            403
        )

    # -----------------------------------------------------
    # Handle form
    # -----------------------------------------------------

    if request.method == "POST":

        test_id = generate_lab_test_id()

        test = LaboratoryTest(

            test_id=test_id,

            patient_id=request.form[
                "patient_id"
            ],

            test_name=request.form[
                "test_name"
            ],

            department="Laboratory",

            test_type=request.form[
                "test_type"
            ],

            test_date=request.form[
                "test_date"
            ],

            result=request.form.get(
                "result"
            ),

            status=request.form[
                "status"
            ],

            remarks=request.form.get(
                "remarks"
            )
        )

        db.session.add(test)

        db.session.commit()

        flash(
            f"Laboratory test {test_id} created successfully.",
            "success"
        )

        return redirect(
            url_for(
                "laboratory.laboratory_home"
            )
        )

    return render_template(
        "laboratory/add_test.html"
    )


# =========================================================
# EDIT LABORATORY TEST
# =========================================================

@laboratory.route(
    "/laboratory/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_test(id):

    # -----------------------------------------------------
    # Login check
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin + Laboratory
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Laboratory"
    ]:

        return (
            "🚫 Access Denied. "
            "Only Admin or Laboratory staff can edit "
            "laboratory tests.",
            403
        )

    test = LaboratoryTest.query.get_or_404(id)

    # -----------------------------------------------------
    # Make sure this is a laboratory test
    # -----------------------------------------------------

    if test.department != "Laboratory":

        return (
            "Invalid laboratory test.",
            404
        )

    # -----------------------------------------------------
    # Handle update
    # -----------------------------------------------------

    if request.method == "POST":

        test.patient_id = request.form[
            "patient_id"
        ]

        test.test_name = request.form[
            "test_name"
        ]

        test.test_type = request.form[
            "test_type"
        ]

        test.test_date = request.form[
            "test_date"
        ]

        test.result = request.form.get(
            "result"
        )

        test.status = request.form[
            "status"
        ]

        test.remarks = request.form.get(
            "remarks"
        )

        db.session.commit()

        flash(
            f"Laboratory test {test.test_id} updated successfully.",
            "success"
        )

        return redirect(
            url_for(
                "laboratory.laboratory_home"
            )
        )

    return render_template(
        "laboratory/edit_test.html",
        test=test
    )


# =========================================================
# ENTER LABORATORY RESULT
# =========================================================

@laboratory.route(
    "/laboratory/result/<int:id>",
    methods=["GET", "POST"]
)
def enter_result(id):

    # -----------------------------------------------------
    # Login check
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin + Laboratory
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Laboratory"
    ]:

        return (
            "🚫 Access Denied. "
            "Only Admin or Laboratory staff can enter "
            "laboratory results.",
            403
        )

    test = LaboratoryTest.query.get_or_404(id)

    # -----------------------------------------------------
    # Make sure this is a laboratory test
    # -----------------------------------------------------

    if test.department != "Laboratory":

        return (
            "Invalid laboratory test.",
            404
        )

    # -----------------------------------------------------
    # Handle result
    # -----------------------------------------------------

    if request.method == "POST":

        # -------------------------------------------------
        # Prevent duplicate completion
        # -------------------------------------------------

        if test.status == "Completed":

            flash(
                "This laboratory test is already completed.",
                "error"
            )

            return redirect(
                url_for(
                    "laboratory.laboratory_home"
                )
            )

        # -------------------------------------------------
        # IMPORTANT:
        # Find pending bill BEFORE changing the test.
        # -------------------------------------------------

        bill = Bill.query.filter_by(
            patient_id=test.patient_id,
            payment_status="Pending"
        ).order_by(
            Bill.id.desc()
        ).first()

        # -------------------------------------------------
        # No bill
        # -------------------------------------------------

        if not bill:

            flash(
                "No pending bill found for this patient. "
                "The laboratory result was not saved.",
                "error"
            )

            return redirect(
                url_for(
                    "laboratory.laboratory_home"
                )
            )

        # -------------------------------------------------
        # Enter result
        # -------------------------------------------------

        test.result = request.form[
            "result"
        ]

        test.remarks = request.form.get(
            "remarks"
        )

        test.status = "Completed"

        # -------------------------------------------------
        # Add laboratory charge
        # -------------------------------------------------

        bill.laboratory_charge = (
            float(
                bill.laboratory_charge or 0
            )
            + LABORATORY_CHARGE
        )

        # -------------------------------------------------
        # Recalculate bill
        # -------------------------------------------------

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

        # -------------------------------------------------
        # Save everything together
        # -------------------------------------------------

        db.session.commit()

        flash(
            f"Laboratory test {test.test_id} completed successfully. "
            f"₹{LABORATORY_CHARGE:.2f} added to the patient's bill.",
            "success"
        )

        return redirect(
            url_for(
                "laboratory.laboratory_home"
            )
        )

    return render_template(
        "laboratory/enter_result.html",
        test=test
    )


# =========================================================
# DELETE LABORATORY TEST
# =========================================================

@laboratory.route(
    "/laboratory/delete/<int:id>"
)
def delete_test(id):

    # -----------------------------------------------------
    # Login check
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin + Laboratory
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Laboratory"
    ]:

        return (
            "🚫 Access Denied. "
            "Only Admin or Laboratory staff can delete "
            "laboratory tests.",
            403
        )

    test = LaboratoryTest.query.get_or_404(id)

    # -----------------------------------------------------
    # Make sure this is a laboratory test
    # -----------------------------------------------------

    if test.department != "Laboratory":

        return (
            "Invalid laboratory test.",
            404
        )

    db.session.delete(test)

    db.session.commit()

    flash(
        f"Laboratory test {test.test_id} deleted successfully.",
        "success"
    )

    return redirect(
        url_for(
            "laboratory.laboratory_home"
        )
    )