from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from app.database import db
from app.models.charge import Charge


charge = Blueprint("charge", __name__)


# =========================================================
# ADMIN ACCESS CHECK
# =========================================================

def admin_required():

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    return None


# =========================================================
# CHARGE MANAGEMENT
# =========================================================

@charge.route("/admin/charges")
def charge_home():

    access_check = admin_required()

    if access_check:
        return access_check

    charges = Charge.query.order_by(
        Charge.id.desc()
    ).all()

    return render_template(
        "charge/charges.html",
        charges=charges
    )


# =========================================================
# ADD CHARGE
# =========================================================

@charge.route(
    "/admin/charges/add",
    methods=["GET", "POST"]
)
def add_charge():

    access_check = admin_required()

    if access_check:
        return access_check

    if request.method == "POST":

        charge_name = request.form[
            "charge_name"
        ].strip()

        charge_type = request.form[
            "charge_type"
        ]

        amount = request.form[
            "amount"
        ]

        unit = request.form[
            "unit"
        ]

        status = request.form[
            "status"
        ]

        description = request.form[
            "description"
        ].strip()

        # -------------------------------------------------
        # Generate Charge ID automatically
        # -------------------------------------------------

        last_charge = Charge.query.order_by(
            Charge.id.desc()
        ).first()

        if last_charge:
            number = last_charge.id + 1
        else:
            number = 1

        charge_id = f"CH{number:03d}"

        # -------------------------------------------------
        # Create Charge
        # -------------------------------------------------

        new_charge = Charge(

            charge_id=charge_id,

            charge_name=charge_name,

            charge_type=charge_type,

            amount=amount,

            unit=unit,

            status=status,

            description=description
        )

        db.session.add(new_charge)

        db.session.commit()

        return redirect(
            url_for(
                "charge.charge_home"
            )
        )

    return render_template(
        "charge/add_charge.html"
    )


# =========================================================
# EDIT CHARGE
# =========================================================

@charge.route(
    "/admin/charges/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_charge(id):

    access_check = admin_required()

    if access_check:
        return access_check

    charge_record = Charge.query.get_or_404(id)

    if request.method == "POST":

        charge_record.charge_name = request.form[
            "charge_name"
        ].strip()

        charge_record.charge_type = request.form[
            "charge_type"
        ]

        charge_record.amount = request.form[
            "amount"
        ]

        charge_record.unit = request.form[
            "unit"
        ]

        charge_record.status = request.form[
            "status"
        ]

        charge_record.description = request.form[
            "description"
        ].strip()

        db.session.commit()

        return redirect(
            url_for(
                "charge.charge_home"
            )
        )

    return render_template(
        "charge/edit_charge.html",
        charge=charge_record
    )


# =========================================================
# DELETE CHARGE
# =========================================================

@charge.route(
    "/admin/charges/delete/<int:id>"
)
def delete_charge(id):

    access_check = admin_required()

    if access_check:
        return access_check

    charge_record = Charge.query.get_or_404(id)

    db.session.delete(charge_record)

    db.session.commit()

    return redirect(
        url_for(
            "charge.charge_home"
        )
    )