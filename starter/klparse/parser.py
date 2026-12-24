"""Parser for KOLUNTHULOG KL-3 export files.

Read FORMAT-SPEC.md first. Every TODO below maps to a section of the spec.
You may add more helper functions, but keep the public names
``load_growers`` and ``parse_file`` because the tests import them.
"""
from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from .checksum import kl3_checksum, split_body_and_checksum  # noqa: F401  (you will need these)
from .models import FileResult, Record, Reject  # noqa: F401


def load_growers(path: str | Path) -> dict[str, str]:
    """Read growers.csv and return {grower_code: status}.

    Example: {"G0026": "active", "G0412": "left", ...}
    """
    # TODO: use the csv module. Grower codes in the file are already upper case.
    raise NotImplementedError("load_growers")


def parse_date(text: str) -> str:
    """Turn '14-11-2026' or '2026/11/14' into '2026-11-14'. Raise ValueError otherwise."""
    # TODO: spec section 2. Tip: datetime.strptime with two formats.
    raise NotImplementedError("parse_date")


def to_decimal(text: str) -> Decimal:
    """Turn '12.40' or '12,40' into Decimal('12.40'). Raise ValueError for anything else."""
    # TODO: spec section 3, last paragraph. Do not accept '12.4O', '--', '' or '-3'.
    raise NotImplementedError("to_decimal")


def parse_file(path: str | Path, growers: dict[str, str]) -> FileResult:
    """Parse one .kl3 file and validate every record against the spec.

    Returns a FileResult with:
      - records:  accepted records, in file order
      - rejects:  rejected and cancelled lines, sorted by line number
      - ignored_lines, truncated, count_mismatch: see spec sections 6 and 8
    """
    path = Path(path)
    result = FileResult(source_file=path.name)
    # TODO 1: read the file. Think about the byte order mark (encoding="utf-8-sig").
    # TODO 2: loop over lines with their 1-based line numbers; strip each line; skip blanks.
    # TODO 3: read header lines (#CENTRE, #DATE, #SHIFT, #UNIT, #END).
    # TODO 4: for R lines, apply the 9 checks of spec section 7 in order.
    # TODO 5: for X lines, cancel the matching accepted record (spec section 6).
    # TODO 6: count unknown line types; set truncated / count_mismatch (spec section 8).
    raise NotImplementedError("parse_file")
