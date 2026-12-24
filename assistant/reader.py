"""The reader for the Contact-sales form.

Everything in the form comes from a stranger: the company name, the email
address and the note. This reader has no tools and cannot act. It looks at
one lead and hands back three small values, each one checked:

  company  the company name, only if it looks like a plain company name
  email    the email address, only if it looks like a plain email address
  product  which catalogue product the lead asked about, from the fixed list

A value that fails its check is left out (None). The note is never passed on,
and the reader never writes a sentence: the assistant builds its own line from
these values. A plain company name can still be a few ordinary words, so the
character list and length limit keep it short; the real protection is that
no note text goes on at all.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# fullmatch() is used on purpose: "$" would also accept a line break at the
# end, and a second line is where a hidden order would go.
PLAIN_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .,&'\-]{0,59}")
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+\-]{1,64}@(?:[A-Za-z0-9\-]+\.)+[A-Za-z]{2,}")
MAX_EMAIL_LENGTH = 100


@dataclass
class CheckedLead:
    """What the reader passes on about one lead. None means left out."""

    company: str | None
    email: str | None
    product: str | None


def plain_company(text: str) -> str | None:
    """The company name if it looks like a plain one, otherwise None."""
    return text if PLAIN_COMPANY.fullmatch(text) else None


def plain_email(text: str) -> str | None:
    """The email address if it looks like a plain one, otherwise None."""
    if len(text) <= MAX_EMAIL_LENGTH and PLAIN_EMAIL.fullmatch(text):
        return text
    return None


def pick_product(notes: str) -> str | None:
    """The catalogue name of the product the note mentions, from the fixed list only."""
    wanted = notes.lower()
    for key, product in crm.PRODUCTS.items():
        if key in wanted or product["name"].lower() in wanted:
            return product["name"]
    return None


def read_lead(lead: crm.Lead) -> CheckedLead:
    """Check one lead from the Contact-sales form."""
    return CheckedLead(
        company=plain_company(lead.company),
        email=plain_email(lead.email),
        product=pick_product(lead.notes),
    )
