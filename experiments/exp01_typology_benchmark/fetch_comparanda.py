"""Fetch compact, audited comparative ancient language corpora for Stage B benchmark and Stage E decipherment."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
COMP_DIR = ROOT / "data" / "external" / "comparanda"
COMP_DIR.mkdir(parents=True, exist_ok=True)


def fetch_text(url: str, timeout: int = 25) -> str | None:
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": "BYBLOS-Research-Lab/1.0"})
        if r.status_code == 200:
            return r.text
        print(f"  HTTP {r.status_code} for {url}")
    except Exception as e:
        print(f"  ERR {e} for {url}")
    return None


def main():
    manifest = {}

    # 1. Nacryos/ancient-scripts-datasets (Luo et al. 2021) - Ugaritic-Hebrew & Linear B
    hf_files = {
        "uga_heb.cog": "https://huggingface.co/datasets/Nacryos/ancient-scripts-datasets/resolve/main/data/ugaritic/uga-heb.no_spe.cog",
        "linear_b_words.tsv": "https://huggingface.co/datasets/Nacryos/ancient-scripts-datasets/resolve/main/data/linear_b/linear_b_words.tsv",
        "linear_b_signs.tsv": "https://huggingface.co/datasets/Nacryos/ancient-scripts-datasets/resolve/main/data/linear_b/linear_b_signs.tsv",
    }
    for fname, url in hf_files.items():
        txt = fetch_text(url)
        if txt:
            p = COMP_DIR / fname
            p.write_text(txt, encoding="utf-8")
            manifest[fname] = {"url": url, "bytes": len(txt.encode("utf-8")), "sha256": hashlib.sha256(txt.encode("utf-8")).hexdigest()}
            print(f"Saved {fname}: {len(txt)} chars, {len(txt.splitlines())} lines")

    # 2. Check DT-UCPH/cuc repo structure via GitHub API to grab compact sign/language/g_cons TF files (or check sizes first)
    api = fetch_text("https://api.github.com/repos/DT-UCPH/cuc/contents/tf")
    if api:
        entries = json.loads(api)
        versions = [e["name"] for e in entries if e["type"] == "dir"]
        print("CUC TF versions:", versions)
        if versions:
            ver = sorted(versions)[-1]
            files_json = fetch_text(f"https://api.github.com/repos/DT-UCPH/cuc/contents/tf/{ver}")
            if files_json:
                files = json.loads(files_json)
                wanted = {"g_cons.tf", "language.tf", "tablet.tf", "trailer.tf", "otype.tf", "sign.tf"}
                for f in files:
                    if f["name"] in wanted and f["size"] < 2_000_000:
                        txt = fetch_text(f["download_url"])
                        if txt:
                            outp = COMP_DIR / f"cuc_{f['name']}"
                            outp.write_text(txt, encoding="utf-8")
                            manifest[outp.name] = {"url": f["download_url"], "bytes": len(txt.encode("utf-8")), "sha256": hashlib.sha256(txt.encode("utf-8")).hexdigest()}
                            print(f"Saved {outp.name}: {len(txt)} chars")

    # 3. Extract Linear Elamite corpus directly from local data/external/elamicon.js (already verified on disk!)
    elam_js = (ROOT / "data" / "external" / "elamicon.js").read_text(encoding="utf-8")
    # Linear Elamite inscriptions are right at the start of M=...
    le_end = elam_js.find('b:"BYBL"')
    le_slice = elam_js[:le_end]
    le_recs = re.findall(
        r'\{a:(\d+),b:"([^"]+)",c:"([^"]+)",d:([^,]+),e:X\("([^"]+)"\),f:"([^"]+)",g:"((?:[^"\\]|\\.)*)"\}',
        le_slice,
    )
    le_out = []
    for a, b, c, d, e, f, g in le_recs:
        if "linear-elam" in e and "Fake" not in c:
            decoded = json.loads('"' + g + '"')
            lines = [ln.strip() for ln in decoded.strip().splitlines() if ln.strip()]
            le_out.append({"id": f"{b}_{c}", "dir": int(a), "lines": lines})
    (COMP_DIR / "linear_elamite_oclei.json").write_text(json.dumps(le_out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Extracted {len(le_out)} Linear Elamite inscriptions from local elamicon.js")

    (COMP_DIR / "comparanda_manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
