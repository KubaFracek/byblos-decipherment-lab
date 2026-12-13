"""Parser and audited loader for the GEAS / Maeder Online Corpus of Byblos Inscriptions (OCBI)
extracted from data/external/elamicon.js, alongside cross-alignment with Dunand (abjads.org) c/d.
"""
from __future__ import annotations

import hashlib
import json
import pathlib
import re
from collections import Counter, defaultdict
from dataclasses import dataclass, asdict
from typing import Dict, List, Optional, Tuple

ROOT = pathlib.Path(__file__).resolve().parents[1]
ELAMICON_PATH = ROOT / "data" / "external" / "elamicon.js"

# Direction codes in Elamicon: 1=LTR, 2=RTL, 4=vertical
DIR_MAP = {1: "LTR", 2: "RTL", 4: "VERTICAL"}

# Canonical Dunand 1945 + 1978 inscription IDs
DUNAND_1945_IDS = {"a", "b", "c", "d", "e", "f (face a = verso)", "f (face b = recto)", "g", "h", "i", "j"}
DUNAND_1978_IDS = {"k", "l", "m", "n"}


@dataclass
class Token:
    raw_char: str
    codepoint: str  # e.g., "U+E410"
    is_uncertain: bool  # followed by 's' in raw stream
    is_damaged: bool  # 'x' placeholder (single unreadable sign)
    is_lacuna: bool  # 'a' placeholder (broken edge / unknown length)
    is_word_divider: bool = False  # syl9_001 (vertical word divider on b, i, j, k, m, q)
    syl9_group: Optional[str] = None  # canonical variant group ID from Syl9 (e.g., "syl9_002")
    init_syl_group: Optional[str] = None  # coarse group ID from Initial Syllabary


@dataclass
class Inscription:
    record_id: str
    corpus_tag: str  # "BYBL" or "BYBL?"
    direction: str
    plate: str
    tier: str  # "dunand_1945", "dunand_1978", "geas_bybl_extra", "geas_tentative"
    is_variant_duplicate: bool
    lines: List[List[Token]]


def _extract_byblicon_slice(txt: str) -> str:
    start = txt.find('b:"BYBL"')
    end = txt.find('aO:"Byblicon"')
    if start == -1 or end == -1:
        raise ValueError("Could not locate Byblicon block in elamicon.js")
    return txt[max(0, start - 200) : end + 100]


def inspect_mt_marker(txt: str) -> str:
    m = re.search(r'\bmt\s*=\s*"([^"]+)"', txt)
    if m:
        val = json.loads('"' + m.group(1) + '"')
        return f"{val!r} (U+{ord(val[0]):04X})" if val else repr(val)
    return "NOT_FOUND"


def parse_grouping_tables(byb_txt: str) -> Dict[str, Dict[str, str]]:
    """Extract all sign grouping tables (syl1..syl9, Initial Syllabary) mapping PUA char -> group ID."""
    tables: Dict[str, Dict[str, str]] = {}
    for m in re.finditer(r'\{c:"([^"]+)",h:"([^"]+)",av:oe\("((?:[^"\\]|\\.)*)"\)\}', byb_txt):
        cid, title, raw = m.group(1), m.group(2), m.group(3)
        decoded = json.loads('"' + raw + '"')
        lines = [ln.strip() for ln in decoded.strip().splitlines() if ln.strip()]
        mapping: Dict[str, str] = {}
        for gi, ln in enumerate(lines, 1):
            gid = f"{cid}_{gi:03d}"
            for ch in ln:
                if 0xE000 <= ord(ch) <= 0xF8FF and ord(ch) not in (0xE7E0, 0xE7E1, 0xE7E2, 0xE7E3):
                    mapping[ch] = gid
        tables[cid] = mapping
    return tables


def parse_embedded_sound_hints(byb_txt: str) -> Dict[str, str]:
    """Extract Mader's embedded sound-value notes U=... (treated strictly as external prior hypotheses)."""
    m = re.search(r'U=oe\("((?:[^"\\]|\\.)*)"\)', byb_txt)
    if not m:
        return {}
    decoded = json.loads('"' + m.group(1) + '"')
    hints = {}
    for ln in decoded.strip().splitlines():
        parts = ln.strip().split()
        if len(parts) == 2:
            val, chars = parts
            cps = "+".join(f"U+{ord(c):04X}" for c in chars)
            hints[cps] = val
    return hints


def _tokenize_line(
    line_str: str,
    syl9_map: Dict[str, str],
    init_map: Dict[str, str],
) -> List[Token]:
    """Parse one OCBI line string.
    In Elamicon Byblos encoding:
      - PUA char (U+E400..U+E5FF): a specific sign variant glyph
      - 's' immediately following a sign: marks that preceding sign as uncertain/damaged (renders U+E7E1/2 diacritic)
      - 'x': unreadable single sign placeholder (renders U+E7E3)
      - 'a': broken edge / lacuna of indeterminate length (renders U+E7E0)
    """
    tokens: List[Token] = []
    for ch in line_str.strip():
        if ch == "s":
            if tokens:
                tokens[-1].is_uncertain = True
            continue
        if ch == "x":
            tokens.append(
                Token(
                    raw_char="x",
                    codepoint="DAMAGED",
                    is_uncertain=True,
                    is_damaged=True,
                    is_lacuna=False,
                )
            )
            continue
        if ch == "a":
            tokens.append(
                Token(
                    raw_char="a",
                    codepoint="LACUNA",
                    is_uncertain=True,
                    is_damaged=False,
                    is_lacuna=True,
                )
            )
            continue
        cp = ord(ch)
        if 0xE000 <= cp <= 0xF8FF:
            s9 = syl9_map.get(ch, f"UNGRP_U+{cp:04X}")
            tokens.append(
                Token(
                    raw_char=ch,
                    codepoint=f"U+{cp:04X}",
                    is_uncertain=False,
                    is_damaged=False,
                    is_lacuna=False,
                    is_word_divider=(s9 == "syl9_001"),
                    syl9_group=s9,
                    init_syl_group=init_map.get(ch, f"UNGRP_U+{cp:04X}"),
                )
            )
        elif ch.isspace():
            continue
        else:
            raise ValueError(f"Unexpected character {ch!r} (U+{cp:04X}) in OCBI line {line_str!r}")
    return tokens


def load_ocbi(path: pathlib.Path = ELAMICON_PATH) -> Tuple[List[Inscription], Dict[str, Dict[str, str]], Dict[str, str], str]:
    txt = path.read_text(encoding="utf-8")
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    byb_txt = _extract_byblicon_slice(txt)
    tables = parse_grouping_tables(byb_txt)
    syl9_map = tables.get("syl9", {})
    init_map = tables.get("search", {})
    hints = parse_embedded_sound_hints(byb_txt)

    inscr_raw = re.findall(
        r'\{a:(\d+),b:"(BYBL\??)",c:"([^"]+)",d:([^,]+),e:X\("([^"]+)"\),f:"([^"]+)",g:"((?:[^"\\]|\\.)*)"\}',
        byb_txt,
    )
    inscriptions: List[Inscription] = []
    for a_str, b_tag, cid, _d, plate, _f, g_raw in inscr_raw:
        cid_clean = cid.strip()
        decoded = json.loads('"' + g_raw + '"')
        raw_lines = [ln for ln in decoded.strip().splitlines() if ln.strip()]
        parsed_lines = [_tokenize_line(ln, syl9_map, init_map) for ln in raw_lines]

        if b_tag == "BYBL?":
            tier = "geas_tentative"
        elif cid_clean in DUNAND_1945_IDS:
            tier = "dunand_1945"
        elif cid_clean in DUNAND_1978_IDS:
            tier = "dunand_1978"
        else:
            tier = "geas_bybl_extra"

        # Flag alternate reading variants so they are never double-counted in corpus stats
        is_var_dup = any(v in cid_clean for v in ("Var. 2", "Var. 3"))

        inscriptions.append(
            Inscription(
                record_id=cid_clean,
                corpus_tag=b_tag,
                direction=DIR_MAP.get(int(a_str), f"CODE_{a_str}"),
                plate=plate,
                tier=tier,
                is_variant_duplicate=is_var_dup,
                lines=parsed_lines,
            )
        )
    return inscriptions, tables, hints, sha


def export_clean_corpus(out_dir: pathlib.Path) -> Dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    inscriptions, tables, hints, sha = load_ocbi()
    syl9_map = tables["syl9"]

    # Build canonical sign catalog
    sign_counts_dunand = Counter()
    sign_counts_bybl = Counter()
    sign_inscriptions = defaultdict(set)
    for ins in inscriptions:
        if ins.is_variant_duplicate:
            continue
        for ln in ins.lines:
            for tok in ln:
                if tok.is_damaged or tok.is_lacuna or tok.is_word_divider:
                    continue
                if ins.corpus_tag == "BYBL":
                    sign_counts_bybl[tok.syl9_group] += 1
                    sign_inscriptions[tok.syl9_group].add(ins.record_id)
                if ins.tier in ("dunand_1945", "dunand_1978"):
                    sign_counts_dunand[tok.syl9_group] += 1

    # Serialize full structured JSON
    corpus_json = {
        "source_file": "data/external/elamicon.js",
        "source_sha256": sha,
        "num_records": len(inscriptions),
        "syl9_num_groups": len(set(syl9_map.values())),
        "syl9_num_pua_variants": len(syl9_map),
        "embedded_sound_hints": hints,
        "inscriptions": [asdict(ins) for ins in inscriptions],
    }
    (out_dir / "ocbi_full_corpus.json").write_text(
        json.dumps(corpus_json, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Also write flat TSV for easy inspection and pandas analysis
    tsv_lines = ["record_id\tcorpus_tag\ttier\tdirection\tis_variant_dup\tline\tpos\tcodepoint\tsyl9_group\tinit_syl_group\tis_uncertain\tis_damaged\tis_lacuna"]
    for ins in inscriptions:
        for li, ln in enumerate(ins.lines, 1):
            for pi, tok in enumerate(ln, 1):
                tsv_lines.append(
                    f"{ins.record_id}\t{ins.corpus_tag}\t{ins.tier}\t{ins.direction}\t{int(ins.is_variant_duplicate)}\t"
                    f"{li}\t{pi}\t{tok.codepoint}\t{tok.syl9_group or ''}\t{tok.init_syl_group or ''}\t"
                    f"{int(tok.is_uncertain)}\t{int(tok.is_damaged)}\t{int(tok.is_lacuna)}"
                )
    (out_dir / "ocbi_tokens.tsv").write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")

    return {
        "sha256": sha,
        "num_records": len(inscriptions),
        "dunand_total_tokens": sum(sign_counts_dunand.values()),
        "dunand_unique_syl9": len(sign_counts_dunand),
        "bybl_total_tokens": sum(sign_counts_bybl.values()),
        "bybl_unique_syl9": len(sign_counts_bybl),
        "syl9_groups_defined": len(set(syl9_map.values())),
        "syl9_pua_defined": len(syl9_map),
        "embedded_hints": hints,
    }


if __name__ == "__main__":
    txt = ELAMICON_PATH.read_text(encoding="utf-8")
    print("mt marker:", inspect_mt_marker(txt))
    summary = export_clean_corpus(ROOT / "data" / "processed")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
