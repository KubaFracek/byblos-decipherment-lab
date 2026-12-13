"""
Academic monograph plates (black ink on pure white paper, Times New Roman serif
typography) for the Byblos Pseudo-Hieroglyphic Script using authentic Dunand
(1945) glyph forms from ClueSurf MarkByblosScript-Regular.otf (SIL OFL 1.1).

Outputs:
  1. assets/byblos_script_primer_plates.png
  2. assets/byblos_glyph_atlas_discoveries.png
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_BYBLOS = ASSETS / "fonts" / "MarkByblosScript-Regular.otf"
MAPPING_JSON = ASSETS / "fonts" / "mapping.json"

F_REG = Path(r"C:\Windows\Fonts\times.ttf")
F_BOLD = Path(r"C:\Windows\Fonts\timesbd.ttf")
F_ITAL = Path(r"C:\Windows\Fonts\timesi.ttf")

INK = "#000000"
MUTED = "#333333"
LIGHT = "#555555"
RULE = "#111111"
HAIR = "#B0B0B0"
TINT = "#F5F5F5"
RUBRIC = "#8B1E1E"

_RAW_MAP = json.loads(MAPPING_JSON.read_text(encoding="utf-8"))
SIGN: dict[str, str] = {
    entry["key"].replace(".", ""): chr(int(entry["codepoint"][2:], 16))
    for entry in _RAW_MAP
}


def f_byblos(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BYBLOS), size)


def f_ser(size: int, bold: bool = False, italic: bool = False) -> ImageFont.FreeTypeFont:
    if bold:
        return ImageFont.truetype(str(F_BOLD), size)
    if italic:
        return ImageFont.truetype(str(F_ITAL), size)
    return ImageFont.truetype(str(F_REG), size)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill=INK):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


def draw_byblos_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, code: str, size: int, fill=INK):
    ch = SIGN[code]
    font = f_byblos(size)
    bbox = draw.textbbox((0, 0), ch, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), ch, font=font, fill=fill)


def draw_sign_tile(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, code: str, fill="#FFFFFF", outline=RULE, glyph_col=INK, sublabel: str | None = None):
    draw.rectangle((x, y, x + w, y + h), fill=fill, outline=outline, width=1)
    if code == "|":
        mx = x + w // 2
        draw.rectangle((mx - 3, y + 18, mx + 3, y + h - 36), fill=RUBRIC)
        center_text(draw, x + w / 2, y + h - 24, "DIV", f_ser(12, bold=True), RUBRIC)
    else:
        gsize = int(min(w * 0.62, (h - 26) * 0.72))
        draw_byblos_glyph(draw, x + w / 2, y + (h - 24) / 2 + 2, code, gsize, fill=glyph_col)
        center_text(draw, x + w / 2, y + h - 23, sublabel or code, f_ser(14, bold=True), INK)


def draw_section_rule(draw: ImageDraw.ImageDraw, W: int, y: int, title: str, subtitle: str):
    draw.line((64, y, W - 64, y), fill=RULE, width=2)
    draw.text((64, y + 12), title, font=f_ser(22, bold=True), fill=INK)
    draw.text((64, y + 42), subtitle, font=f_ser(16, italic=True), fill=MUTED)


# ===========================================================================
# PLATE I: Byblos Script Primer & Real Epigraphic Specimens
# ===========================================================================
def build_primer_plate() -> None:
    W, H = 1900, 1480
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(draw, W / 2, 54, "PLATE I.  THE BYBLOS PSEUDO-HIEROGLYPHIC SCRIPT: EPIGRAPHIC SPECIMENS & FORMULAS", f_ser(27, bold=True), INK)
    center_text(draw, W / 2, 92, "Byblos, Lebanon (~1800–1500 BCE)  ·  ~93–110-Sign CV Syllabary + Logographic Tail  ·  Dunand (1945) Forms (MarkByblosScript OFL)", f_ser(17, italic=True), MUTED)
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    # ---------------- SECTION 1 ----------------
    s1_y = 148
    draw_section_rule(
        draw, W, s1_y,
        "1.  Carved Word Dividers ( | = syl9_001 ) and Isolated Morphological Units on Bronze Spatulas",
        "Although visually resembling simplified Egyptian hieroglyphs, exp01 establishes a CV syllabary (mean 3.26 signs per carved word), not a 22-letter abjad.",
    )
    p_y = s1_y + 78
    th = 104

    # 1A: Spatula i stem+suffix
    draw.rectangle((64, p_y, 960, p_y + 210), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 512, p_y + 10, "(a) Stem + 2-Sign Ending Pair Carved on Bronze Spatula i  [exp07]", f_ser(16, bold=True), INK)
    wx = 90
    for i, c in enumerate(["E15", "H1"]):
        draw_sign_tile(draw, wx + i * 96, p_y + 44, 86, th, c, fill=TINT, outline=RULE)
    center_text(draw, wx + 91, p_y + 158, "W15 (i:5): 2-sign stem", f_ser(14, bold=True), INK)
    center_text(draw, wx + 91, p_y + 178, "(E15–H1)", f_ser(13, italic=True), MUTED)

    center_text(draw, 330, p_y + 84, "vs.", f_ser(18, italic=True), MUTED)

    wx2 = 376
    for i, c in enumerate(["E15", "H1", "A18", "E20"]):
        draw_sign_tile(draw, wx2 + i * 96, p_y + 44, 86, th, c, fill=TINT if i < 2 else "#FFFFFF", outline=RUBRIC if i >= 2 else RULE, glyph_col=RUBRIC if i >= 2 else INK)
    center_text(draw, wx2 + 187, p_y + 158, "W18 (i:6): Same stem + 2-sign ending", f_ser(14, bold=True), INK)
    center_text(draw, wx2 + 187, p_y + 178, "(E15–H1) + (A18–E20)", f_ser(13, italic=True), RUBRIC)

    draw_sign_tile(draw, 808, p_y + 44, 118, th, "|", fill="#FFFFFF", outline=RULE)
    center_text(draw, 867, p_y + 158, "Word divider", f_ser(14, bold=True), INK)
    center_text(draw, 867, p_y + 178, "(22× in OCBI)", f_ser(13, italic=True), MUTED)

    # 1B: Morpheme G17-E22
    draw.rectangle((984, p_y, 1492, p_y + 210), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1238, p_y + 10, "(b) Isolated Morpheme (Spatula k:4 ↔ Tablet c)", f_ser(16, bold=True), INK)
    kx = 1020
    for c in ["|", "G17", "E22", "|"]:
        w_i = 68 if c == "|" else 112
        draw_sign_tile(draw, kx, p_y + 44, w_i, th, c, fill="#FFFFFF" if c == "|" else TINT, outline=RULE)
        kx += w_i + 14
    center_text(draw, 1238, p_y + 158, "Isolated between dividers on k:4;", f_ser(14, bold=True), INK)
    center_text(draw, 1238, p_y + 178, "also closes lines c1, c2, c6, c10, c13.", f_ser(13, italic=True), MUTED)

    # 1C: Numeral E19
    draw.rectangle((1516, p_y, W - 64, p_y + 210), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1676, p_y + 10, "(c) Tally / Numeral Sign", f_ser(16, bold=True), INK)
    draw_sign_tile(draw, 1546, p_y + 44, 62, th, "|", fill="#FFFFFF", outline=RULE)
    draw_sign_tile(draw, 1622, p_y + 44, 108, th, "E19", fill=TINT, outline=RULE)
    draw_sign_tile(draw, 1744, p_y + 44, 62, th, "|", fill="#FFFFFF", outline=RULE)
    center_text(draw, 1676, p_y + 158, "Standalone word (b:1)", f_ser(14, bold=True), INK)
    center_text(draw, 1676, p_y + 178, "& tally runs on c15, e3.", f_ser(13, italic=True), MUTED)

    # ---------------- SECTION 2: Verbatim 6-Sign Formula ----------------
    s2_y = 468
    draw_section_rule(
        draw, W, s2_y,
        "2.  Verbatim 6-Sign Formula Shared Between Bronze Tablet c (Line c08) and Tablet d (Line d16)",
        "Shown in left-to-right transcription order (originally engraved right-to-left); probability of random 6-sign match < 10⁻⁹.",
    )
    formula6 = [
        ("A14", "1. A14 (syl9_047)"),
        ("A18", "2. A18 (syl9_047)"),
        ("B8", "3. B8 (syl9_005)"),
        ("D3", "4. D3 (syl9_040)"),
        ("D4", "5. D4 (syl9_019)"),
        ("G6", "6. G6 (syl9_033)"),
    ]
    fx = 92
    for i, (code, note) in enumerate(formula6):
        draw_sign_tile(draw, fx, s2_y + 82, 152, 126, code, fill="#FFFFFF", outline=RULE)
        center_text(draw, fx + 76, s2_y + 216, note, f_ser(14, italic=True), MUTED)
        if i < len(formula6) - 1:
            center_text(draw, fx + 188, s2_y + 132, "→", f_ser(24), LIGHT)
        fx += 226

    draw.rectangle((1462, s2_y + 82, W - 64, s2_y + 226), fill=TINT, outline=RULE, width=1)
    center_text(draw, 1649, s2_y + 98, "EXACT 6-SIGN MATCH", f_ser(16, bold=True), INK)
    center_text(draw, 1649, s2_y + 128, "Bronze Tablet c, line 08", f_ser(15), MUTED)
    center_text(draw, 1649, s2_y + 152, "Bronze Tablet d, line 16", f_ser(15), MUTED)
    center_text(draw, 1649, s2_y + 186, "Identical institutional formula", f_ser(14, italic=True), LIGHT)

    # ---------------- SECTION 3: Tablet d Climax & Twin Bridge ----------------
    s3_y = 750
    draw_section_rule(
        draw, W, s3_y,
        "3.  Bronze Tablet d Reverse Climax (Lines d24–d29) and Cross-Artifact Contextual Twin Proof  [exp02, exp06–07]",
        "Immediately preceding the changepoint at d30 | d31 (p_max = 0.0006), Tablet d repeats a 4-sign refrain four times and shares a 4-sign bridge with Stela a.",
    )
    # Left panel: Refrain
    draw.rectangle((64, s3_y + 80, 916, s3_y + 306), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 490, s3_y + 92, "(a) Formulaic Refrain — Repeated 4× on Lines d24, d25, d28, d29", f_ser(16, bold=True), INK)
    rx = 112
    for i, c in enumerate(["E6", "B5", "E8", "E7"]):
        draw_sign_tile(draw, rx + i * 168, s3_y + 128, 128, 118, c, fill="#FFFFFF", outline=RULE)
        if i < 3:
            center_text(draw, rx + i * 168 + 148, s3_y + 172, "→", f_ser(24), LIGHT)
    center_text(draw, 490, s3_y + 266, "After d30, repeat coverage drops 40.2% → 7.6% and d_coda shifts toward Tablet c (p = 0.0422).", f_ser(14, italic=True), MUTED)

    # Right panel: Bridge B11 <-> G1
    draw.rectangle((942, s3_y + 80, W - 64, s3_y + 306), fill="#FFFFFF", outline=HAIR, width=1)
    center_text(draw, 1389, s3_y + 92, "(b) 4-Sign Bridge Proving Contextual Twins B11 ↔ G1 (PPMI-SVD cos = 0.896)", f_ser(16, bold=True), INK)
    draw.text((968, s3_y + 146), "Tablet d & Stela a:", font=f_ser(15, bold=True), fill=INK)
    for i, c in enumerate(["G13", "G1", "A10", "E7"]):
        is_swap = (i == 1)
        draw_sign_tile(draw, 1140 + i * 120, s3_y + 122, 98, 76, c, fill=TINT if is_swap else "#FFFFFF", outline=RUBRIC if is_swap else RULE, glyph_col=RUBRIC if is_swap else INK)
    draw.text((1630, s3_y + 146), "(uses G1)", font=f_ser(15, italic=True), fill=RUBRIC)

    draw.text((968, s3_y + 234), "Tablet c (4 lines):", font=f_ser(15, bold=True), fill=INK)
    for i, c in enumerate(["G13", "B11", "A10", "E7"]):
        is_swap = (i == 1)
        draw_sign_tile(draw, 1140 + i * 120, s3_y + 210, 98, 76, c, fill=TINT if is_swap else "#FFFFFF", outline=RUBRIC if is_swap else RULE, glyph_col=RUBRIC if is_swap else INK)
    draw.text((1630, s3_y + 234), "(swaps B11)", font=f_ser(15, italic=True), fill=RUBRIC)

    # ---------------- SECTION 4: Scientific Verdict ----------------
    s4_y = 1094
    draw_section_rule(
        draw, W, s4_y,
        "4.  Information-Theoretic Decipherability Limit — Why Full Phonetic Translation Remains Underdetermined  [exp03–exp05]",
        "Calibrated against ground-truth Phoenician Abjad, Phoenician CV, and Linear B CV on identical corpus lengths.",
    )
    cards = [
        ("(a) Proposed Keys Fail Blind Validation (exp03)",
         "On 12 untouched Dunand artifacts (a, b, e–n), Brian\nColless’s consonantal key scores higher BACKWARDS\nthan forwards in all 4 tested ancient languages, and\nhis full CV values rank in the bottom 2% of random\npermutations (p_seq = 0.981)."),
        ("(b) Empirical Phase-Transition Bound (exp04–05)",
         "Our calibrated solver cracks a 22-letter Phoenician\nabjad at 80.2% accuracy with N = 648 tokens (0 FP),\nyet on ground-truth Linear B CV even N = 4,800\ntokens (>4× the entire surviving Byblos corpus)\nrecovers only 6–16% exact syllables blind."),
        ("(c) Requirement for Phonetic Breakthrough",
         "Because 1,108 surviving tokens are mathematically\nunderdetermined for a ~93–110-sign CV syllabary,\nverifiable phonetic decipherment requires either a\nshort bilingual inscription (e.g. Egyptian–Byblian)\nor a 4–5× expansion of excavated text."),
    ]
    cw4 = 564
    for i, (hdr, body) in enumerate(cards):
        cx = 64 + i * (cw4 + 40)
        draw.rectangle((cx, s4_y + 82, cx + cw4, s4_y + 290), fill="#FFFFFF", outline=HAIR, width=1)
        draw.line((cx, s4_y + 118, cx + cw4, s4_y + 118), fill=HAIR, width=1)
        center_text(draw, cx + cw4 / 2, s4_y + 92, hdr, f_ser(16, bold=True), INK)
        for li, ln in enumerate(body.splitlines()):
            draw.text((cx + 22, s4_y + 132 + li * 28), ln, font=f_ser(15), fill=MUTED)

    draw.line((64, H - 52, W - 64, H - 52), fill=RULE, width=1)
    center_text(draw, W / 2, H - 38, "Byblos Computational Decipherment Lab  ·  Reproducible via src/render_visual_guides.py  ·  Typography: MarkByblosScript (SIL OFL 1.1) & Times New Roman", f_ser(14, italic=True), LIGHT)

    out = ASSETS / "byblos_script_primer_plates.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


# ===========================================================================
# PLATE II: Byblos Academic Glyph Atlas (Core Kernel, Affixes, Twins)
# ===========================================================================
def build_atlas_plate() -> None:
    W, H = 1900, 1520
    img = Image.new("RGB", (W, H), "#FFFFFF")
    draw = ImageDraw.Draw(img)

    draw.line((64, 34, W - 64, 34), fill=RULE, width=3)
    draw.line((64, 40, W - 64, 40), fill=RULE, width=1)
    center_text(draw, W / 2, 54, "PLATE II.  BYBLOS PSEUDO-HIEROGLYPHIC CATALOGUE: CORE SYLLABOGRAMS, AFFIXES & TWINS", f_ser(27, bold=True), INK)
    center_text(draw, W / 2, 92, "Structural Sign Classes Identified Without Phonetic Assumptions Across the Full GEAS/OCBI Corpus (exp01–exp07)", f_ser(17, italic=True), MUTED)
    draw.line((64, 124, W - 64, 124), fill=RULE, width=1)

    def draw_cell(x: int, y: int, w: int, h: int, code: str, title: str, s1: str, s2: str, tag: str | None = None, tint: bool = False, rubric: bool = False):
        draw.rectangle((x, y, x + w, y + h), fill=TINT if tint else "#FFFFFF", outline=RUBRIC if rubric else RULE, width=1)
        if tag:
            draw.line((x, y + 26, x + w, y + 26), fill=HAIR, width=1)
            center_text(draw, x + w / 2, y + 5, tag, f_ser(12, bold=True), RUBRIC if rubric else MUTED)
            draw_byblos_glyph(draw, x + w / 2, y + 73, code, 60, fill=RUBRIC if rubric else INK)
            ty = y + 114
        else:
            draw_byblos_glyph(draw, x + w / 2, y + 56, code, 66, fill=INK)
            ty = y + 106
        center_text(draw, x + w / 2, ty, title, f_ser(16, bold=True), INK)
        center_text(draw, x + w / 2, ty + 23, s1, f_ser(14), MUTED)
        center_text(draw, x + w / 2, ty + 43, s2, f_ser(13, italic=True), LIGHT)

    # ---------------- BAND 1 ----------------
    b1_y = 144
    draw_section_rule(
        draw, W, b1_y,
        "1.  Top-8 Core Phonetic Kernel Syllabograms  [exp07: 35 Core Signs = 76.0% of All Running Text]",
        "High-frequency, cross-artifact CV/C(V) syllabograms recurring across bronze tablets, stone stelae, and bronze spatulas.",
    )
    core8 = [
        ("E7", "E7  (#1 overall)", "n = 51 in c+d", "Refrain & bridge final"),
        ("E8", "E8  (#2 overall)", "n = 36 in c+d", "Core phonetic syllable"),
        ("G8", "G8  (#3 overall)", "n = 29 in c+d", "Doubles in c1, c7"),
        ("D3", "D3  (#4 overall)", "n = 29 in c+d", "In c↔d 6-sign formula"),
        ("G17", "G17 (#5 overall)", "n = 25 in c+d", "Morpheme G17–E22"),
        ("D2", "D2  (#6 overall)", "n = 21 in c+d", "Opens Tablet c (c01)"),
        ("E6", "E6  (#7 overall)", "n = 21 in c+d", "Opens d24–29 refrain"),
        ("G3", "G3  (#8 overall)", "n = 21 in c+d", "High-entropy core CV"),
    ]
    sw, sh, sgap, sx = 208, 184, 15, 64
    for i, (code, t, s1, s2) in enumerate(core8):
        draw_cell(sx + i * (sw + sgap), b1_y + 78, sw, sh, code, t, s1, s2)

    # ---------------- BAND 2 ----------------
    b2_y = 438
    draw_section_rule(
        draw, W, b2_y,
        "2.  Directional Entropy Asymmetry (H_L − H_R): Word-Initial / Prefix vs. Word-Final / Suffix Candidates  [exp07]",
        "Prefix-like signs open diverse stems (H_R >> H_L); suffix-like signs close diverse stems (H_L >> H_R).",
    )
    draw.text((64, b2_y + 74), "(a) Word-Initial / Prefix Candidates (H_L − H_R < −0.70):", font=f_ser(15, bold=True), fill=INK)
    prefixes = [
        ("B5", "B5  (syl9_059)", "H_L − H_R = −0.90", "14/17 tokens in d", "PREFIX / INITIAL"),
        ("E11", "E11 (syl9_029)", "H_L − H_R = −0.89", "Vanishes in d31–41", "PREFIX / INITIAL"),
        ("G4", "G4  (syl9_080)", "H_L − H_R = −0.86", "Opens G4–E8–B3", "PREFIX / INITIAL"),
        ("E10", "E10 (syl9_026)", "H_L − H_R = −0.73", "In c↔d 4-gram bridge", "PREFIX / INITIAL"),
    ]
    for i, (code, t, s1, s2, tag) in enumerate(prefixes):
        draw_cell(64 + i * 214, b2_y + 102, 200, 188, code, t, s1, s2, tag=tag)

    draw.text((974, b2_y + 74), "(b) Word-Final / Suffix Candidates (H_L − H_R > +0.63):", font=f_ser(15, bold=True), fill=INK)
    suffixes = [
        ("A15", "A15 (syl9_038)", "H_L − H_R = +0.95", "Strongest final skew", "SUFFIX / FINAL"),
        ("E23", "E23 (syl9_009)", "H_L − H_R = +0.76", "Precedes B8–E10–E7", "SUFFIX / FINAL"),
        ("A17", "A17 (syl9_054)", "H_L − H_R = +0.75", "Shared across c, d, f, k", "SUFFIX / FINAL"),
        ("E19", "E19 (syl9_049)", "H_L − H_R = +0.63", "Standalone & tally sign", "SUFFIX / NUMERAL"),
    ]
    for i, (code, t, s1, s2, tag) in enumerate(suffixes):
        draw_cell(974 + i * 214, b2_y + 102, 200, 188, code, t, s1, s2, tag=tag, tint=(i == 3))

    # ---------------- BAND 3 ----------------
    b3_y = 766
    draw_section_rule(
        draw, W, b3_y,
        "3.  Artifact-Bursty Logogram Candidates (27.6% Single-Doc Rate) & PPMI-SVD Contextual Twins  [exp07]",
        "Byblos exhibits 3.2× higher single-artifact sign concentration than pure Linear B CV (27.6% vs. 8.5%), exposing topic signs and contextual twins.",
    )
    draw.text((64, b3_y + 74), "(a) Artifact-Bursty Candidates (≥80% in One Tablet):", font=f_ser(15, bold=True), fill=INK)
    bursty = [
        ("C2", "C2  (syl9_067)", "8 / 9 tokens in d", "Concentrated in d_body", "LOGOGRAM / NAME?"),
        ("A12", "A12 (syl9_061)", "7 / 8 tokens in d", "Recurring in d26 zone", "LOGOGRAM / NAME?"),
        ("A3", "A3  (syl9_002)", "11 → 0 at d30|31", "Vanishes in d_coda", "TOPIC SIGN (d)"),
        ("D4", "D4  (syl9_019)", "10 → 0 at d30|31", "In c08 & d16 6-gram", "FORMULA SIGN"),
    ]
    for i, (code, t, s1, s2, tag) in enumerate(bursty):
        draw_cell(64 + i * 214, b3_y + 102, 200, 194, code, t, s1, s2, tag=tag)

    draw.text((954, b3_y + 74), "(b) PPMI-SVD Contextual & Visual Twin Pairs (Candidate Allographs / Homovocalic Pairs):", font=f_ser(15, bold=True), fill=INK)
    twins = [
        ("B11", "G1", "B11  ↔  G1", "c+d SVD #2 (cos = 0.896)", "Swaps in G13–[_]–A10–E7", True),
        ("A3", "A6", "A3  ↔  A6", "Full SVD (cos = 0.854)", "Same Dunand visual class", False),
        ("F5", "F3", "F5  ↔  F3", "Same Dunand visual class", "Paired in D3–E11–F3–F5", False),
    ]
    for i, (c1, c2, title, s1, s2, is_rub) in enumerate(twins):
        tx = 954 + i * 298
        ty = b3_y + 102
        tw_c, th_c = 282, 194
        draw.rectangle((tx, ty, tx + tw_c, ty + th_c), fill=TINT if is_rub else "#FFFFFF", outline=RUBRIC if is_rub else RULE, width=1)
        draw.line((tx, ty + 26, tx + tw_c, ty + 26), fill=HAIR, width=1)
        center_text(draw, tx + tw_c / 2, ty + 5, "PPMI-SVD TWIN PAIR", f_ser(12, bold=True), RUBRIC if is_rub else MUTED)
        draw_byblos_glyph(draw, tx + 76, ty + 78, c1, 58, fill=RUBRIC if is_rub else INK)
        center_text(draw, tx + tw_c / 2, ty + 62, "↔", f_ser(24), RUBRIC if is_rub else MUTED)
        draw_byblos_glyph(draw, tx + tw_c - 76, ty + 78, c2, 58, fill=RUBRIC if is_rub else INK)
        center_text(draw, tx + tw_c / 2, ty + 122, title, f_ser(16, bold=True), INK)
        center_text(draw, tx + tw_c / 2, ty + 146, s1, f_ser(14), MUTED)
        center_text(draw, tx + tw_c / 2, ty + 168, s2, f_ser(13, italic=True), LIGHT)

    # ---------------- Academic Methodological Notes Footer (Black on White) ----------------
    b4_y = 1106
    draw.line((64, b4_y, W - 64, b4_y), fill=RULE, width=2)
    draw.text((64, b4_y + 14), "Methodological Notes on Nomenclature & Classification", font=f_ser(19, bold=True), fill=INK)
    cols = [
        ("Dunand (1945) Sign Codes (A–I)",
         "Maurice Dunand catalogued 114 Byblos signs by visual shape into\nclasses A–I (e.g. A = birds/animals, E = geometric, G = strokes).\nBecause no phonetic reading is established, signs are referenced\nstrictly by Dunand code and OCBI syl9 ID rather than by speculation."),
        ("Syllabic vs. Alphabetic Diagnostics",
         "With V = 93 observed types, H1 = 5.82 bits, and 3.26 signs per\ndivider-bounded word, core signs encode CV/C(V) syllables rather\nthan single consonants — matching Bronze Age Linear B and Cypriot\nwhile retaining a logosyllabic/numeral tail (27.6% single-doc signs)."),
        ("Blind Holdout & Anti-Hallucination Controls",
         "All structural classes above were derived without any assumed\nlanguage. Proposed phonetic keys were evaluated blindly on 12\nuntouched Dunand artifacts (a, b, e–n) locked during training on\nTablets c and d, calibrated against 6 ancient-language corpora."),
    ]
    for i, (hdr, body) in enumerate(cols):
        lx = 64 + i * 600
        draw.text((lx, b4_y + 54), hdr, font=f_ser(16, bold=True), fill=INK)
        for li, ln in enumerate(body.splitlines()):
            draw.text((lx, b4_y + 84 + li * 26), ln, font=f_ser(15), fill=MUTED)

    draw.line((64, H - 56, W - 64, H - 56), fill=RULE, width=1)
    center_text(draw, W / 2, H - 40, "Byblos Computational Decipherment Lab  ·  Typography: ClueSurf MarkByblosScript (SIL OFL 1.1) & Times New Roman  ·  src/render_visual_guides.py", f_ser(14, italic=True), LIGHT)

    out = ASSETS / "byblos_glyph_atlas_discoveries.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_primer_plate()
    build_atlas_plate()
