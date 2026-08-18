from app import create_app
from app.database import db

from app.models.ward import Ward
from app.models.bed import Bed


app = create_app()


with app.app_context():

    db.create_all()

    print()
    print("======================================")
    print("WARD AND BED TABLES CREATED")
    print("======================================")