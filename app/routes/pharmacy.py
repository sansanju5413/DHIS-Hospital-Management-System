from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from app.models.medicine import Medicine
from app.models.prescription import Prescription
from app.models.billing import Bill
from app.database import db


pharmacy = Blueprint("pharmacy", __name__)


# =========================================================
# PHARMACY ACCESS CONTROL
# =========================================================

def pharmacy_access_required():

    # -----------------------------------------------------
    # User must be logged in
    # -----------------------------------------------------

    if "user_id" not in session:

        return redirect(
            url_for("auth.staff_login")
        )

    # -----------------------------------------------------
    # Only Admin and Pharmacy can access
    # -----------------------------------------------------

    if session.get("role_name") not in [
        "Admin",
        "Pharmacy"
    ]:

        return render_template(
            "errors/access_denied.html",
            message="You do not have permission to access Pharmacy."
        ), 403

    return None


# =========================================================
# PHARMACY HOME
# =========================================================

@pharmacy.route("/pharmacy")
def pharmacy_home():

    # -----------------------------------------------------
    # Check access
    # -----------------------------------------------------

    access = pharmacy_access_required()

    if access:
        return access

    # -----------------------------------------------------
    # Get medicines
    # -----------------------------------------------------

    medicines = Medicine.query.all()

    return render_template(
        "pharmacy/medicines.html",
        medicines=medicines
    )


# =========================================================
# ADD MEDICINE
# =========================================================

@pharmacy.route(
    "/pharmacy/add",
    methods=["GET", "POST"]
)
def add_medicine():

    # -----------------------------------------------------
    # Check access
    # -----------------------------------------------------

    access = pharmacy_access_required()

    if access:
        return access

    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        medicine = Medicine(

            medicine_id=request.form[
                "medicine_id"
            ],

            medicine_name=request.form[
                "medicine_name"
            ],

            category=request.form[
                "category"
            ],

            manufacturer=request.form[
                "manufacturer"
            ],

            quantity=request.form[
                "quantity"
            ],

            price=request.form[
                "price"
            ],

            expiry_date=request.form[
                "expiry_date"
            ],

            description=request.form[
                "description"
            ]
        )

        db.session.add(medicine)

        db.session.commit()

        return redirect(
            url_for(
                "pharmacy.pharmacy_home"
            )
        )

    return render_template(
        "pharmacy/add_medicine.html"
    )


# =========================================================
# EDIT MEDICINE
# =========================================================

@pharmacy.route(
    "/pharmacy/edit/<int:id>",
    methods=["GET", "POST"]
)
def edit_medicine(id):

    # -----------------------------------------------------
    # Check access
    # -----------------------------------------------------

    access = pharmacy_access_required()

    if access:
        return access

    # -----------------------------------------------------
    # Find medicine
    # -----------------------------------------------------

    medicine = Medicine.query.get_or_404(id)

    # -----------------------------------------------------
    # Handle form submission
    # -----------------------------------------------------

    if request.method == "POST":

        medicine.medicine_id = request.form[
            "medicine_id"
        ]

        medicine.medicine_name = request.form[
            "medicine_name"
        ]

        medicine.category = request.form[
            "category"
        ]

        medicine.manufacturer = request.form[
            "manufacturer"
        ]

        medicine.quantity = request.form[
            "quantity"
        ]

        medicine.price = request.form[
            "price"
        ]

        medicine.expiry_date = request.form[
            "expiry_date"
        ]

        medicine.description = request.form[
            "description"
        ]

        db.session.commit()

        return redirect(
            url_for(
                "pharmacy.pharmacy_home"
            )
        )

    return render_template(
        "pharmacy/edit_medicine.html",
        medicine=medicine
    )


# =========================================================
# DELETE MEDICINE
# =========================================================

@pharmacy.route(
    "/pharmacy/delete/<int:id>"
)
def delete_medicine(id):

    # -----------------------------------------------------
    # Check access
    # -----------------------------------------------------

    access = pharmacy_access_required()

    if access:
        return access

    # -----------------------------------------------------
    # Find medicine
    # -----------------------------------------------------

    medicine = Medicine.query.get_or_404(id)

    # -----------------------------------------------------
    # Delete medicine
    # -----------------------------------------------------

    db.session.delete(medicine)

    db.session.commit()

    return redirect(
        url_for(
            "pharmacy.pharmacy_home"
        )
    )


# =========================================================
# PHARMACY PRESCRIPTIONS
# =========================================================

@pharmacy.route(
    "/pharmacy/prescriptions"
)
def pharmacy_prescriptions():

    # -----------------------------------------------------
    # Check access
    # -----------------------------------------------------

    access = pharmacy_access_required()

    if access:
        return access

    # -----------------------------------------------------
    # Get prescriptions
    # -----------------------------------------------------

    prescriptions = Prescription.query.all()

    return render_template(
        "pharmacy/prescriptions.html",
        prescriptions=prescriptions
    )


# =========================================================
# DISPENSE PRESCRIPTION
# =========================================================

@pharmacy.route(
    "/pharmacy/dispense/<int:id>",
    methods=["GET"]
)
def dispense_prescription(id):

    # -----------------------------------------------------
    # Check access
    # -----------------------------------------------------

    access = pharmacy_access_required()

    if access:
        return access

    # -----------------------------------------------------
    # Find prescription
    # -----------------------------------------------------

    prescription = Prescription.query.get_or_404(id)

    # -----------------------------------------------------
    # Check whether already dispensed
    # -----------------------------------------------------

    if prescription.status == "Dispensed":

        flash(
            "This prescription has already been dispensed.",
            "error"
        )

        return redirect(
            url_for(
                "pharmacy.pharmacy_prescriptions"
            )
        )

    # -----------------------------------------------------
    # Find medicine
    # -----------------------------------------------------

    medicine = Medicine.query.filter_by(
        medicine_id=prescription.medicine_id
    ).first()

    if not medicine:

        flash(
            "Medicine not found.",
            "error"
        )

        return redirect(
            url_for(
                "pharmacy.pharmacy_prescriptions"
            )
        )

    # -----------------------------------------------------
    # Check medicine stock
    # -----------------------------------------------------

    if medicine.quantity < prescription.quantity:

        flash(
            f"Insufficient stock! "
            f"Available: {medicine.quantity}, "
            f"Required: {prescription.quantity}",
            "error"
        )

        return redirect(
            url_for(
                "pharmacy.pharmacy_prescriptions"
            )
        )

    # -----------------------------------------------------
    # Find patient's pending bill
    # -----------------------------------------------------

    bill = Bill.query.filter_by(
        patient_id=prescription.patient_id,
        payment_status="Pending"
    ).order_by(
        Bill.id.desc()
    ).first()

    if not bill:

        flash(
            "No pending bill found for this patient. "
            "Prescription cannot be dispensed.",
            "error"
        )

        return redirect(
            url_for(
                "pharmacy.pharmacy_prescriptions"
            )
        )

    # -----------------------------------------------------
    # Calculate pharmacy charge
    # -----------------------------------------------------

    pharmacy_charge = (
        float(medicine.price)
        * prescription.quantity
    )

    # -----------------------------------------------------
    # Reduce medicine stock
    # -----------------------------------------------------

    medicine.quantity -= prescription.quantity

    # -----------------------------------------------------
    # Mark prescription as dispensed
    # -----------------------------------------------------

    prescription.status = "Dispensed"

    # -----------------------------------------------------
    # Add pharmacy charge to existing bill
    # -----------------------------------------------------

    bill.pharmacy_charge = (
        float(bill.pharmacy_charge or 0)
        + pharmacy_charge
    )

    # -----------------------------------------------------
    # Recalculate total bill
    # -----------------------------------------------------

    bill.total_amount = (
        float(bill.consultation_charge or 0)
        + float(bill.pharmacy_charge or 0)
        + float(bill.laboratory_charge or 0)
        + float(bill.radiology_charge or 0)
        + float(bill.other_charge or 0)
    )

    # -----------------------------------------------------
    # Save everything
    # -----------------------------------------------------

    db.session.commit()

    # -----------------------------------------------------
    # Success message
    # -----------------------------------------------------

    flash(
        f"Prescription {prescription.prescription_id} "
        f"dispensed successfully. "
        f"₹{pharmacy_charge:.2f} added to the patient's bill.",
        "success"
    )

    return redirect(
        url_for(
            "pharmacy.pharmacy_prescriptions"
        )
    )