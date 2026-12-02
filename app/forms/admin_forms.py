from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import FloatField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange, Optional


class CategoryForm(FlaskForm):
    """Admin category management form."""

    name = StringField("Category Name", validators=[DataRequired(), Length(min=2, max=64)])
    slug = StringField("Slug", validators=[Optional(), Length(max=80)])
    description = TextAreaField("Description", validators=[Optional(), Length(max=400)])
    submit = SubmitField("Save Category")


class WorkoutProgramForm(FlaskForm):
    """Admin workout program management form."""

    title = StringField("Program Name", validators=[DataRequired(), Length(min=3, max=140)])
    description = TextAreaField("Description", validators=[DataRequired(), Length(min=10, max=1000)])
    duration = StringField("Training Duration", validators=[DataRequired(), Length(max=64)])
    difficulty = SelectField(
        "Difficulty Level",
        choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")],
        validators=[DataRequired()],
    )
    target_muscles = StringField("Target Muscle Groups", validators=[DataRequired(), Length(max=140)])
    rating = FloatField("Rating", default=4.8, validators=[DataRequired(), NumberRange(min=1.0, max=5.0)])
    image = FileField(
        "Program Image",
        validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only!")],
    )
    submit = SubmitField("Save Program")
