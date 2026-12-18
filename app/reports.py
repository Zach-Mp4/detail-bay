"""Excel exports and the automatic monthly report email."""
import os
from datetime import date, datetime, time, timedelta
from io import BytesIO

import click
from flask_mail import Message
from openpyxl import Workbook
from openpyxl.utils import get_column_letter

from . import db, mail
from .models import DetailRequest, ReportLog

XLSX_MIMETYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
HEADERS = ["Stock #", "Model", "Type", "Salesperson",
           "Customer", "Requested", "Due"]
COLUMN_WIDTH = 25


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def completed_between(start, end):
    """All completed requests with completed_at in [start, end), oldest first."""
    return (
        DetailRequest.query
        .filter(DetailRequest.status == "Done",
                DetailRequest.completed_at >= start,
                DetailRequest.completed_at < end)
        .order_by(DetailRequest.completed_at)
        .all()
    )


def build_workbook(rows, title):
    """Build an .xlsx in memory from DetailRequest rows. Every column is 25 wide."""
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]  # Excel limits sheet names to 31 characters
    ws.append(HEADERS)
    for r in rows:
        ws.append([r.completed_at, r.stock_number, r.model, r.detail_type,
                   r.salesperson.name, r.customer, r.notes, r.created_at, r.due_time])

    for col in range(1, ws.max_column + 1):
        ws.column_dimensions[get_column_letter(col)].width = COLUMN_WIDTH

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


# ---------------------------------------------------------------------------
# Daily export (used by the History page's Export button)
# ---------------------------------------------------------------------------

def export_day(day):
    """Return (file buffer, filename) for every car completed on `day` ("YYYY-MM-DD")."""
    start = datetime.combine(date.fromisoformat(day), time.min)
    end = start + timedelta(days=1)
    rows = completed_between(start, end)
    return build_workbook(rows, day), f"detail-history-{day}.xlsx"


# ---------------------------------------------------------------------------
# Monthly report
# ---------------------------------------------------------------------------

def previous_month_start(today=None):
    """First day of the month before `today` (handles January -> December)."""
    first_this_month = (today or date.today()).replace(day=1)
    return (first_this_month - timedelta(days=1)).replace(day=1)


def send_report_for(month_start):
    """Email the Excel report for the month starting on `month_start`. Returns the row count."""
    next_month_start = (month_start + timedelta(days=32)).replace(day=1)
    rows = completed_between(datetime.combine(month_start, time.min),
                             datetime.combine(next_month_start, time.min))

    recipients = [e.strip() for e in os.environ.get("REPORT_RECIPIENTS", "").split(",") if e.strip()]
    if not recipients:
        raise RuntimeError("REPORT_RECIPIENTS is not set in .env")

    label = month_start.strftime("%B %Y")  # e.g. "November 2026"
    buf = build_workbook(rows, label)

    msg = Message(
        subject=f"Detail Bay report – {label}",
        recipients=recipients,
        body=(f"Attached are the {len(rows)} vehicles detailed in {label}.\n\n"
              "This is an automated email from the Detail Bay system."),
    )
    msg.attach(f"detail-report-{month_start:%Y-%m}.xlsx", XLSX_MIMETYPE, buf.read())
    mail.send(msg)
    return len(rows)


def send_if_due(app):
    """Send last month's report if it hasn't been sent yet. Safe to call as often as you like."""
    with app.app_context():
        month_start = previous_month_start()
        key = month_start.strftime("%Y-%m")

        if ReportLog.query.filter_by(month=key).first():
            return  # already sent

        try:
            count = send_report_for(month_start)
        except Exception as e:  # keep the scheduler alive; it retries next hour
            app.logger.error("Monthly report for %s failed: %s", key, e)
            return

        db.session.add(ReportLog(month=key))
        db.session.commit()
        app.logger.info("Sent monthly report for %s (%d rows)", key, count)


# ---------------------------------------------------------------------------
# Automatic scheduling
# ---------------------------------------------------------------------------

_scheduler = None


def start_scheduler(app):
    """Check every hour (and once at startup) whether last month's report needs sending."""
    global _scheduler
    if _scheduler is not None:
        return
    # Flask's debug reloader runs the app in two processes; only start in the real one.
    if os.environ.get("FLASK_DEBUG") == "1" and os.environ.get("WERKZEUG_RUN_MAIN") != "true":
        return

    from apscheduler.schedulers.background import BackgroundScheduler

    _scheduler = BackgroundScheduler(daemon=True)
    _scheduler.add_job(send_if_due, "interval", hours=1, args=[app],
                       next_run_time=datetime.now(), id="monthly_report",
                       max_instances=1, coalesce=True)
    _scheduler.start()


# ---------------------------------------------------------------------------
# Manual command:  flask --app run send-monthly-report [--month 2026-11]
# ---------------------------------------------------------------------------

@click.command("send-monthly-report")
@click.option("--month", help="Month to send as YYYY-MM. Defaults to last month.")
def send_monthly_report_command(month):
    """Send a monthly report now (re-sends even if it was already sent)."""
    month_start = (datetime.strptime(month, "%Y-%m").date() if month
                   else previous_month_start())
    count = send_report_for(month_start)
    key = month_start.strftime("%Y-%m")
    if not ReportLog.query.filter_by(month=key).first():
        db.session.add(ReportLog(month=key))
        db.session.commit()
    click.echo(f"Sent {month_start:%B %Y} report with {count} rows.")


def init_reports(app):
    """Register the CLI command. Call from create_app()."""
    app.cli.add_command(send_monthly_report_command)
