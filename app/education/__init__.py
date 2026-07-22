from flask import Blueprint


education = Blueprint(
    "education",
    __name__,
    url_prefix="/education"
)