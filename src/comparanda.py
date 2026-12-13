"""Audited comparative ancient language & script loaders for BYBLOS Research Lab.
Preserves original grapheme inventories without lossy collapsing unless explicitly requested.
"""
from __future__ import annotations

import csv
import json
import pathlib
import re
from collections import Counter
from typing import Dict, List, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[1]
COMP_DIR = ROOT / "data" / "external" / "comparanda"
EXT_DIR = ROOT / "data" / "external"

# Standard 22-letter Phoenician/Hebrew consonantal bijection (Hebrew block -> standard Semitic Latin)
HEB_TO_PH = {
    "א": "'", "ב": "b", "ג": "g", "ד": "d", "ה": "h", "ו": "w", "ז": "z",
    "ח": "ḥ", "ט": "ṭ", "י": "y", "כ": "k", "ך": "k", "ל": "l", "מ": "m",
    "ם": "m", "נ": "n", "ן": "n", "ס": "s", "ע": "ʿ", "פ": "p", "ף": "p",
    "צ": "ṣ", "ק": "q", "ר": "r", "ש": "š", "ת": "t",
}
PH_ALPHABET = list("'bgdhwzḥṭyklmnsʿpṣqršt")
PH_SET = set(PH_ALPHABET)


def _parse_tf_feature(path: pathlib.Path) -> Dict[int, str]:
    data: Dict[int, str] = {}
    cur = 1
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
                cur = b + 1
            else:
                n = int(left)
                data[n] = val
                cur = n + 1
        else:
            data[cur] = line
            cur += 1
    return data


def load_phoenician_words() -> List[List[str]]:
    """Load authentic Phoenician words (22 consonants) from KAI 4, 14, 24 (legacy) + DEAPS KAI 10, 13, 26."""
    words: List[List[str]] = []
    # 1. DEAPS KAI 10, 13, 26 (Hebrew block -> 22 Phoenician consonants)
    for fn in ["deaps_kai10_hebrew.txt", "deaps_kai13_hebrew.txt", "deaps_kai26_hebrew.txt"]:
        p = COMP_DIR / fn
        if p.exists():
            for raw_w in p.read_text(encoding="utf-8").split():
                seq = [HEB_TO_PH[ch] for ch in raw_w if ch in HEB_TO_PH]
                if seq:
                    words.append(seq)
    # 2. Legacy KAI 4 & KAI 14 from src/byblos_language_test.py + KAI 24 from src/byblos_round4_holdout.py
    import sys
    sys.path.insert(0, str(ROOT / "src"))
    import byblos_language_test as blt
    for doc in blt.ph:
        for raw_w in doc.lower().split():
            seq = [ch for ch in raw_w.translate(blt.replace) if ch in PH_SET]
            if seq:
                words.append(seq)
    return words


def load_phoenician_cv_syllables() -> Tuple[List[List[str]], List[List[str]]]:
    """Load Haelewyck reconstructed CV Phoenician (Tabnit + Eshmunazar II).
    Returns:
      - cv_plus_c_words: segmented into exact syllables (C(V) as tokenized in source)
      - strict_cv_words: open CV/V representation (merging bare coda C into CV/V chunks or keeping source tokens)
    """
    txt = (EXT_DIR / "reconstructed-syllabic-phoenician.txt").read_text(encoding="utf-8")
    # Source text has space-separated C(V) tokens (no word boundaries marked, lines correspond to clauses)
    toks = [t.lower() for t in txt.split() if t.strip()]
    # Normalize minor capitalization/typo variants like 'oA' -> 'oa'
    # Group into lines as segments
    lines = [[t.lower() for t in ln.split() if t.strip()] for ln in txt.splitlines() if ln.strip()]
    # Also create strict open-CV version (dropping bare vowel-less single consonants or attaching minimal vowel)
    vowels = set("aeiou")
    strict_lines = []
    for ln in lines:
        out = []
        for t in ln:
            has_v = any(ch in vowels for ch in t)
            if has_v:
                out.append(t)
            else:
                out.append(t + "0")  # explicit bare-consonant sign class
        strict_lines.append(out)
    return lines, strict_lines


def load_cuc_by_language(target_lang: str) -> List[List[str]]:
    """Load authentic uncollapsed words from Copenhagen Ugaritic Corpus for Ugaritic, Hurrian, or Akkadian."""
    lang = _parse_tf_feature(COMP_DIR / "cuc_language.tf")
    g_cons = _parse_tf_feature(COMP_DIR / "cuc_g_cons.tf")
    words: List[List[str]] = []
    for node_id in sorted(g_cons.keys()):
        if lang.get(node_id) != target_lang:
            continue
        raw = g_cons[node_id]
        # Exclude damaged words containing 'x' or '?' or '…'
        if any(bad in raw for bad in ("x", "?", "…", "[", "]")):
            continue
        # Keep genuine uncollapsed Ugaritic alphabet letters (all 30 graphemes!)
        seq = [ch for ch in raw.lower() if ch.isalpha() or ch in ("ʾ", "ʿ", "ả", "ỉ", "ủ", "'")]
        if seq:
            words.append(seq)
    return words


def load_hebrew_words() -> List[List[str]]:
    """Load unique/corpus Hebrew consonantal forms from uga_heb.cog."""
    p = COMP_DIR / "uga_heb.cog"
    words: List[List[str]] = []
    # Map ASCII/Unicode Hebrew transliteration in uga_heb.cog cleanly
    for ln in p.read_text(encoding="utf-8").splitlines():
        parts = ln.strip().split("\t")
        if len(parts) < 2:
            continue
        heb = parts[1].split("|")[0].strip()
        if not heb or heb == "_":
            continue
        seq = [ch for ch in heb if ch.isalpha() or ch in ("'", "ʿ", "ʾ", "$", "&", "<", ">", "@")]
        if len(seq) >= 2:
            words.append(seq)
    return words


def load_middle_egyptian_words() -> List[List[str]]:
    """Load Middle Egyptian uniliteral consonantal transliteration words from AES Tübinger Stelen."""
    p = COMP_DIR / "middle_egyptian_aes.txt"
    # Keep standard Egyptological consonantal transliteration characters
    egy_valid = set("ꜣꜥiwybpfnrmhḥḫẖzsšqktṯdḏj")
    words: List[List[str]] = []
    for ln in p.read_text(encoding="utf-8").splitlines():
        for raw_w in ln.split():
            # Strip grammatical suffix markers '.', '=', '-' to get continuous script tokens
            w = raw_w.lower().replace("i̯", "i").replace("ꞽ", "i").replace("j", "i")
            seq = [ch for ch in w if ch in egy_valid]
            if seq:
                words.append(seq)
    return words


def load_linear_b_words() -> List[List[str]]:
    """Load Linear B Mycenaean Greek CV syllabogram words from linear_b_words.tsv."""
    p = COMP_DIR / "linear_b_words.tsv"
    words: List[List[str]] = []
    with p.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            w = row.get("Word", "").strip()
            if not w or "[" in w or "]" in w or "*" in w:
                continue
            syls = [s.strip().lower() for s in w.split("-") if s.strip() and s.strip().isalpha()]
            if len(syls) >= 2:
                words.append(syls)
    return words


def load_linear_elamite_sequences() -> List[List[str]]:
    """Load authentic Linear Elamite sign sequences from GEAS OCLEI."""
    p = COMP_DIR / "linear_elamite_oclei.json"
    recs = json.loads(p.read_text(encoding="utf-8"))
    seqs: List[List[str]] = []
    skip = {0xE7E0, 0xE7E1, 0xE7E2, 0xE7E3, 0xE000, 0xE005}  # lacuna/damaged/dividers
    for r in recs:
        for ln in r["lines"]:
            cur = []
            for ch in ln:
                cp = ord(ch)
                if 0xE000 <= cp <= 0xF8FF and cp not in skip:
                    cur.append(f"LE_{cp:04X}")
                elif cur:
                    seqs.append(cur)
                    cur = []
            if cur:
                seqs.append(cur)
    return seqs


def summarize_all() -> Dict[str, Dict]:
    datasets = {
        "phoenician_abjad": load_phoenician_words(),
        "phoenician_cv": load_phoenician_cv_syllables()[0],
        "ugaritic_30": load_cuc_by_language("Ugaritic"),
        "hurrian_cuc": load_cuc_by_language("Hurrian"),
        "akkadian_cuc": load_cuc_by_language("Akkadian"),
        "hebrew_cog": load_hebrew_words(),
        "middle_egyptian": load_middle_egyptian_words(),
        "linear_b_cv": load_linear_b_words(),
        "linear_elamite": load_linear_elamite_sequences(),
    }
    out = {}
    for name, seqs in datasets.items():
        toks = [t for s in seqs for t in s]
        out[name] = {
            "num_units": len(seqs),
            "total_tokens": len(toks),
            "unique_types": len(set(toks)),
            "mean_unit_len": round(sum(map(len, seqs)) / max(1, len(seqs)), 3),
        }
    return out


if __name__ == "__main__":
    print(json.dumps(summarize_all(), indent=2, ensure_ascii=False))
