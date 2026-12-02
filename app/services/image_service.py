import os
import uuid

from flask import current_app
from PIL import Image, UnidentifiedImageError
from werkzeug.datastructures import FileStorage
from werkzeug.utils import secure_filename


class ImageService:
    """Secure image validation, upload, and deletion service."""

    @staticmethod
    def allowed_extension(filename: str) -> bool:
        if "." not in filename:
            return False
        ext = filename.rsplit(".", 1)[1].lower()
        return ext in current_app.config["ALLOWED_IMAGE_EXTENSIONS"]

    @classmethod
    def save_image(cls, file_storage: FileStorage | None, subfolder: str = "articles") -> tuple[str | None, str | None]:
        if file_storage is None or not file_storage.filename:
            return None, None

        original_name = secure_filename(file_storage.filename)
        if not cls.allowed_extension(original_name):
            return None, "Invalid file type. Allowed formats: PNG, JPG, JPEG, WEBP."

        # Verify actual image bytes with Pillow to block disguised executables
        try:
            file_storage.stream.seek(0)
            with Image.open(file_storage.stream) as img:
                img.verify()
            file_storage.stream.seek(0)
        except (UnidentifiedImageError, OSError, ValueError):
            return None, "Uploaded file is not a valid image."

        ext = original_name.rsplit(".", 1)[1].lower()
        unique_name = f"{uuid.uuid4().hex}.{ext}"

        upload_root = current_app.config["UPLOAD_FOLDER"]
        target_dir = os.path.join(upload_root, subfolder)
        os.makedirs(target_dir, exist_ok=True)

        full_path = os.path.join(target_dir, unique_name)
        file_storage.save(full_path)

        return f"/static/uploads/{subfolder}/{unique_name}", None

    @staticmethod
    def delete_image(public_path: str | None) -> bool:
        if not public_path or not public_path.startswith("/static/uploads/"):
            return False

        relative = public_path.replace("/static/uploads/", "", 1).lstrip("/\\")
        upload_root = os.path.abspath(current_app.config["UPLOAD_FOLDER"])
        full_path = os.path.abspath(os.path.join(upload_root, relative))

        # Prevent path traversal outside UPLOAD_FOLDER
        if not full_path.startswith(upload_root):
            return False

        if os.path.isfile(full_path):
            os.remove(full_path)
            return True
        return False
