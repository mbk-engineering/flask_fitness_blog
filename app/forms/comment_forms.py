from flask_wtf import FlaskForm
from wtforms import IntegerField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, NumberRange


class CommentForm(FlaskForm):
    """Article comment submission form."""

    content = TextAreaField("Your Comment", validators=[DataRequired(), Length(min=2, max=1500)])
    submit = SubmitField("Post Comment")


class RatingForm(FlaskForm):
    """Article rating form (1-5)."""

    score = IntegerField("Rating", validators=[DataRequired(), NumberRange(min=1, max=5)])
    submit = SubmitField("Submit Rating")


class NewsletterForm(FlaskForm):
    """Homepage newsletter subscription form."""

    email = StringField("Email Address", validators=[DataRequired(), Email(), Length(max=120)])
    submit = SubmitField("Subscribe")
