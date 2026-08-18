from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session
)

from app.models.ward import Ward
from app.models.bed import Bed
from app.database import db


ward = Blueprint("ward", __name__)


# =========================================================
# WARD MANAGEMENT
# =========================================================

@ward.route("/wards")
def ward_home():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin can manage wards
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get all wards
    # -----------------------------------------------------

    wards = Ward.query.order_by(
        Ward.id.desc()
    ).all()

    return render_template(
        "ward/wards.html",
        wards=wards
    )


# =========================================================
# ADD WARD
# =========================================================

@ward.route(
    "/wards/add",
    methods=["GET", "POST"]
)
def add_ward():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin can add wards
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        ward_id = request.form["ward_id"].strip()

        ward_name = request.form["ward_name"].strip()

        ward_type = request.form["ward_type"].strip()

        floor = request.form["floor"].strip()

        status = request.form["status"]

        # -------------------------------------------------
        # Get number of beds
        # -------------------------------------------------

        try:

            number_of_beds = int(
                request.form["number_of_beds"]
            )

        except (ValueError, TypeError):

            return render_template(
                "ward/add_ward.html",
                error="Please enter a valid number of beds."
            )

        # -------------------------------------------------
        # Validate number of beds
        # -------------------------------------------------

        if number_of_beds < 1:

            return render_template(
                "ward/add_ward.html",
                error="Number of beds must be at least 1."
            )

        # -------------------------------------------------
        # Check Ward ID
        # -------------------------------------------------

        existing_ward = Ward.query.filter_by(
            ward_id=ward_id
        ).first()

        if existing_ward:

            return render_template(
                "ward/add_ward.html",
                error="Ward ID already exists."
            )

        # -------------------------------------------------
        # Create Ward
        # -------------------------------------------------

        new_ward = Ward(

            ward_id=ward_id,

            ward_name=ward_name,

            ward_type=ward_type,

            floor=floor,

            number_of_beds=number_of_beds,

            status=status
        )

        db.session.add(
            new_ward
        )

        # -------------------------------------------------
        # Flush
        #
        # This generates new_ward.id before commit.
        # We need this ID for the beds.
        # -------------------------------------------------

        db.session.flush()

        # -------------------------------------------------
        # Find the last Bed ID
        # -------------------------------------------------

        last_bed = Bed.query.order_by(
            Bed.id.desc()
        ).first()

        if last_bed:

            next_bed_number = last_bed.id + 1

        else:

            next_bed_number = 1

        # -------------------------------------------------
        # Automatically create beds
        # -------------------------------------------------

        for i in range(number_of_beds):

            current_number = (
                next_bed_number + i
            )

            new_bed = Bed(

                bed_id=f"BED{current_number:03d}",

                bed_number=f"B{current_number:03d}",

                ward_id=new_ward.id,

                patient_id=None,

                assigned_nurse_id=None,

                status="Available"
            )

            db.session.add(
                new_bed
            )

        # -------------------------------------------------
        # Save Ward + Beds
        # -------------------------------------------------

        db.session.commit()

        # -------------------------------------------------
        # Go back to Ward Management
        # -------------------------------------------------

        return redirect(
            url_for("ward.ward_home")
        )

    # -----------------------------------------------------
    # GET
    # -----------------------------------------------------

    return render_template(
        "ward/add_ward.html"
    )


# =========================================================
# EDIT WARD
# =========================================================

@ward.route(
    "/wards/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_ward(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin can edit wards
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get Ward
    # -----------------------------------------------------

    ward_record = Ward.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Get current beds
    # -----------------------------------------------------

    current_beds = Bed.query.filter_by(
        ward_id=ward_record.id
    ).order_by(
        Bed.id.desc()
    ).all()

    number_of_beds = len(
        current_beds
    )

    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        ward_id = request.form[
            "ward_id"
        ].strip()

        ward_name = request.form[
            "ward_name"
        ].strip()

        ward_type = request.form[
            "ward_type"
        ].strip()

        floor = request.form[
            "floor"
        ].strip()

        status = request.form[
            "status"
        ]

        # -------------------------------------------------
        # Get new number of beds
        # -------------------------------------------------

        try:

            new_number_of_beds = int(
                request.form[
                    "number_of_beds"
                ]
            )

        except (ValueError, TypeError):

            return render_template(
                "ward/edit_ward.html",

                ward=ward_record,

                number_of_beds=number_of_beds,

                error=(
                    "Please enter a valid "
                    "number of beds."
                )
            )

        # -------------------------------------------------
        # Validate number of beds
        # -------------------------------------------------

        if new_number_of_beds < 1:

            return render_template(
                "ward/edit_ward.html",

                ward=ward_record,

                number_of_beds=number_of_beds,

                error=(
                    "Number of beds must "
                    "be at least 1."
                )
            )

        # -------------------------------------------------
        # Check duplicate Ward ID
        # -------------------------------------------------

        existing_ward = Ward.query.filter(
            Ward.ward_id == ward_id,
            Ward.id != ward_record.id
        ).first()

        if existing_ward:

            return render_template(
                "ward/edit_ward.html",

                ward=ward_record,

                number_of_beds=number_of_beds,

                error="Ward ID already exists."
            )

        # =================================================
        # INCREASE BED CAPACITY
        # =================================================

        if new_number_of_beds > number_of_beds:

            beds_to_add = (
                new_number_of_beds
                - number_of_beds
            )

            # ---------------------------------------------
            # Find last Bed ID
            # ---------------------------------------------

            last_bed = Bed.query.order_by(
                Bed.id.desc()
            ).first()

            if last_bed:

                next_bed_number = (
                    last_bed.id + 1
                )

            else:

                next_bed_number = 1

            # ---------------------------------------------
            # Create additional beds
            # ---------------------------------------------

            for i in range(beds_to_add):

                current_number = (
                    next_bed_number + i
                )

                new_bed = Bed(

                    bed_id=(
                        f"BED{current_number:03d}"
                    ),

                    bed_number=(
                        f"B{current_number:03d}"
                    ),

                    ward_id=ward_record.id,

                    patient_id=None,

                    assigned_nurse_id=None,

                    status="Available"
                )

                db.session.add(
                    new_bed
                )

        # =================================================
        # DECREASE BED CAPACITY
        # =================================================

        elif new_number_of_beds < number_of_beds:

            beds_to_remove = (
                number_of_beds
                - new_number_of_beds
            )

            # ---------------------------------------------
            # Find available beds
            # ---------------------------------------------

            available_beds = Bed.query.filter_by(
                ward_id=ward_record.id,
                status="Available"
            ).order_by(
                Bed.id.desc()
            ).all()

            # ---------------------------------------------
            # Check whether enough available beds exist
            # ---------------------------------------------

            if len(available_beds) < beds_to_remove:

                return render_template(
                    "ward/edit_ward.html",

                    ward=ward_record,

                    number_of_beds=number_of_beds,

                    error=(
                        "Cannot reduce the number "
                        "of beds because some beds "
                        "are currently occupied. "
                        "Please release those beds "
                        "before reducing capacity."
                    )
                )

            # ---------------------------------------------
            # Remove available beds
            # ---------------------------------------------

            beds_to_delete = available_beds[
                :beds_to_remove
            ]

            for bed_record in beds_to_delete:

                db.session.delete(
                    bed_record
                )

        # =================================================
        # UPDATE WARD INFORMATION
        # =================================================

        ward_record.ward_id = ward_id

        ward_record.ward_name = ward_name

        ward_record.ward_type = ward_type

        ward_record.floor = floor

        ward_record.number_of_beds = (
            new_number_of_beds
        )

        ward_record.status = status

        # -------------------------------------------------
        # Save changes
        # -------------------------------------------------

        db.session.commit()

        return redirect(
            url_for(
                "ward.ward_home"
            )
        )

    # -----------------------------------------------------
    # Show Edit Page
    # -----------------------------------------------------

    return render_template(
        "ward/edit_ward.html",

        ward=ward_record,

        number_of_beds=number_of_beds
    )

# =========================================================
# DELETE WARD
# =========================================================

@ward.route(
    "/wards/delete/<int:id>"
)
def delete_ward(id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin can delete wards
    # -----------------------------------------------------

    if session.get("role_name") != "Admin":
        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Get Ward
    # -----------------------------------------------------

    ward_record = Ward.query.get_or_404(
        id
    )

    # -----------------------------------------------------
    # Find beds belonging to this ward
    # -----------------------------------------------------

    beds = Bed.query.filter_by(
        ward_id=ward_record.id
    ).all()

    # -----------------------------------------------------
    # Don't delete ward if beds exist
    # -----------------------------------------------------

    if beds:

        return render_template(
            "ward/wards.html",

            wards=Ward.query.order_by(
                Ward.id.desc()
            ).all(),

            error=(
                "This ward cannot be deleted "
                "because it contains beds."
            )
        )

    # -----------------------------------------------------
    # Delete Ward
    # -----------------------------------------------------

    db.session.delete(
        ward_record
    )

    db.session.commit()

    # -----------------------------------------------------
    # Back to Ward Management
    # -----------------------------------------------------

    return redirect(
        url_for("ward.ward_home")
    )