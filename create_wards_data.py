from app import create_app
from app.database import db

from app.models.ward import Ward
from app.models.bed import Bed


app = create_app()


with app.app_context():

    # =========================================
    # GENERAL WARD
    # =========================================

    general = Ward.query.filter_by(
        ward_id="WARD001"
    ).first()

    if not general:

        general = Ward(
            ward_id="WARD001",
            ward_name="General Ward",
            ward_type="General",
            floor="1st Floor",
            status="Active"
        )

        db.session.add(general)
        db.session.flush()


    # =========================================
    # ICU
    # =========================================

    icu = Ward.query.filter_by(
        ward_id="WARD002"
    ).first()

    if not icu:

        icu = Ward(
            ward_id="WARD002",
            ward_name="ICU",
            ward_type="ICU",
            floor="2nd Floor",
            status="Active"
        )

        db.session.add(icu)
        db.session.flush()


    # =========================================
    # EMERGENCY
    # =========================================

    emergency = Ward.query.filter_by(
        ward_id="WARD003"
    ).first()

    if not emergency:

        emergency = Ward(
            ward_id="WARD003",
            ward_name="Emergency Ward",
            ward_type="Emergency",
            floor="Ground Floor",
            status="Active"
        )

        db.session.add(emergency)
        db.session.flush()


    # =========================================
    # GENERAL WARD BEDS
    # =========================================

    general_beds = [
        ("BED001", "G01"),
        ("BED002", "G02"),
        ("BED003", "G03"),
        ("BED004", "G04"),
        ("BED005", "G05")
    ]

    for bed_id, bed_number in general_beds:

        existing = Bed.query.filter_by(
            bed_id=bed_id
        ).first()

        if not existing:

            bed = Bed(
                bed_id=bed_id,
                bed_number=bed_number,
                ward_id=general.id,
                status="Available"
            )

            db.session.add(bed)


    # =========================================
    # ICU BEDS
    # =========================================

    icu_beds = [
        ("BED006", "ICU01"),
        ("BED007", "ICU02"),
        ("BED008", "ICU03")
    ]

    for bed_id, bed_number in icu_beds:

        existing = Bed.query.filter_by(
            bed_id=bed_id
        ).first()

        if not existing:

            bed = Bed(
                bed_id=bed_id,
                bed_number=bed_number,
                ward_id=icu.id,
                status="Available"
            )

            db.session.add(bed)


    # =========================================
    # EMERGENCY BEDS
    # =========================================

    emergency_beds = [
        ("BED009", "E01"),
        ("BED010", "E02"),
        ("BED011", "E03")
    ]

    for bed_id, bed_number in emergency_beds:

        existing = Bed.query.filter_by(
            bed_id=bed_id
        ).first()

        if not existing:

            bed = Bed(
                bed_id=bed_id,
                bed_number=bed_number,
                ward_id=emergency.id,
                status="Available"
            )

            db.session.add(bed)


    db.session.commit()


    print()
    print("======================================")
    print("WARD DATA CREATED")
    print("======================================")
    print("General Ward : 5 beds")
    print("ICU          : 3 beds")
    print("Emergency    : 3 beds")
    print("======================================")