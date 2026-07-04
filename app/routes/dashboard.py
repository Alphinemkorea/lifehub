from flask import Blueprint

dashboard = Blueprint("dashboard", __name__)


@dashboard.route("/")
def home():
    return "<h1>Welcome to LifeHub 🚀</h1>"