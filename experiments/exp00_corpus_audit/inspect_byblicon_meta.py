"""Inspect the Byblicon metadata, sign typegroups, and character normalization in elamicon.js."""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
txt = (ROOT / "data" / "external" / "elamicon.js").read_text(encoding="utf-8")

# Print the section right after the last BYBL inscription up to "Byblicon"
start = txt.find('b:"BYBL"')
end = txt.find('aO:"Byblicon"')
print(f"Byblicon block: {start} .. {end+40} (len={end-start})")

# Find where the inscription list ends (right after d')
dprime = txt.find('c:"d\'"', start)
after_inscr = txt[dprime:end+60]
print("=== AFTER INSCRIPTIONS (SIGN GROUPS & METADATA) ===")
# Split around key markers for readability
print(after_inscr[:4500])
print("\n=== REST OF METADATA ===")
print(after_inscr[4500:])
