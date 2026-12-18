from functools import wraps
import os, hmac
from flask import Blueprint, render_template, flash, redirect, session, url_for, send_file, request
from .forms import HistoryLoginForm, SubmitVehicleForm, NewSalespersonForm
from .models import DetailRequest, Salesperson
from . import db, mail, reports
from datetime import datetime, date, time, timedelta
from flask_mail import Message


bp = Blueprint("main", __name__)

@bp.route("/")
def index():
    start_of_today = datetime.combine(date.today(), time.min)

    requests = (
        DetailRequest.query
        .filter(DetailRequest.status != "Done")
        .order_by(DetailRequest.due_time)
        .all()
    )
    completed = (
        DetailRequest.query
        .filter(DetailRequest.status == "Done",
                DetailRequest.completed_at >= start_of_today)
        .order_by(DetailRequest.completed_at.desc())
        .all()
    )
    return render_template("index.html", requests = requests, completed = completed, today = datetime.now())


@bp.route("/submit", methods=["GET", "POST"])
def submit():
    form = SubmitVehicleForm()
    form.salesperson.choices = [(0, "Select salesperson…")] + [
    (s.id, s.name) for s in Salesperson.query.order_by(Salesperson.name)]   
    if form.validate_on_submit():
        req = DetailRequest(
            stock_number=form.stock_number.data,
            model=form.model.data or None,
            salesperson_id=form.salesperson.data,
            customer=form.customer.data,
            detail_type=form.detail_type.data,
            due_time=form.due_time.data,
            notes=form.notes.data or None,
        )
        
        db.session.add(req)
        db.session.commit()
        flash(f"Stock #{form.stock_number.data} submitted.")
        return redirect(url_for("main.index"))
    return render_template("submit.html", form=form)

@bp.route("/request/<int:id>/complete", methods=["POST"])
def complete(id):
    req = DetailRequest.query.get_or_404(id)
    req.status = "Done"
    req.completed_at = datetime.now()
    db.session.commit()

    #Implement once email is ready
    """try:
        msg = Message(
            subject=f"Stock #{req.stock_number} is ready",
            recipients=[req.salesperson.email],
            body=(f"{req.model or 'Vehicle'} (stock #{req.stock_number}) for "
                  f"{req.customer} is detailed and ready.\n"
                  f"Completed at {req.completed_at.strftime('%I:%M %p')}. This is an automated email and no response can be seen."),
        )
        mail.send(msg)
    except Exception as e:
        flash(f"Marked complete, but the email failed: {e}", "danger")"""
    
    flash(f"Stock #{req.stock_number} marked complete.", "success")
    return redirect(url_for("main.index"))

@bp.route("/newsalesperson", methods=["GET", "POST"])
def new_salesperson():
    form = NewSalespersonForm()
    if form.validate_on_submit():
        req = Salesperson(
            name=form.name.data,
            email=form.email.data
        )
        
        db.session.add(req)
        db.session.commit()
        flash(f"{form.name.data} added.")
        return redirect(url_for("main.submit"))
    return render_template("salesperson.html", form=form)

def history_login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("history_unlocked"):
            return redirect(url_for("main.history_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped

@bp.route("/history")
@history_login_required
def history():
    completed = (
        DetailRequest.query
        .filter(DetailRequest.status == "Done",)
        .order_by(DetailRequest.completed_at.desc())
        .all()
    )
    return render_template("history.html", completed = completed, today = datetime.now())

@bp.route("/request/<int:id>/delete", methods=["POST"])
def delete(id):
    req = DetailRequest.query.get_or_404(id)
    db.session.delete(req)
    db.session.commit()
    flash(f"Stock #{req.stock_number} deleted.", "success")
    return redirect(url_for("main.history"))

@bp.route("/history/<day>/export")
def export_day(day):
    buf, filename = reports.export_day(day)
    return send_file(buf, as_attachment=True, download_name=filename,
                     mimetype=reports.XLSX_MIMETYPE)


@bp.route("/history/login", methods=["GET", "POST"])
def history_login():
    form = HistoryLoginForm()
    if form.validate_on_submit():
        if hmac.compare_digest(form.password.data, os.environ["HISTORY_PASSWORD"]):
            session["history_unlocked"] = True
            return redirect(request.args.get("next") or url_for("main.history"))
        flash("Wrong password.", "danger")
    return render_template("history_login.html", form=form)

@bp.route("/history/logout")
def history_logout():
    session.pop("history_unlocked", None)
    return redirect(url_for("main.index"))