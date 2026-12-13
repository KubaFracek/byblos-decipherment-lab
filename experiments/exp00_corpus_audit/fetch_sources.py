"""Download and record SHA-256 hashes of public primary reference sources for BYBLOS Research Lab."""
import hashlib
import json
import pathlib
import sys
from datetime import datetime, timezone
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
EXT_DIR = ROOT / "data" / "external"
EXT_DIR.mkdir(parents=True, exist_ok=True)

SOURCES = {
    "elamicon.js": {
        "url": "https://center-for-decipherment.ch/tool/elamicon.js",
        "description": "GEAS / Michael Maeder Online Corpus of Byblos Inscriptions (OCBI) Elm bundle",
    },
    "text-version-dunand.txt": {
        "url": "https://www.abjads.org/html/data/text-version-dunand.txt",
        "description": "Abjads transcription of Byblos tablets c and d in Dunand numbering",
    },
    "reconstructed-syllabic-phoenician.txt": {
        "url": "https://www.abjads.org/html/data/reconstructed-syllabic-phoenician.txt",
        "description": "Abjads reconstructed CV syllabic Phoenician (Tabnit & Eshmunazar II after Haelewyck)",
    },
}


def main():
    manifest = {
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(),
        "sources": {},
    }
    for fname, meta in SOURCES.items():
        dest = EXT_DIR / fname
        r = requests.get(meta["url"], timeout=30)
        r.raise_for_status()
        dest.write_bytes(r.content)
        sha = hashlib.sha256(r.content).hexdigest()
        manifest["sources"][fname] = {
            "url": meta["url"],
            "description": meta["description"],
            "bytes": len(r.content),
            "sha256": sha,
            "last_modified": r.headers.get("Last-Modified"),
        }
        print(f"Saved {fname}: {len(r.content)} bytes, sha256={sha[:16]}...")

    (EXT_DIR / "sources_manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("Manifest written to", EXT_DIR / "sources_manifest.json")


if __name__ == "__main__":
    main()
