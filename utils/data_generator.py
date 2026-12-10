"""Deterministic and randomized test data generators for isolated tests."""

import random
import string
from typing import Dict


def random_suffix(length: int = 6) -> str:
    """Generate a lowercase alphanumeric suffix for unique test payloads."""
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choices(alphabet, k=length))


def generate_post_payload(user_id: int = 1) -> Dict[str, object]:
    """Generate an isolated payload for POST /posts API tests."""
    suffix = random_suffix()
    return {
        "title": f"QA AI Automated Post {suffix}",
        "body": f"Generated test content for reliability verification ({suffix}).",
        "userId": user_id,
    }


def generate_checkout_customer() -> Dict[str, str]:
    """Generate isolated customer shipping data for Swag Labs checkout."""
    first_names = ["Anastasiia", "Olena", "Taras", "Ihor", "Sofiia"]
    last_names = ["Kasperska", "Shevchenko", "Kovalenko", "Bondar", "Melnyk"]
    postal_code = str(random.randint(10000, 99999))
    return {
        "first_name": f"{random.choice(first_names)}_{random_suffix(3)}",
        "last_name": f"{random.choice(last_names)}_{random_suffix(3)}",
        "postal_code": postal_code,
    }
