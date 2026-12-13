"""Fetch compact samples of Middle Egyptian (AES), Amarna Akkadian (ORACC), and Phoenician KAI 10/26 (DEAPS)."""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
COMP_DIR = ROOT / "data" / "external" / "comparanda"
COMP_DIR.mkdir(parents=True, exist_ok=True)
HDR = {"User-Agent": "BYBLOS-Research-Lab/1.0"}


def get(url, timeout=25):
    try:
        r = requests.get(url, timeout=timeout, headers=HDR)
        if r.status_code == 200:
            return r
        print(f"HTTP {r.status_code}: {url}")
    except Exception as e:
        print(f"ERR {e}: {url}")
    return None


def fetch_egyptian():
    r = get("https://api.github.com/repos/simondschweitzer/aes/contents/files")
    if not r:
        return
    files = r.json()
    # Pick compact literary/religious files under 3 MB
    picked = [f for f in files if f["name"].endswith(".json") and 100_000 < f["size"] < 3_000_000]
    picked.sort(key=lambda x: x["size"])
    print("AES candidate files:", [(f["name"], f["size"]) for f in picked[:5]])
    if picked:
        f = picked[0]
        r2 = get(f["download_url"])
        if r2:
            data = r2.json()
            # Extract clean transliterated sentences (first 600 sentences)
            sents = []
            for sid, sobj in list(data.items())[:600]:
                toks = [t.get("written_form", "") for t in sobj.get("token", []) if t.get("written_form")]
                if toks:
                    sents.append(" ".join(toks))
            out = COMP_DIR / "middle_egyptian_aes.txt"
            out.write_text("\n".join(sents) + "\n", encoding="utf-8")
            print(f"Saved Middle Egyptian ({f['name']}): {len(sents)} sentences, {sum(len(s) for s in sents)} chars")


def fetch_amarna_akkadian():
    # Try ORACC aemw/amarna corpus.json
    for base in ["https://oracc.museum.upenn.edu/aemw/amarna", "http://oracc.ub.uni-muenchen.de/aemw/amarna"]:
        r = get(f"{base}/corpus.json")
        if r:
            corp = r.json()
            members = list(corp.get("members", {}).items())
            print(f"ORACC Amarna members: {len(members)} from {base}")
            texts = []
            for tid, rel in members[:25]:
                r2 = get(f"{base}/{rel}")
                if not r2:
                    continue
                doc = r2.json()
                # Recursively collect lemmatized/syllabic form strings ("f" -> "form")
                words = []
                def walk(node):
                    if isinstance(node, dict):
                        if node.get("node") == "l" and "f" in node:
                            frm = node["f"].get("form")
                            if frm:
                                words.append(frm)
                        for v in node.values():
                            walk(v)
                    elif isinstance(node, list):
                        for item in node:
                            walk(item)
                walk(doc)
                if words:
                    texts.append({"id": tid, "words": words})
            out = COMP_DIR / "amarna_akkadian_oracc.json"
            out.write_text(json.dumps(texts, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Saved Amarna Akkadian: {len(texts)} tablets, {sum(len(t['words']) for t in texts)} words")
            return


def fetch_deaps_phoenician():
    # Fetch KAI 10 (11450) and KAI 26 (11466) pages and inspect if clean transliteration is embedded
    for name, url in [("kai10", "https://deaps.osu.edu/text_objects/11450"), ("kai26", "https://deaps.osu.edu/text_objects/11466")]:
        r = get(url)
        if r:
            # Check for Phoenician Unicode block U+10900..U+1091F or Semitic transliteration
            ph_chars = re.findall(r"[\U00010900-\U0001091F]+", r.text)
            print(f"DEAPS {name}: status=200, Phoenician Unicode tokens={len(ph_chars)}")
            if ph_chars:
                out = COMP_DIR / f"deaps_{name}_phoenician.txt"
                out.write_text(" ".join(ph_chars) + "\n", encoding="utf-8")


if __name__ == "__main__":
    fetch_egyptian()
    fetch_amarna_akkadian()
    fetch_deaps_phoenician()
