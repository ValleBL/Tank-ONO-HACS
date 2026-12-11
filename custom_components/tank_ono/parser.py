"""HTML parser for the public Tank ONO price list."""
from __future__ import annotations

import re
from collections.abc import Mapping

from bs4 import BeautifulSoup

from .const import FUEL_TYPES


_NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)?")
_WHITESPACE_RE = re.compile(r"\s+")


class TankOnoParseError(ValueError):
    """Raised when the ONO page cannot be parsed safely."""


def _to_price(tokens: list[str], start: int) -> tuple[float, int]:
    """Read one price, supporting superscript decimal fragments.

    The mobile page currently renders prices like `36` followed by a
    superscript `50`. Depending on HTML serialization this can appear as
    `36 50` or `36.50`, so both forms are supported.
    """
    token = tokens[start]
    if "." in token or "," in token:
        return float(token.replace(",", ".")), start + 1

    if start + 1 >= len(tokens):
        raise TankOnoParseError("Incomplete price value")

    fraction = tokens[start + 1]
    if not fraction.isdigit():
        raise TankOnoParseError("Invalid decimal part")

    # Superscript fragments on the ONO page have two or three digits.
    if len(fraction) not in (2, 3):
        raise TankOnoParseError("Unexpected decimal precision")

    return float(f"{token}.{fraction}"), start + 2


def parse_prices(html: str) -> dict[str, dict[str, float]]:
    """Extract CZK and EUR prices for all known products."""
    soup = BeautifulSoup(html, "html.parser")
    text = _WHITESPACE_RE.sub(" ", soup.get_text(" ", strip=True)).upper()

    # Find all product labels first. This also lets us bound each product's
    # numeric section and prevents a missing value from consuming the next one.
    matches: list[tuple[int, int, str]] = []
    for fuel_id, definition in FUEL_TYPES.items():
        match = re.search(definition["pattern"], text, flags=re.IGNORECASE)
        if match:
            matches.append((match.start(), match.end(), fuel_id))

    matches.sort(key=lambda item: item[0])
    results: dict[str, dict[str, float]] = {}

    for index, (start, end, fuel_id) in enumerate(matches):
        section_end = matches[index + 1][0] if index + 1 < len(matches) else len(text)
        section = text[end:section_end]
        tokens = _NUMBER_RE.findall(section)

        if len(tokens) < 2:
            continue

        try:
            czk, next_index = _to_price(tokens, 0)
            eur, _ = _to_price(tokens, next_index)
        except (TankOnoParseError, ValueError):
            continue

        # Prices are positive and should be plausible. This is a guard against
        # accidentally interpreting navigation or unrelated page numbers.
        if czk <= 0 or eur <= 0 or czk > 10000 or eur > 1000:
            continue

        results[fuel_id] = {"czk": czk, "eur": eur}

    if not results:
        raise TankOnoParseError("No fuel prices found in the ONO page")

    return results
