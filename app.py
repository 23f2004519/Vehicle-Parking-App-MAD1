from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, current_user
from dotenv import load_dotenv 


import os

from models.models import db, User, init_db
from controllers.user_routes import user_bp
from controllers.admin_routes import admin_bp

load_dotenv()

basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'instance', 'parking_app.db')

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

init_db(app)  

login_manager = LoginManager()
login_manager.login_view = 'user_bp.login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) if user_id else None

@app.route('/')
def home():
    return render_template("login.html")

app.register_blueprint(user_bp)
app.register_blueprint(admin_bp)



if __name__ == '__main__':
    app.run(debug=True)
