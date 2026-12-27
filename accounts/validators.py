"""File validators used by upload fields."""
import os

from django.core.exceptions import ValidationError


def _check_size(file, max_mb):
    if file.size > max_mb * 1024 * 1024:
        raise ValidationError(f"File is too large. Maximum size is {max_mb} MB.")


def validate_pdf(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext != ".pdf":
        raise ValidationError("Only PDF files are allowed.")
    _check_size(file, 2)
    # A real PDF starts with the bytes %PDF
    head = file.read(5)
    file.seek(0)
    if head != b"%PDF-":
        raise ValidationError("This file is not a valid PDF.")


def validate_image(file):
    ext = os.path.splitext(file.name)[1].lower()
    if ext not in (".jpg", ".jpeg", ".png"):
        raise ValidationError("Only JPG or PNG images are allowed.")
    _check_size(file, 2)
