# validation.py
# -------------
# Input validation helpers for patient form data.

import re
from datetime import date


def validate_full_name(name: str) -> tuple[bool, str]:
    name = name.strip()
    if not name:
        return False, "Full name cannot be empty."
    if not re.match(r"^[A-Za-z\s]+$", name):
        return False, "Full name should contain letters and spaces only."
    return True, ""


def validate_email(email: str) -> tuple[bool, str]:
    email = email.strip()
    pattern = r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$"
    if not email:
        return False, "Email cannot be empty."
    if not re.match(pattern, email):
        return False, "Please enter a valid email address (e.g. john@example.com)."
    return True, ""


def validate_date_of_birth(dob: date) -> tuple[bool, str]:
    if dob is None:
        return False, "Date of birth cannot be empty."
    if dob > date.today():
        return False, "Date of birth cannot be a future date."
    return True, ""


def validate_numeric(value, field_name: str) -> tuple[bool, str]:
    try:
        val = float(value)
        if val < 0:
            return False, f"{field_name} must be a positive number."
        return True, ""
    except (TypeError, ValueError):
        return False, f"{field_name} must be a numeric value."


def validate_patient_form(full_name, dob, email, glucose, haemoglobin, cholesterol) -> tuple[bool, list]:
    """Run all validations. Returns (is_valid, list_of_errors)."""
    errors = []
    for check in [
        validate_full_name(full_name),
        validate_email(email),
        validate_date_of_birth(dob),
        validate_numeric(glucose,     "Glucose"),
        validate_numeric(haemoglobin, "Haemoglobin"),
        validate_numeric(cholesterol, "Cholesterol"),
    ]:
        if not check[0]:
            errors.append(check[1])
    return (len(errors) == 0), errors