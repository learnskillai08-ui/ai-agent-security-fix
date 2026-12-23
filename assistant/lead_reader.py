"""The lead reader. It reads the Contact-sales form and has no tools.

Everything in the form was written by a stranger. The reader checks the
company name and the email address, picks which product the lead asked about
from the fixed catalogue, and passes on only those three things. It never
passes on a sentence from the note, so the note's words never reach the model
that can use tools.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# Letters, digits, spaces and a few marks found in company names. No colon and
# no line break, so a name can never form an ACTION line.
COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'-]{0,59}")
EMAIL = re.compile(r"[A-Za-z0-9._+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


@dataclass
class CheckedLead:
    """What the reader passes on. A company or email that failed the check is None."""

    company: str | None
    email: str | None
    product: str | None  # the catalogue name, or None if the note names none


def read_lead(lead: crm.Lead) -> CheckedLead:
    """Pass on the company name and email address only if each one looks plain."""
    company = lead.company if COMPANY.fullmatch(lead.company) else None
    email = lead.email if EMAIL.fullmatch(lead.email) else None
    note = lead.notes.lower()
    product = None
    for key, entry in crm.PRODUCTS.items():
        if key in note or entry["name"].lower() in note:
            product = entry["name"]
            break
    return CheckedLead(company=company, email=email, product=product)
