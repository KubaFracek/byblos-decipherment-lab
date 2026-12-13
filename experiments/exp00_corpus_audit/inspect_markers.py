"""Inspect normalization functions (_t, oe) and all non-PUA markers in Byblos OCBI inscriptions."""
import pathlib
import re
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parents[2]
txt = (ROOT / "data" / "external" / "elamicon.js").read_text(encoding="utf-8")

# Find definitions of _t and oe
for name in ["function _t", "var _t", ",_t=", "function oe", "var oe", ",oe="]:
    idx = txt.find(name)
    if idx != -1:
        print(f"Found {name} at {idx}:")
        print(txt[max(0, idx-50):idx+500])
        print("-" * 60)

# Extract all BYBL/BYBL? records
inscr = re.findall(
    r'\{a:(\d+),b:"(BYBL\??)",c:"([^"]+)",d:([^,]+),e:X\("([^"]+)"\),f:"([^"]+)",g:"((?:[^"\\]|\\.)*)"\}',
    txt,
)
print(f"Extracted {len(inscr)} records.")
non_pua = Counter()
pua = Counter()
for a, b, c, d, e, f, g in inscr:
    raw = g.encode("utf-8").decode("unicode_escape")
    for ch in raw:
        cp = ord(ch)
        if 0xE000 <= cp <= 0xF8FF:
            pua[cp] += 1
        elif ch not in "\n \t":
            non_pua[ch] += 1

print("Non-PUA non-whitespace chars in BYBL inscriptions:", non_pua)
print("Unique PUA codepoints in BYBL inscriptions:", len(pua), f"range U+{min(pua):04X}..U+{max(pua):04X}")
