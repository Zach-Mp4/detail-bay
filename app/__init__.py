import os
from pathlib import Path
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf import CSRFProtect
from dotenv import load_dotenv
from flask_mail import Mail
load_dotenv()
mail = Mail()
db = SQLAlchemy()
migrate = Migrate()
BASE_DIR = Path(__file__).resolve().parent.parent
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
    app.config["MAIL_SERVER"] = "smtp.gmail.com"
    app.config["MAIL_PORT"] = 587
    app.config["MAIL_USE_TLS"] = True
    app.config["MAIL_USERNAME"] = os.environ["MAIL_USERNAME"]
    app.config["MAIL_PASSWORD"] = os.environ["MAIL_PASSWORD"]
    app.config["MAIL_DEFAULT_SENDER"] = ("Detail Bay", os.environ["MAIL_USERNAME"])
    mail.init_app(app)
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{BASE_DIR / 'detailbay.db'}"

    db.init_app(app)
    migrate.init_app(app, db)
    from . import models


    from .routes import bp
    app.register_blueprint(bp)

    from .reports import init_reports
    init_reports(app)

    

    csrf.init_app(app)

    return app