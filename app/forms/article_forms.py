from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField, MultipleFileField
from wtforms import (
    BooleanField,
    DateTimeLocalField,
    IntegerField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.validators import DataRequired, Length, NumberRange, Optional, Regexp


class ArticleForm(FlaskForm):
    """Full administrative article editor form."""

    title = StringField("Title", validators=[DataRequired(), Length(min=3, max=180)])
    slug = StringField(
        "Slug (URL)",
        validators=[
            Optional(),
            Length(max=200),
            Regexp(r"^[a-z0-9-]*$", message="Slug may contain only lowercase letters, numbers, and hyphens."),
        ],
    )
    subtitle = StringField("Subtitle / Introduction", validators=[Optional(), Length(max=280)])
    category_id = SelectField("Category", coerce=int, validators=[DataRequired()])
    author_id = SelectField("Author", coerce=int, validators=[DataRequired()])
    description = TextAreaField("Short Description", validators=[DataRequired(), Length(min=10, max=600)])
    content = TextAreaField("Main Content", validators=[DataRequired()])

    featured_image = FileField(
        "Featured Image",
        validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only (PNG, JPG, JPEG, WEBP).")],
    )
    additional_images = MultipleFileField(
        "Additional Content Images",
        validators=[Optional(), FileAllowed(["jpg", "jpeg", "png", "webp"], "Images only (PNG, JPG, JPEG, WEBP).")],
    )

    published_at = DateTimeLocalField("Publication Date", format="%Y-%m-%dT%H:%M", validators=[Optional()])
    reading_time = IntegerField("Reading Time (min)", default=5, validators=[DataRequired(), NumberRange(min=1, max=120)])
    difficulty = SelectField(
        "Difficulty Level",
        choices=[("Beginner", "Beginner"), ("Intermediate", "Intermediate"), ("Advanced", "Advanced")],
        validators=[DataRequired()],
    )
    target_muscle = StringField("Target Muscle Group", default="Full Body", validators=[DataRequired(), Length(max=64)])

    seo_title = StringField("SEO Title", validators=[Optional(), Length(max=180)])
    seo_description = TextAreaField("SEO Description", validators=[Optional(), Length(max=300)])

    status = SelectField(
        "Publication Status",
        choices=[("draft", "Draft"), ("published", "Published"), ("scheduled", "Scheduled")],
        validators=[DataRequired()],
    )
    is_featured = BooleanField("Feature in Our Picks")
    submit = SubmitField("Save Article")
