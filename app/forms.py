import datetime
from flask_wtf import FlaskForm
from wtforms import EmailField, StringField, SelectField, TextAreaField, SubmitField, PasswordField
from wtforms.fields import DateTimeLocalField
from wtforms.validators import DataRequired, Length, Optional, Email

class SubmitVehicleForm(FlaskForm):
    stock_number = StringField("Stock # (after 32)", validators=[DataRequired(), Length(min=6, max=6)])
    model = StringField("Model (Optional)", validators=[Optional()])
    salesperson = SelectField("Salesperson (If this is your first time go to New Salesperson)", coerce=int, validators=[DataRequired()])
    customer = StringField("Customer", validators=[DataRequired()])
    detail_type = SelectField("Detail Type", choices=["Clean For Delivery", "Clean For Lot", "Loaner"])
    due_time = DateTimeLocalField("Time Needed (If ASAP put the current time)", format="%Y-%m-%dT%H:%M", validators=[DataRequired()], default=datetime.datetime.now)
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Submit Vehicle")

class NewSalespersonForm(FlaskForm):
    name = StringField("Name (First and Last)", validators=[DataRequired()])
    email = EmailField("Email", validators=[DataRequired(), Email()])
    submit = SubmitField("Create New Salesman")


class HistoryLoginForm(FlaskForm):
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Unlock History")