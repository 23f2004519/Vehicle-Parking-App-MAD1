from flask import Flask, render_template
from flask_login import LoginManager
from dotenv import load_dotenv
import os

from models import db, User, init_db  

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///instance/parking_app.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

init_db(app)  

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id)) if user_id else None

@app.route('/')
def home():
    return render_template("login.html")

if __name__ == '__main__':
    app.run(debug=True)
