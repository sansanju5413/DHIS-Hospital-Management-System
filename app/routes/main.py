from flask import Blueprint

main = Blueprint("main", __name__)


@main.route("/")
def home():
    return "<h1>Welcome to DHIS</h1>"