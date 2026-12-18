from datetime import datetime
from . import db

class DetailRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    stock_number = db.Column(db.String(6), nullable=False)
    model = db.Column(db.String(100))
    salesperson_id = db.Column(db.Integer, db.ForeignKey("salesperson.id"), nullable=False)
    salesperson = db.relationship("Salesperson")
    customer = db.Column(db.String(100), nullable=False)
    detail_type = db.Column(db.String(50), nullable=False)
    due_time = db.Column(db.DateTime, nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(20), nullable=False, default="Requested")
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.now)
    completed_at = db.Column(db.DateTime)

class Salesperson(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))

class ReportLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    month = db.Column(db.String(7), unique=True, nullable=False)   # "2026-11"
    sent_at = db.Column(db.DateTime, nullable=False, default=datetime.now)