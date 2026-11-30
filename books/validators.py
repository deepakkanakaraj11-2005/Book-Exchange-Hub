import re
from django.core.exceptions import ValidationError


def normalize_isbn(value):
    return re.sub(r'[\s-]+', '', (value or '').strip()).upper()


def is_valid_isbn10(code):
    if not re.fullmatch(r'\d{9}[\dX]', code):
        return False
    total = 0
    for idx, ch in enumerate(code):
        digit = 10 if ch == 'X' else int(ch)
        total += (10 - idx) * digit
    return total % 11 == 0


def is_valid_isbn13(code):
    if not re.fullmatch(r'\d{13}', code):
        return False
    total = 0
    for idx, ch in enumerate(code):
        weight = 1 if idx % 2 == 0 else 3
        total += int(ch) * weight
    return total % 10 == 0


def validate_isbn(value):
    cleaned = normalize_isbn(value)
    if len(cleaned) == 10 and is_valid_isbn10(cleaned):
        return
    if len(cleaned) == 13 and is_valid_isbn13(cleaned):
        return
    raise ValidationError(
        'Enter a valid ISBN-10 or ISBN-13 number (check digit did not match).'
    )
