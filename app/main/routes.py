from flask import Blueprint, render_template

main = Blueprint('Main', __name__)

@main.route('/', methods=["GET"])
def index():
    return render_template('index.html')
