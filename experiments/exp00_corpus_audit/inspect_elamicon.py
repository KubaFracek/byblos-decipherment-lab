"""Inspect Elm bundle structure of GEAS elamicon.js for Byblos OCBI extraction."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
txt = (ROOT / "data" / "external" / "elamicon.js").read_text(encoding="utf-8")

# 1. Find all occurrences of "BYBL" or Byblos-related definitions
print("Total length:", len(txt))

# Find Byblos PUA characters (U+E400 - U+E5FF)
pua_spans = [(m.start(), m.end()) for m in re.finditer(r"[\uE400-\uE5FF]+", txt)]
print("PUA E400-E5FF spans:", len(pua_spans))
if pua_spans:
    print("First PUA E400-E5FF at:", pua_spans[0], "Last at:", pua_spans[-1])

# Cluster PUA spans into regions separated by > 2000 chars
regions = []
for s, e in pua_spans:
    if not regions or s - regions[-1][1] > 2000:
        regions.append([s, e, 1])
    else:
        regions[-1][1] = e
        regions[-1][2] += 1

print("\nPUA regions:")
for i, (s, e, cnt) in enumerate(regions):
    print(f"Region {i}: {s}..{e} (len={e-s}, spans={cnt})")
    print("  START:", repr(txt[max(0, s-120):s+200]))
    print("  END:  ", repr(txt[max(0, e-120):e+200]))

# Find all records with b:"BYBL" or f:"BYBL" or similar
inscr = re.findall(r'\{a:(\d+),b:"([^"]+)",c:"([^"]+)",d:([^,]+),e:X\("([^"]+)"\),f:"([^"]+)",g:"((?:[^"\\]|\\.)*)"\}', txt)
print(f"\nFound {len(inscr)} inscription records matching pattern.")
bybl_inscr = [r for r in inscr if r[1] == "BYBL" or "byblos" in r[4].lower()]
print(f"Byblos records: {len(bybl_inscr)}")
for r in bybl_inscr:
    a, b, c, d, e, f, g = r
    lines = g.replace("\\n", "\n").strip().splitlines()
    print(f"  a={a} b={b} c={c!r} plate={e} lines={len(lines)} chars={sum(len(l) for l in lines)}")
