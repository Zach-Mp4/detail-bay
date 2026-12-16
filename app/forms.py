import datetime
from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.fields import DateTimeLocalField
from wtforms.validators import DataRequired, Length, Optional

class SubmitVehicleForm(FlaskForm):
    stock_number = StringField("Stock # (after 32)", validators=[DataRequired(), Length(min=6, max=6)])
    model = StringField("Model (Optional)", validators=[Optional()])
    salesperson = StringField("Salesperson", validators=[DataRequired()])
    customer = StringField("Customer", validators=[DataRequired()])
    detail_type = SelectField("Detail Type", choices=["Clean For Delivery", "Clean For Lot", "Loaner"])
    due_time = DateTimeLocalField("Time Needed (If ASAP put the current time)", format="%Y-%m-%dT%H:%M", validators=[DataRequired()], default=datetime.datetime.now)
    notes = TextAreaField("Notes", validators=[Optional()])
    submit = SubmitField("Submit Vehicle")