"""ORCID iD clean-up and validation."""
import re

from django.core.exceptions import ValidationError


def normalize_orcid(value):
    """Accept a bare iD or an orcid.org link; return it as XXXX-XXXX-XXXX-XXXX."""
    value = re.sub(r"^(https?://)?(www\.)?orcid\.org/", "", (value or "").strip(), flags=re.IGNORECASE)
    compact = re.sub(r"[\s-]", "", value.rstrip("/")).upper()
    if len(compact) == 16:
        return "-".join(compact[i:i + 4] for i in range(0, 16, 4))
    return value


def is_valid_orcid(value):
    if not re.fullmatch(r"[0-9]{4}-[0-9]{4}-[0-9]{4}-[0-9]{3}[0-9X]", value or ""):
        return False
    # The last character is a checksum (ISO 7064 MOD 11-2), which catches typos.
    digits = value.replace("-", "")
    total = 0
    for digit in digits[:-1]:
        total = (total + int(digit)) * 2
    check = (12 - total % 11) % 11
    return digits[-1] == ("X" if check == 10 else str(check))


def validate_orcid(value):
    if value and not is_valid_orcid(value):
        raise ValidationError("This is not a valid ORCID. Please check it on orcid.org, e.g. 0000-0002-1825-0097.")
