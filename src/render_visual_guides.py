"""
Render publication-grade, layperson-accessible visual plates for the Byblos
Pseudo-Hieroglyphic Script using authentic Dunand (1945) glyph forms from
ClueSurf MarkByblosScript-Regular.otf (SIL OFL 1.1).

Outputs:
  1. assets/byblos_script_primer_plates.png
     - Plain-English guide to how the Byblos script looks (~1800-1500 BCE),
       real carved divider-bounded words on Bronze Spatulas i/k/b,
       the verbatim 6-sign formula shared by Bronze Tablets c & d,
       the Tablet d liturgical refrain & Stela a bridge, and why
       the surviving 1,108-token corpus hits an information-theoretic limit.
  2. assets/byblos_glyph_atlas_discoveries.png
     - Visual Glyph Atlas of the Top-8 Core Kernel Syllabograms,
       Directional Prefix vs. Suffix candidates, Artifact-Bursty Logograms,
       and PPMI-SVD Contextual Twins (B11 <-> G1, A3 <-> A6, F5 <-> F3).
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
FONT_BYBLOS = ASSETS / "fonts" / "MarkByblosScript-Regular.otf"
MAPPING_JSON = ASSETS / "fonts" / "mapping.json"

FONT_SANS = Path(r"C:\Windows\Fonts\segoeui.ttf")
FONT_SANS_B = Path(r"C:\Windows\Fonts\segoeuib.ttf")

_RAW_MAP = json.loads(MAPPING_JSON.read_text(encoding="utf-8"))
SIGN: dict[str, str] = {
    entry["key"].replace(".", ""): chr(int(entry["codepoint"][2:], 16))
    for entry in _RAW_MAP
}


def f_byblos(size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_BYBLOS), size)


def f_sans(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_SANS_B if bold else FONT_SANS), size)


def rounded_box(draw: ImageDraw.ImageDraw, xy, fill, outline=None, radius=14, width=2):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def center_text(draw: ImageDraw.ImageDraw, cx: float, y: float, text: str, font, fill="#111827"):
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    draw.text((cx - tw / 2, y), text, font=font, fill=fill)


def draw_byblos_glyph(draw: ImageDraw.ImageDraw, cx: float, cy: float, code: str, size: int, fill="#0F172A"):
    ch = SIGN[code]
    font = f_byblos(size)
    bbox = draw.textbbox((0, 0), ch, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    draw.text((cx - tw / 2 - bbox[0], cy - th / 2 - bbox[1]), ch, font=font, fill=fill)


def draw_sign_tile(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, h: int, code: str, bg="#FFFFFF", border="#0284C7", glyph_col="#0F172A", sublabel: str | None = None):
    rounded_box(draw, (x, y, x + w, y + h), fill=bg, outline=border, radius=10, width=2)
    if code == "|":
        # Carved epigraphic vertical word divider (syl9_001)
        mx = x + w // 2
        draw.rectangle((mx - 4, y + 18, mx + 4, y + h - 38), fill="#B45309")
        center_text(draw, x + w / 2, y + h - 26, "DIV", f_sans(12, True), fill="#92400E")
    else:
        gsize = int(min(w * 0.62, (h - 26) * 0.72))
        draw_byblos_glyph(draw, x + w / 2, y + (h - 24) / 2 + 2, code, gsize, fill=glyph_col)
        center_text(draw, x + w / 2, y + h - 24, sublabel or code, f_sans(13, True), fill="#334155")


# ===========================================================================
# PLATE 1: Layperson Visual Primer — How Byblos Pseudo-Hieroglyphic Works
# ===========================================================================
def build_primer_plate() -> None:
    W, H = 1900, 1480
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    # Top banner
    draw.rectangle((0, 0, W, 118), fill="#0F172A")
    center_text(draw, W / 2, 18, "HOW THE BYBLOS PSEUDO-HIEROGLYPHIC SCRIPT LOOKS & WORKS", f_sans(33, True), fill="#FFFFFF")
    center_text(
        draw, W / 2, 68,
        "Byblos, Lebanon (~1800–1500 BCE)  •  ~93–110-Sign CV Syllabary + Logographic Tail  •  Authentic Dunand (1945) Glyphs (MarkByblosScript OFL)",
        f_sans(18), fill="#CBD5E1",
    )

    # ---------------- SECTION 1: Carved Word Dividers & Real Morphological Families ----------------
    s1_y = 140
    rounded_box(draw, (36, s1_y, W - 36, s1_y + 312), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s1_y, 50, s1_y + 312), fill="#0284C7")
    draw.text((70, s1_y + 16), "1. REAL CARVED WORDS ON BRONZE SPATULAS — Separated by Vertical Word Dividers ( | = syl9_001 )", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s1_y + 46), "Though signs resemble simplified Egyptian hieroglyphs, exp01 proves Byblos is a CV syllabary (~3.26 signs/word), NOT a 22-letter alphabet:", font=f_sans(15), fill="#475569")

    p_y = s1_y + 80
    # Panel 1A: Stem + Suffix pair on Spatula i (E15-H1 vs E15-H1-A18-E20)
    rounded_box(draw, (70, p_y, 955, p_y + 206), fill="#F0F9FF", outline="#7DD3FC", radius=14, width=2)
    center_text(draw, 512, p_y + 10, "A. Stem + 2-Sign Suffix Pair Carved on Bronze Spatula 'i' (exp07)", f_sans(16, True), fill="#0369A1")

    # Word W15: E15-H1
    tw, th = 86, 102
    wx = 96
    for i, c in enumerate(["E15", "H1"]):
        draw_sign_tile(draw, wx + i * 96, p_y + 44, tw, th, c, bg="#DBEAFE", border="#0284C7")
    center_text(draw, wx + 91, p_y + 154, "W15 (i:5): 2-sign stem", f_sans(13, True), fill="#0369A1")
    center_text(draw, wx + 91, p_y + 174, "(E15-H1)", f_sans(12), fill="#475569")

    center_text(draw, 336, p_y + 82, "vs.", f_sans(22, True), fill="#0284C7")

    # Word W18: E15-H1-A18-E20
    wx2 = 382
    for i, c in enumerate(["E15", "H1", "A18", "E20"]):
        bg = "#DBEAFE" if i < 2 else "#FEF3C7"
        bdr = "#0284C7" if i < 2 else "#D97706"
        draw_sign_tile(draw, wx2 + i * 96, p_y + 44, tw, th, c, bg=bg, border=bdr)
    center_text(draw, wx2 + 187, p_y + 154, "W18 (i:6): Same stem + 2-sign ending", f_sans(13, True), fill="#0369A1")
    center_text(draw, wx2 + 187, p_y + 174, "(E15-H1) + (A18-E20)", f_sans(12), fill="#92400E")

    # Plus divider legend on right of panel 1A
    draw_sign_tile(draw, 810, p_y + 44, 114, th, "|", bg="#FEFCE8", border="#D97706")
    center_text(draw, 867, p_y + 154, "Word divider", f_sans(13, True), fill="#92400E")
    center_text(draw, 867, p_y + 174, "(22× in corpus)", f_sans(12), fill="#78350F")

    # Panel 1B: Epigraphic Morpheme G17-E22 (k:4)
    rounded_box(draw, (982, p_y, 1492, p_y + 206), fill="#F0FDF4", outline="#86EFAC", radius=14, width=2)
    center_text(draw, 1237, p_y + 10, "B. Isolated Morpheme (Spatula k:4 ↔ Tablet c)", f_sans(16, True), fill="#15803D")
    kx = 1020
    for i, c in enumerate(["|", "G17", "E22", "|"]):
        w_i = 68 if c == "|" else 112
        draw_sign_tile(draw, kx, p_y + 44, w_i, th, c, bg="#FEFCE8" if c == "|" else "#DCFCE7", border="#D97706" if c == "|" else "#16A34A")
        kx += w_i + 14
    center_text(draw, 1237, p_y + 154, "Carved between dividers on k:4;", f_sans(13, True), fill="#15803D")
    center_text(draw, 1237, p_y + 174, "also ends lines c1, c2, c6, c10, c13!", f_sans(12), fill="#334155")

    # Panel 1C: Standalone Numeral Sign E19 (b:1 & c15/e3)
    rounded_box(draw, (1518, p_y, W - 64, p_y + 206), fill="#FFF7ED", outline="#FDBA74", radius=14, width=2)
    center_text(draw, 1677, p_y + 10, "C. Tally / Numeral Sign", f_sans(16, True), fill="#C2410C")
    draw_sign_tile(draw, 1548, p_y + 44, 62, th, "|", bg="#FEFCE8", border="#D97706")
    draw_sign_tile(draw, 1624, p_y + 44, 106, th, "E19", bg="#FFEDD5", border="#EA580C")
    draw_sign_tile(draw, 1744, p_y + 44, 62, th, "|", bg="#FEFCE8", border="#D97706")
    center_text(draw, 1677, p_y + 154, "Standalone word (b:1)", f_sans(13, True), fill="#C2410C")
    center_text(draw, 1677, p_y + 174, "& tally runs on c15, e3", f_sans(12), fill="#7C2D12")

    # ---------------- SECTION 2: Verbatim 6-Sign Formula Shared Between Tablet c & Tablet d ----------------
    s2_y = 474
    rounded_box(draw, (36, s2_y, W - 36, s2_y + 270), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s2_y, 50, s2_y + 270), fill="#0D9488")
    draw.text((70, s2_y + 16), "2. VERBATIM 6-SIGN CROSS-ARTIFACT FORMULA — Shared Identically by Bronze Tablet 'c' (Line c08) & Tablet 'd' (Line d16)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s2_y + 46), "Proves Tablets 'c' and 'd' share an identical multi-word institutional or dedicatory formula (transcription order; original engraved Right→Left):", font=f_sans(15), fill="#475569")

    formula6 = [
        ("A14", "Sign 1", "A14 (syl9_047)"),
        ("A18", "Sign 2", "A18 (syl9_047)"),
        ("B8", "Sign 3", "B8 (syl9_005)"),
        ("D3", "Sign 4", "D3 (syl9_040)"),
        ("D4", "Sign 5", "D4 (syl9_019)"),
        ("G6", "Sign 6", "G6 (syl9_033)"),
    ]
    fx = 104
    for i, (code, step, note) in enumerate(formula6):
        draw_sign_tile(draw, fx, s2_y + 84, 152, 130, code, bg="#F0FDFA", border="#0D9488")
        center_text(draw, fx + 76, s2_y + 224, f"{step}  •  {note}", f_sans(13, True), fill="#0F766E")
        if i < len(formula6) - 1:
            center_text(draw, fx + 186, s2_y + 132, "→", f_sans(30, True), fill="#64748B")
        fx += 224

    # Right-side callout badge in Section 2
    rounded_box(draw, (1470, s2_y + 88, W - 68, s2_y + 236), fill="#ECFDF5", outline="#10B981", radius=12, width=2)
    center_text(draw, 1651, s2_y + 104, "EXACT 6-SIGN MATCH", f_sans(17, True), fill="#065F46")
    center_text(draw, 1651, s2_y + 134, "Bronze Tablet c (Line 08)", f_sans(15, True), fill="#0F172A")
    center_text(draw, 1651, s2_y + 158, "Bronze Tablet d (Line 16)", f_sans(15, True), fill="#0F172A")
    center_text(draw, 1651, s2_y + 190, "Random chance < 1 in 10^9", f_sans(14, True), fill="#047857")

    # ---------------- SECTION 3: Bronze Tablet 'd' Reverse Climax & Contextual Twin Proof ----------------
    s3_y = 766
    rounded_box(draw, (36, s3_y, W - 36, s3_y + 332), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s3_y, 50, s3_y + 332), fill="#7C3AED")
    draw.text((70, s3_y + 16), "3. BRONZE TABLET 'd' ARCHITECTURAL CLIMAX (Lines d24–d29) & CONTEXTUAL TWIN PROOF (exp02, exp06, exp07)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s3_y + 46), "Immediately before the sharp changepoint at Line 30 | 31 (p_max = 0.0006), Tablet 'd' repeats a 4-sign refrain 4 times and bridges directly to Stone Stela 'a':", font=f_sans(15), fill="#475569")

    # Left half: Refrain E6-B5-E8-E7 (4x on d24, d25, d28, d29)
    rounded_box(draw, (70, s3_y + 82, 916, s3_y + 306), fill="#FAF5FF", outline="#C4B5FD", radius=14, width=2)
    center_text(draw, 493, s3_y + 94, "A. Liturgical / Formulaic Refrain — Repeated 4× on d24, d25, d28, d29", f_sans(16, True), fill="#6D28D9")
    rx = 114
    for i, c in enumerate(["E6", "B5", "E8", "E7"]):
        draw_sign_tile(draw, rx + i * 168, s3_y + 130, 128, 120, c, bg="#FFFFFF", border="#7C3AED")
        if i < 3:
            center_text(draw, rx + i * 168 + 148, s3_y + 172, "→", f_sans(26, True), fill="#8B5CF6")
    center_text(draw, 493, s3_y + 266, "Immediately after Line d30, repeat density plunges 40.2% → 7.6% and Tablet 'd' shifts toward Tablet 'c' (p = 0.0422).", f_sans(13, True), fill="#5B21B6")

    # Right half: Bridge d<->a vs c proving B11 <-> G1
    rounded_box(draw, (944, s3_y + 82, W - 64, s3_y + 306), fill="#EEF2FF", outline="#A5B4FC", radius=14, width=2)
    center_text(draw, 1390, s3_y + 94, "B. Cross-Artifact 4-Sign Bridge Proving Contextual Twins B11 ↔ G1 (cos = 0.896)", f_sans(16, True), fill="#3730A3")

    # Top mini-row: Tablet d (d09, d27) & Stela a: G13 - G1 - A10 - E7
    draw.text((972, s3_y + 146), "Tablet d & Stela a:", font=f_sans(14, True), fill="#1E1B4B")
    for i, c in enumerate(["G13", "G1", "A10", "E7"]):
        is_swap = (i == 1)
        draw_sign_tile(draw, 1144 + i * 118, s3_y + 124, 96, 76, c, bg="#FEF08A" if is_swap else "#FFFFFF", border="#CA8A04" if is_swap else "#6366F1")
    draw.text((1628, s3_y + 146), "(uses G1)", font=f_sans(14, True), fill="#A16207")

    # Bottom mini-row: Tablet c (c02, c03, c04, c06): G13 - B11 - A10 - E7
    draw.text((972, s3_y + 232), "Tablet c (4 lines):", font=f_sans(14, True), fill="#1E1B4B")
    for i, c in enumerate(["G13", "B11", "A10", "E7"]):
        is_swap = (i == 1)
        draw_sign_tile(draw, 1144 + i * 118, s3_y + 210, 96, 76, c, bg="#FEF08A" if is_swap else "#FFFFFF", border="#CA8A04" if is_swap else "#6366F1")
    draw.text((1628, s3_y + 232), "(swaps B11!)", font=f_sans(14, True), fill="#A16207")

    # ---------------- SECTION 4: Why Byblos Cannot Yet Be Translated (Visual Scientific Verdict) ----------------
    s4_y = 1120
    rounded_box(draw, (36, s4_y, W - 36, s4_y + 324), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, s4_y, 50, s4_y + 324), fill="#DC2626")
    draw.text((70, s4_y + 16), "4. WHY NO FULL TRANSLATION IS POSSIBLE YET — Visual Proof of the Information-Theoretic Limit (exp03–exp05)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, s4_y + 46), "Instead of guessing speculative readings, our calibrated experiments prove exactly why existing decipherments fail and what is needed next:", font=f_sans(15), fill="#475569")

    cards4 = [
        ("#FEF2F2", "#DC2626", "#991B1B",
         "1. Existing Keys Fail Blind Tests (exp03)",
         "On 12 unseen inscriptions, Brian Colless's\nproposed key scores HIGHER BACKWARDS\nthan forwards in all 4 ancient languages,\nand his CV values fall in the bottom 2%\nof random permutations (p = 0.981)."),
        ("#FFFBEB", "#D97706", "#92400E",
         "2. Too Few Signs for a 93-Sign Syllabary (exp05)",
         "Our solver cracks a 22-letter Phoenician\nalphabet at 80.2% accuracy with only 648\nsigns — yet on real Linear B CV syllabary,\neven 4,800 signs (>4× ALL Byblos text)\nrecovers <16% exact syllables blind."),
        ("#ECFDF5", "#059669", "#065F46",
         "3. What Will Actually Crack Byblos Next?",
         "Because 1,108 surviving tokens are provably\nunderdetermined for ~93 syllabograms,\nfull phonetic decipherment requires either\na short bilingual inscription (e.g. Egyptian/\nPhoenician) or 4–5× more excavated text."),
    ]
    cw4 = 562
    for i, (bg, bdr, hcol, title, body) in enumerate(cards4):
        cx = 70 + i * (cw4 + 34)
        rounded_box(draw, (cx, s4_y + 84, cx + cw4, s4_y + 294), fill=bg, outline=bdr, radius=14, width=2)
        center_text(draw, cx + cw4 / 2, s4_y + 98, title, f_sans(17, True), fill=hcol)
        for li, line in enumerate(body.splitlines()):
            center_text(draw, cx + cw4 / 2, s4_y + 136 + li * 28, line, f_sans(15), fill="#1E293B")

    out = ASSETS / "byblos_script_primer_plates.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


# ===========================================================================
# PLATE 2: Visual Glyph Atlas of Key Byblos Structural Discoveries (exp01-07)
# ===========================================================================
def build_atlas_plate() -> None:
    W, H = 1900, 1520
    img = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(img)

    draw.rectangle((0, 0, W, 114), fill="#0F172A")
    center_text(draw, W / 2, 18, "VISUAL GLYPH ATLAS OF BYBLOS CORE SYLLABOGRAMS, AFFIXES & TWINS", f_sans(32, True), fill="#FFFFFF")
    center_text(
        draw, W / 2, 68,
        "Every Key Structural Sign Discovered in exp01–exp07 Rendered in Authentic Dunand (1945) Typography (No Abstract Codes Alone)",
        f_sans(18), fill="#CBD5E1",
    )

    def draw_glyph_card(x: int, y: int, w: int, h: int, code: str, title: str, sub1: str, sub2: str, bg="#FFFFFF", border="#CBD5E1", title_col="#0F172A", badge=None, badge_col="#0284C7"):
        rounded_box(draw, (x, y, x + w, y + h), fill=bg, outline=border, radius=12, width=2)
        if badge:
            rounded_box(draw, (x + 8, y + 8, x + w - 8, y + 30), fill=badge_col, outline=None, radius=6, width=0)
            center_text(draw, x + w / 2, y + 11, badge, f_sans(12, True), fill="#FFFFFF")
            draw_byblos_glyph(draw, x + w / 2, y + 73, code, 60, fill="#0F172A")
            ty = y + 114
        else:
            draw_byblos_glyph(draw, x + w / 2, y + 58, code, 68, fill="#0F172A")
            ty = y + 106
        center_text(draw, x + w / 2, ty, title, f_sans(16, True), fill=title_col)
        center_text(draw, x + w / 2, ty + 23, sub1, f_sans(13), fill="#334155")
        center_text(draw, x + w / 2, ty + 43, sub2, f_sans(12), fill="#475569")

    # ---------------- BAND 1: Top-8 Core Phonetic Kernel Syllabograms (exp07) ----------------
    b1_y = 136
    rounded_box(draw, (36, b1_y, W - 36, b1_y + 294), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b1_y, 50, b1_y + 294), fill="#0284C7")
    draw.text((70, b1_y + 14), "BAND 1 (EXP07): Top-8 Core Phonetic Kernel Signs (35 Core Syllabograms Account for 76.0% of All Byblos Text)", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b1_y + 44), "High-frequency, widely dispersed CV/C(V) syllabograms recurring across bronze tablets, stone stelae, and spatulas:", font=f_sans(15), fill="#475569")

    core8 = [
        ("E7", "E7  (#1 overall)", "n = 51 in c+d", "Refrain & bridge final"),
        ("E8", "E8  (#2 overall)", "n = 36 in c+d", "Core phonetic syllable"),
        ("G8", "G8  (#3 overall)", "n = 29 in c+d", "Doubles in c1, c7"),
        ("D3", "D3  (#4 overall)", "n = 29 in c+d", "In c↔d 6-sign formula"),
        ("G17", "G17 (#5 overall)", "n = 25 in c+d", "Morpheme G17-E22"),
        ("D2", "D2  (#6 overall)", "n = 21 in c+d", "Opens Tablet c (c01)"),
        ("E6", "E6  (#7 overall)", "n = 21 in c+d", "Opens d24-29 refrain"),
        ("G3", "G3  (#8 overall)", "n = 21 in c+d", "High-entropy core CV"),
    ]
    sw, sh, sgap, sx = 204, 186, 20, 70
    for i, (code, t, s1, s2) in enumerate(core8):
        draw_glyph_card(sx + i * (sw + sgap), b1_y + 82, sw, sh, code, t, s1, s2, bg="#F0F9FF", border="#38BDF8", title_col="#0369A1")

    # ---------------- BAND 2: Directional Prefix vs. Suffix / Determinative Candidates (exp07) ----------------
    b2_y = 452
    rounded_box(draw, (36, b2_y, W - 36, b2_y + 324), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b2_y, 50, b2_y + 324), fill="#0D9488")
    draw.text((70, b2_y + 14), "BAND 2 (EXP07): Directional Asymmetry (H_L - H_R) — Word-Initial / Prefix vs. Word-Final / Suffix Candidates", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b2_y + 44), "Measured purely without phonetic keys: Prefix-like signs open diverse stems (H_R >> H_L); Suffix-like signs close diverse stems (H_L >> H_R):", font=f_sans(15), fill="#475569")

    draw.text((70, b2_y + 78), "WORD-INITIAL / PREFIX CANDIDATES (H_L - H_R < -0.70):", font=f_sans(14, True), fill="#0F766E")
    prefixes = [
        ("B5", "B5  (syl9_059)", "H_L - H_R = -0.90", "Also 14/17 in Tablet d", "PREFIX / INITIAL", "#0F766E"),
        ("E11", "E11 (syl9_029)", "H_L - H_R = -0.89", "Vanishes in d31-41 coda", "PREFIX / INITIAL", "#0F766E"),
        ("G4", "G4  (syl9_080)", "H_L - H_R = -0.86", "Opens G4-E8-B3 formula", "PREFIX / INITIAL", "#0F766E"),
        ("E10", "E10 (syl9_026)", "H_L - H_R = -0.73", "In c↔d 4-gram bridge", "PREFIX / INITIAL", "#0F766E"),
    ]
    for i, (code, t, s1, s2, bdg, col) in enumerate(prefixes):
        draw_glyph_card(70 + i * 212, b2_y + 106, 198, 188, code, t, s1, s2, bg="#F0FDFA", border=col, title_col=col, badge=bdg, badge_col=col)

    draw.text((986, b2_y + 78), "WORD-FINAL / SUFFIX CANDIDATES (H_L - H_R > +0.63):", font=f_sans(14, True), fill="#B45309")
    suffixes = [
        ("A15", "A15 (syl9_038)", "H_L - H_R = +0.95", "Strongest final asymmetry", "SUFFIX / FINAL", "#D97706"),
        ("E23", "E23 (syl9_009)", "H_L - H_R = +0.76", "Precedes B8-E10-E7", "SUFFIX / FINAL", "#D97706"),
        ("A17", "A17 (syl9_054)", "H_L - H_R = +0.75", "Shared across c, d, f, k", "SUFFIX / FINAL", "#D97706"),
        ("E19", "E19 (syl9_049)", "H_L - H_R = +0.63", "Standalone & tally sign", "SUFFIX / NUMERAL", "#D97706"),
    ]
    for i, (code, t, s1, s2, bdg, col) in enumerate(suffixes):
        draw_glyph_card(986 + i * 212, b2_y + 106, 198, 188, code, t, s1, s2, bg="#FFFBEB", border=col, title_col="#92400E", badge=bdg, badge_col=col)

    # ---------------- BAND 3: Candidate Logograms/Toponyms & PPMI-SVD Contextual Twins (exp07) ----------------
    b3_y = 798
    rounded_box(draw, (36, b3_y, W - 36, b3_y + 336), fill="#FFFFFF", outline="#CBD5E1", radius=16, width=2)
    draw.rectangle((36, b3_y, 50, b3_y + 336), fill="#7C3AED")
    draw.text((70, b3_y + 14), "BAND 3 (EXP07): Artifact-Bursty Logogram Candidates (27.6% Single-Doc Rate) & PPMI-SVD Contextual Twins", font=f_sans(21, True), fill="#0F172A")
    draw.text((70, b3_y + 44), "Byblos shows 3.2× higher single-artifact sign concentration than pure Linear B CV (27.6% vs 8.5%), exposing topic-specific logograms & contextual allograph pairs:", font=f_sans(15), fill="#475569")

    # Left side: 4 Artifact-Bursty Logogram/Toponym Candidates
    draw.text((70, b3_y + 78), "ARTIFACT-BURSTY CANDIDATES (≥80% IN ONE TABLET):", font=f_sans(14, True), fill="#991B1B")
    bursty = [
        ("C2", "C2  (syl9_067)", "8 / 9 tokens in d", "Concentrated in d_body", "LOGOGRAM / NAME?", "#DC2626"),
        ("A12", "A12 (syl9_061)", "7 / 8 tokens in d", "Recurring in d26 zone", "LOGOGRAM / NAME?", "#DC2626"),
        ("A3", "A3  (syl9_002)", "11→0 at d30|31", "Vanishes in d_coda", "TOPIC SIGN (d)", "#DC2626"),
        ("D4", "D4  (syl9_019)", "10→0 at d30|31", "In c08 & d16 6-gram", "FORMULA SIGN", "#DC2626"),
    ]
    for i, (code, t, s1, s2, bdg, col) in enumerate(bursty):
        draw_glyph_card(70 + i * 212, b3_y + 106, 198, 196, code, t, s1, s2, bg="#FEF2F2", border=col, title_col="#991B1B", badge=bdg, badge_col=col)

    # Right side: 3 Side-by-Side PPMI-SVD Contextual Twin Pairs
    draw.text((954, b3_y + 78), "PPMI-SVD CONTEXTUAL & VISUAL TWIN PAIRS (POTENTIAL ALLOGRAPHS / SAME-VOWEL SIGNS):", font=f_sans(14, True), fill="#5B21B6")
    twins = [
        ("B11", "G1", "B11  ↔  G1", "c+d SVD #2 (cos = 0.896)", "Swaps in G13-[_]-A10-E7"),
        ("A3", "A6", "A3  ↔  A6", "Full SVD (cos = 0.854)", "Same Dunand visual class"),
        ("F5", "F3", "F5  ↔  F3", "Same Dunand visual class", "Paired in D3-E11-F3-F5"),
    ]
    for i, (c1, c2, title, s1, s2) in enumerate(twins):
        tx = 954 + i * 296
        ty = b3_y + 106
        tw_c, th_c = 278, 196
        rounded_box(draw, (tx, ty, tx + tw_c, ty + th_c), fill="#F5F3FF", outline="#7C3AED", radius=12, width=2)
        rounded_box(draw, (tx + 8, ty + 8, tx + tw_c - 8, ty + 30), fill="#7C3AED", outline=None, radius=6, width=0)
        center_text(draw, tx + tw_c / 2, ty + 11, "PPMI-SVD TWIN PAIR", f_sans(12, True), fill="#FFFFFF")
        draw_byblos_glyph(draw, tx + 76, ty + 78, c1, 58, fill="#0F172A")
        center_text(draw, tx + tw_c / 2, ty + 62, "↔", f_sans(28, True), fill="#7C3AED")
        draw_byblos_glyph(draw, tx + tw_c - 76, ty + 78, c2, 58, fill="#0F172A")
        center_text(draw, tx + tw_c / 2, ty + 122, title, f_sans(16, True), fill="#4C1D95")
        center_text(draw, tx + tw_c / 2, ty + 146, s1, f_sans(13, True), fill="#334155")
        center_text(draw, tx + tw_c / 2, ty + 168, s2, f_sans(12), fill="#475569")

    # ---------------- BAND 4: Plain-English Key Footer ----------------
    b4_y = 1158
    rounded_box(draw, (36, b4_y, W - 36, H - 36), fill="#0F172A", outline="#1E293B", radius=16, width=2)
    center_text(draw, W / 2, b4_y + 22, "HOW TO READ THIS ATLAS — QUICK GUIDE FOR GENERAL READERS", f_sans(19, True), fill="#38BDF8")
    cols = [
        ("What Are Dunand Codes (E7, G17...)?",
         "Maurice Dunand (1945) cataloged all 114 Byblos\nsigns by visual shape into classes A–I (e.g. A = birds/\nanimals, E = geometric, G = strokes/tools). Because\nno phonetic value is proven yet, we label signs by\nDunand code + OCBI syl9 ID rather than guessing."),
        ("Why CV Syllabary, Not Alphabet?",
         "With ~93–110 signs, 3.26 signs per carved word,\nand entropy H1 = 5.82 bits, each core Byblos sign\nrepresents a syllable (like 'ba, bi, bu') rather than\na single consonant — closely matching Bronze Age\nLinear B and Cypriot syllabaries."),
        ("Zero Hallucination & Blind Holdout",
         "Every discovery above was verified without any\nassumed language or sound key, and all phonetic\nproposals were tested blindly on 12 untouched\ninscriptions (a, b, e–n) locked away during\ntraining on Bronze Tablets c and d."),
    ]
    for i, (hdr, body) in enumerate(cols):
        lx = 76 + i * 596
        draw.text((lx, b4_y + 68), hdr, font=f_sans(17, True), fill="#F8FAFC")
        for li, ln in enumerate(body.splitlines()):
            draw.text((lx, b4_y + 102 + li * 26), ln, font=f_sans(14), fill="#CBD5E1")

    center_text(
        draw, W / 2, H - 64,
        "Byblos Computational Decipherment Lab  •  Typography: ClueSurf MarkByblosScript-Regular.otf (SIL OFL 1.1)  •  Reproducible via src/render_visual_guides.py",
        f_sans(14), fill="#94A3B8",
    )

    out = ASSETS / "byblos_glyph_atlas_discoveries.png"
    img.save(out, "PNG", optimize=True)
    print(f"Saved {out} ({out.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    ASSETS.mkdir(parents=True, exist_ok=True)
    build_primer_plate()
    build_atlas_plate()
