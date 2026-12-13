"""Inspect downloaded CUC Text-Fabric files (Ugaritic/Hurrian/Akkadian), uga_heb.cog, Linear B, Linear Elamite, and check AES/DEAPS."""
from __future__ import annotations

import json
import pathlib
import re
from collections import Counter
import requests

ROOT = pathlib.Path(__file__).resolve().parents[2]
COMP_DIR = ROOT / "data" / "external" / "comparanda"
HDR = {"User-Agent": "BYBLOS-Research-Lab/1.0"}


def parse_tf_feature(path: pathlib.Path):
    """Parse standard Text-Fabric .tf feature file into {node_id: value}."""
    data = {}
    cur_node = 1
    in_body = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if not in_body:
            if line.strip() == "":
                in_body = True
            continue
        if not line:
            continue
        if "\t" in line:
            left, val = line.split("\t", 1)
            if "-" in left:
                a, b = map(int, left.split("-"))
                for n in range(a, b + 1):
                    data[n] = val
                cur_node = b + 1
            else:
                n = int(left)
                data[n] = val
                cur_node = n + 1
        else:
            data[cur_node] = line
            cur_node += 1
    return data


def inspect_cuc():
    otype = parse_tf_feature(COMP_DIR / "cuc_otype.tf")
    lang = parse_tf_feature(COMP_DIR / "cuc_language.tf")
    g_cons = parse_tf_feature(COMP_DIR / "cuc_g_cons.tf")
    sign = parse_tf_feature(COMP_DIR / "cuc_sign.tf")
    print("CUC otype counts:", Counter(otype.values()))
    print("CUC language counts:", Counter(lang.values()))
    print("CUC g_cons count:", len(g_cons), "sample:", list(g_cons.items())[:10])
    print("CUC sign count:", len(sign), "sample:", list(sign.items())[:15])
    # Count words per language
    lang_words = Counter()
    for n, w in g_cons.items():
        l = lang.get(n, "?")
        lang_words[l] += 1
    print("CUC words by language:", lang_words)


def fetch_aes_and_deaps():
    # Check simondschweitzer/aes files
    r = requests.get("https://api.github.com/repos/simondschweitzer/aes/contents/files", headers=HDR, timeout=20)
    if r.status_code == 200:
        files = r.json()
        print("AES files:", [(f["name"], f["size"]) for f in files[:10]])
        # Pick smallest .json file
        jsons = sorted([f for f in files if f["name"].endswith(".json")], key=lambda x: x["size"])
        if jsons:
            f = jsons[0]
            print("Fetching AES:", f["name"], f["size"])
            r2 = requests.get(f["download_url"], headers=HDR, timeout=40)
            if r2.status_code == 200:
                data = r2.json()
                sents = []
                for sid, sobj in list(data.items())[:1000]:
                    toks = [t.get("written_form", "") for t in sobj.get("token", []) if t.get("written_form")]
                    if toks:
                        sents.append(" ".join(toks))
                (COMP_DIR / "middle_egyptian_aes.txt").write_text("\n".join(sents) + "\n", encoding="utf-8")
                print(f"Saved Middle Egyptian: {len(sents)} sentences, {sum(len(s) for s in sents)} chars")

    # Check DEAPS KAI 10, 13, 26
    for name, url in [("kai10", "https://deaps.osu.edu/text_objects/11450"), ("kai13", "https://deaps.osu.edu/text_objects/11453-0"), ("kai26", "https://deaps.osu.edu/text_objects/11466")]:
        r = requests.get(url, headers=HDR, timeout=20)
        if r.status_code == 200:
            ph_chars = re.findall(r"[\U00010900-\U0001091F]+", r.text)
            heb_chars = re.findall(r"[\u05D0-\u05EA]+", r.text)
            print(f"DEAPS {name}: phoenician_unicode={len(ph_chars)}, hebrew_block={len(heb_chars)}")
            if ph_chars:
                (COMP_DIR / f"deaps_{name}_phoenician.txt").write_text(" ".join(ph_chars) + "\n", encoding="utf-8")
            elif heb_chars:
                (COMP_DIR / f"deaps_{name}_hebrew.txt").write_text(" ".join(heb_chars) + "\n", encoding="utf-8")


if __name__ == "__main__":
    inspect_cuc()
    fetch_aes_and_deaps()
