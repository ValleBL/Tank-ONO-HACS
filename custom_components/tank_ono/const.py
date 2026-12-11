"""Constants for the Tank ONO integration."""
from typing import Final

DOMAIN: Final = "tank_ono"
CONF_FUELS: Final = "fuels"
CONF_CURRENCIES: Final = "currencies"
CONF_SCAN_INTERVAL: Final = "scan_interval"
CURRENCIES: Final = ("czk", "eur")
DEFAULT_CURRENCIES: Final = CURRENCIES
DEFAULT_SCAN_INTERVAL: Final = 3600
MIN_SCAN_INTERVAL: Final = 3600
MAX_SCAN_INTERVAL: Final = 24 * 3600
SCAN_INTERVAL_STEP: Final = 3600
DEFAULT_FUELS: Final = (
    "natural_95",
    "natural_95_plus",
    "natural_98",
    "diesel",
    "diesel_plus",
    "lpg",
    "adblue",
    "om",
    "nm",
)

SOURCE_URL: Final = "https://m.tank-ono.cz/cz/index.php?page=cenik"

# Product labels as they appear on the ONO price list.
FUEL_TYPES: Final = {
    "natural_95": {
        "label": "Natural 95",
        "pattern": r"NATURAL\s*95(?!\s*\+)",
    },
    "natural_95_plus": {
        "label": "Natural 95+",
        "pattern": r"NATURAL\s*95\s*\+",
    },
    "natural_98": {
        "label": "Natural 98",
        "pattern": r"NATURAL\s*98",
    },
    "diesel": {
        "label": "Diesel",
        "pattern": r"DIESEL(?!\s*\+)",
    },
    "diesel_plus": {
        "label": "Diesel+",
        "pattern": r"DIESEL\s*\+",
    },
    "lpg": {
        "label": "LPG",
        "pattern": r"\bLPG\b",
    },
    "adblue": {
        "label": "AdBlue",
        "pattern": r"AD\s*BLUE",
    },
    "om": {
        "label": "OM",
        "pattern": r"\bOM\b",
    },
    "nm": {
        "label": "NM",
        "pattern": r"\bNM\b",
    },
}
