from flask import Blueprint, jsonify

main = Blueprint("main", __name__)

@main.route("/")  # Changed from main_bp to main
def home():
    return jsonify({"message": "Welcome to AI-Powered Twitter Growth Tool API!"})