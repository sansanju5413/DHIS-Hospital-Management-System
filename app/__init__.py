from app.routes.reports import reports
from flask import Flask
from flask_bcrypt import Bcrypt
from config import Config
from app.database import db
from app.models.vital_sign import VitalSign
from app.models.nursing_note import NursingNote
bcrypt=Bcrypt()
from app.routes.dashboard import dashboard
from app.routes.main import main
from app.routes.auth import auth
from app.routes.patient import patient
from app.routes.doctor import doctor
from app.routes.appointment import appointment
from app.routes.pharmacy import pharmacy
from app.routes.laboratory import laboratory
from app.routes.billing import billing
from app.routes.staff import staff
from app.routes.radiologist import radiologist
from app.routes.receptionist import receptionist
from app.routes.nurse import nurse
from app.models.medication_administration import MedicationAdministration
from app.models.admission import Admission
from app.routes.admission import admission
from app.routes.ward import ward
from app.routes.bed import bed
from app.routes.charge import charge


def create_app():
    app = Flask(__name__)
    bcrypt.init_app(app)

    app.config.from_object(Config)

    db.init_app(app)

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(dashboard)
    app.register_blueprint(patient)
    app.register_blueprint(doctor)
    app.register_blueprint(appointment)
    app.register_blueprint(pharmacy)
    app.register_blueprint(laboratory)
    app.register_blueprint(billing)
    app.register_blueprint(staff)
    app.register_blueprint(reports)
    app.register_blueprint(radiologist)
    app.register_blueprint(receptionist)
    app.register_blueprint(nurse)
    app.register_blueprint(admission)
    app.register_blueprint(ward)
    app.register_blueprint(bed)
    app.register_blueprint(charge)
    
    

    with app.app_context():
        db.create_all()

    return app