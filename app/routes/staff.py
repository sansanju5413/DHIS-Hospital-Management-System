from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from app.database import db
from app.models.staff import Staff
from app.models.user import User
from app.models.role import Role

from app import bcrypt

import secrets
import string


staff = Blueprint("staff", __name__)


# =========================================================
# STAFF LIST
# =========================================================

@staff.route("/staff")
def staff_home():

    staff_members = Staff.query.all()

    return render_template(
        "staff/staff.html",
        staff_members=staff_members
    )


# =========================================================
# GENERATE STAFF ID
# =========================================================

def generate_staff_id():

    last_staff = Staff.query.order_by(
        Staff.id.desc()
    ).first()

    if last_staff:
        number = last_staff.id + 1
    else:
        number = 1

    return f"STF{number:03d}"


# =========================================================
# GENERATE USERNAME
# =========================================================

def generate_username(full_name, staff_id):

    # Take first name
    first_name = full_name.strip().split()[0].lower()

    # Remove unwanted characters
    first_name = "".join(
        character
        for character in first_name
        if character.isalnum()
    )

    username = f"{first_name}.{staff_id.lower()}"

    return username


# =========================================================
# GENERATE TEMPORARY PASSWORD
# =========================================================

def generate_username(full_name, staff_id):

    # Take first name
    first_name = full_name.strip().split()[0].lower()

    # Remove unwanted characters
    first_name = "".join(
        character
        for character in first_name
        if character.isalnum()
    )

    return first_name


# =========================================================
# ADD STAFF
# =========================================================

@staff.route(
    "/staff/add",
    methods=["GET", "POST"]
)
def add_staff():

    if request.method == "POST":

        # -------------------------------------------------
        # Get form data
        # -------------------------------------------------

        full_name = request.form["full_name"].strip()

        designation = request.form["designation"].strip()

        department = request.form["department"]

        phone = request.form["phone"].strip()

        email = request.form["email"].strip()

        joining_date = request.form["joining_date"]

        shift = request.form["shift"]

        status = request.form["status"]

        role_name = request.form["role_name"]

        # -------------------------------------------------
        # Check email
        # -------------------------------------------------

        existing_user = User.query.filter_by(
            email=email
        ).first()

        if existing_user:

            return render_template(
                "staff/add_staff.html",
                error="An account with this email already exists."
            )

        # -------------------------------------------------
        # Get role
        # -------------------------------------------------

        role = Role.query.filter_by(
            role_name=role_name
        ).first()

        if not role:

            return render_template(
                "staff/add_staff.html",
                error=f"Role '{role_name}' was not found."
            )

        # -------------------------------------------------
        # Generate Staff ID
        # -------------------------------------------------

        staff_id = generate_staff_id()

        # -------------------------------------------------
        # Generate username
        # -------------------------------------------------

        username = generate_username(
            full_name,
            staff_id
        )

        # -------------------------------------------------
        # Make sure username is unique
        # -------------------------------------------------

        existing_username = User.query.filter_by(
            username=username
        ).first()

        if existing_username:

            username = (
                username
                + str(secrets.randbelow(1000))
            )

        # -------------------------------------------------
        # Generate temporary password
        # -------------------------------------------------

        temporary_password = f"{username}@123"

        # -------------------------------------------------
        # Hash password
        # -------------------------------------------------

        hashed_password = (
            bcrypt.generate_password_hash(
                temporary_password
            ).decode("utf-8")
        )

        # =================================================
        # CREATE STAFF PROFILE
        # =================================================

        new_staff = Staff(

            staff_id=staff_id,

            full_name=full_name,

            designation=designation,

            department=department,

            phone=phone,

            email=email,

            joining_date=joining_date,

            shift=shift,

            status=status
        )

        db.session.add(new_staff)

        # =================================================
        # CREATE USER ACCOUNT
        # =================================================

        new_user = User(

            username=username,

            email=email,

            password=hashed_password,

            full_name=full_name,

            role_id=role.id,

            is_active=True,

            must_change_password=False
        )

        db.session.add(new_user)

        # -------------------------------------------------
        # Save both
        # -------------------------------------------------

        db.session.commit()

        # -------------------------------------------------
        # Show credentials to Admin
        # -------------------------------------------------

        flash(
            f"Staff created successfully! "
            f"Staff ID: {staff_id} | "
            f"Username: {username} | "
            f"Temporary Password: {temporary_password}",
            "success"
        )

        return redirect(
            url_for("staff.staff_home")
        )

    return render_template(
        "staff/add_staff.html"
    )


# =========================================================
# EDIT STAFF
# =========================================================

@staff.route(
    "/staff/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_staff(id):

    member = Staff.query.get_or_404(id)

    if request.method == "POST":

        member.staff_id = request.form["staff_id"]
        member.full_name = request.form["full_name"]
        member.designation = request.form["designation"]
        member.department = request.form["department"]
        member.phone = request.form["phone"]
        member.email = request.form["email"]
        member.joining_date = request.form["joining_date"]
        member.shift = request.form["shift"]
        member.status = request.form["status"]

        db.session.commit()

        return redirect(
            url_for("staff.staff_home")
        )

    return render_template(
        "staff/edit_staff.html",
        member=member
    )


# =========================================================
# DELETE STAFF
# =========================================================

@staff.route("/staff/delete/<int:id>")
def delete_staff(id):

    member = Staff.query.get_or_404(id)

    db.session.delete(member)

    db.session.commit()

    return redirect(
        url_for("staff.staff_home")
    )