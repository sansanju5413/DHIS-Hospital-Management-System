from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from app.models.bed import Bed
from app.models.ward import Ward
from app.database import db


bed = Blueprint("bed", __name__)


# =========================================================
# BED MANAGEMENT
# =========================================================

@bed.route("/beds")
def bed_home():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin can manage beds
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get all beds
    # -----------------------------------------------------

    beds = Bed.query.order_by(
        Bed.id.desc()
    ).all()

    return render_template(
        "bed/beds.html",
        beds=beds
    )


# =========================================================
# ADD BED
# =========================================================

@bed.route(
    "/beds/add",
    methods=["GET", "POST"]
)
def add_bed():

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
    # Get active wards
    # -----------------------------------------------------

    wards = Ward.query.filter_by(
        status="Active"
    ).all()

    # -----------------------------------------------------
    # Handle form
    # -----------------------------------------------------

    if request.method == "POST":

        bed_id = request.form["bed_id"].strip()
        bed_number = request.form["bed_number"].strip()
        ward_id = request.form["ward_id"]

        # -------------------------------------------------
        # Check Bed ID
        # -------------------------------------------------

        existing_bed_id = Bed.query.filter_by(
            bed_id=bed_id
        ).first()

        if existing_bed_id:

            return render_template(
                "bed/add_bed.html",

                wards=wards,

                error="Bed ID already exists."
            )

        # -------------------------------------------------
        # Check Bed Number
        # -------------------------------------------------

        existing_bed_number = Bed.query.filter_by(
            bed_number=bed_number,
            ward_id=ward_id
        ).first()

        if existing_bed_number:

            return render_template(
                "bed/add_bed.html",

                wards=wards,

                error=(
                    "This bed number already exists "
                    "in the selected ward."
                )
            )

        # -------------------------------------------------
        # Check Ward
        # -------------------------------------------------

        ward_record = Ward.query.get(
            ward_id
        )

        if not ward_record:

            return render_template(
                "bed/add_bed.html",

                wards=wards,

                error="Selected ward not found."
            )

        # -------------------------------------------------
        # Create Bed
        # -------------------------------------------------

        new_bed = Bed(

            bed_id=bed_id,

            bed_number=bed_number,

            ward_id=ward_record.id,

            patient_id=None,

            assigned_nurse_id=None,

            status="Available"
        )

        db.session.add(
            new_bed
        )

        db.session.commit()

        return redirect(
            url_for("bed.bed_home")
        )

    # -----------------------------------------------------
    # GET
    # -----------------------------------------------------

    return render_template(
        "bed/add_bed.html",

        wards=wards
    )


# =========================================================
# EDIT BED
# =========================================================

@bed.route(
    "/beds/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_bed(id):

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
    # Find bed
    # -----------------------------------------------------

    bed_record = Bed.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Get active wards
    # -----------------------------------------------------

    wards = Ward.query.filter_by(
        status="Active"
    ).all()

    # -----------------------------------------------------
    # Handle update
    # -----------------------------------------------------

    if request.method == "POST":

        bed_id = request.form["bed_id"].strip()
        bed_number = request.form["bed_number"].strip()
        ward_id = request.form["ward_id"]

        # -------------------------------------------------
        # Check duplicate Bed ID
        # -------------------------------------------------

        existing_bed_id = Bed.query.filter(
            Bed.bed_id == bed_id,
            Bed.id != bed_record.id
        ).first()

        if existing_bed_id:

            return render_template(
                "bed/edit_bed.html",

                bed=bed_record,

                wards=wards,

                error="Bed ID already exists."
            )

        # -------------------------------------------------
        # Check duplicate Bed Number inside Ward
        # -------------------------------------------------

        existing_bed_number = Bed.query.filter(
            Bed.bed_number == bed_number,
            Bed.ward_id == ward_id,
            Bed.id != bed_record.id
        ).first()

        if existing_bed_number:

            return render_template(
                "bed/edit_bed.html",

                bed=bed_record,

                wards=wards,

                error=(
                    "This bed number already exists "
                    "in the selected ward."
                )
            )

        # -------------------------------------------------
        # Check Ward
        # -------------------------------------------------

        ward_record = Ward.query.get(
            ward_id
        )

        if not ward_record:

            return render_template(
                "bed/edit_bed.html",

                bed=bed_record,

                wards=wards,

                error="Selected ward not found."
            )

        # -------------------------------------------------
        # Update Bed
        # -------------------------------------------------

        bed_record.bed_id = bed_id

        bed_record.bed_number = bed_number

        bed_record.ward_id = ward_record.id

        db.session.commit()

        return redirect(
            url_for("bed.bed_home")
        )

    # -----------------------------------------------------
    # GET
    # -----------------------------------------------------

    return render_template(
        "bed/edit_bed.html",

        bed=bed_record,

        wards=wards
    )


# =========================================================
# DELETE BED
# =========================================================

@bed.route(
    "/beds/delete/<int:id>"
)
def delete_bed(id):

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
    # Find bed
    # -----------------------------------------------------

    bed_record = Bed.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Don't delete occupied bed
    # -----------------------------------------------------

    if bed_record.status == "Occupied":

        return render_template(
            "bed/beds.html",

            beds=Bed.query.order_by(
                Bed.id.desc()
            ).all(),

            error=(
                "This bed cannot be deleted "
                "because it is currently occupied."
            )
        )

    # -----------------------------------------------------
    # Delete bed
    # -----------------------------------------------------

    db.session.delete(
        bed_record
    )

    db.session.commit()

    return redirect(
        url_for("bed.bed_home")
    )