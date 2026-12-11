"""Tests for the ONO HTML parser."""
import importlib.util
import sys
import types
import unittest
from pathlib import Path

# Load the parser without importing Home Assistant's integration package.
ROOT = Path(__file__).resolve().parents[1]
PACKAGE = types.ModuleType("tank_ono_test")
PACKAGE.__path__ = [str(ROOT / "custom_components" / "tank_ono")]
sys.modules["tank_ono_test"] = PACKAGE

for module_name in ("const", "parser"):
    spec = importlib.util.spec_from_file_location(
        f"tank_ono_test.{module_name}",
        ROOT / "custom_components" / "tank_ono" / f"{module_name}.py",
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)

parse_prices = sys.modules["tank_ono_test.parser"].parse_prices


class ParsePricesTests(unittest.TestCase):
    def test_split_superscript_prices(self):
        html = """
        <html><body>
          <div>NATURAL 95</div><div>36<sup>50</sup></div><div>1<sup>502</sup></div>
          <div>NATURAL 95+</div><div>36<sup>90</sup></div><div>1<sup>519</sup></div>
          <div>NATURAL 98</div><div>38<sup>50</sup></div><div>1<sup>584</sup></div>
          <div>DIESEL</div><div>38<sup>90</sup></div><div>1<sup>601</sup></div>
          <div>DIESEL+</div><div>39<sup>50</sup></div><div>1<sup>626</sup></div>
          <div>LPG</div><div>23<sup>50</sup></div><div>0<sup>967</sup></div>
          <div>AD BLUE</div><div>12<sup>90</sup></div><div>0<sup>531</sup></div>
          <div>OM</div><div>99<sup>00</sup></div><div>4<sup>074</sup></div>
          <div>NM</div><div>649<sup>00</sup></div><div>26<sup>708</sup></div>
        </body></html>
        """
        prices = parse_prices(html)
        self.assertEqual(prices["diesel"], {"czk": 38.90, "eur": 1.601})
        self.assertEqual(prices["natural_95"], {"czk": 36.50, "eur": 1.502})
        self.assertEqual(prices["nm"], {"czk": 649.00, "eur": 26.708})
        self.assertEqual(len(prices), 9)

    def test_decimal_text_prices(self):
        html = """
        <div>NATURAL 95</div><div>36.50</div><div>1.502</div>
        <div>DIESEL</div><div>38.90</div><div>1.601</div>
        """
        prices = parse_prices(html)
        self.assertEqual(prices["natural_95"], {"czk": 36.5, "eur": 1.502})
        self.assertEqual(prices["diesel"], {"czk": 38.9, "eur": 1.601})


if __name__ == "__main__":
    unittest.main()
