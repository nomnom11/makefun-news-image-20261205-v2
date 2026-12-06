#!/usr/bin/env python3
"""Render the v2 news-image entry: Saturday 5 December 2026, 38 audited,
date-checked stories. Draws everything from scratch with Pillow primitives.

Layout (1024x1024): masthead -> Fort Hood lead strip -> Kaniv strip ->
audit bar -> 6x6 grid of 36 story panels (13 SAT / 15 FRI / 8 THU) -> footer.
Every panel carries a day label chip so the date audit is visible in-image.
Output: entry.png, PNG mode P, target < 50 KB.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF_B = os.path.join(FONT_DIR, "DejaVuSerif-Bold.ttf")
SANS_B = os.path.join(FONT_DIR, "DejaVuSans-Bold.ttf")
SANS = os.path.join(FONT_DIR, "DejaVuSans.ttf")


def font(path, size):
    return ImageFont.truetype(path, size)


# ---------------------------------------------------------------- palette
PAPER = (247, 243, 232)
INK = (20, 20, 20)
NAVY = (16, 24, 40)
GOLD = (201, 162, 39)
CREAM = (245, 240, 220)
LEAD_BG = (122, 31, 31)
KANIV_BG = (238, 228, 205)
PANEL_BG = (255, 255, 255)
PANEL_LINE = (205, 198, 178)
MUTED = (90, 86, 74)
DAY = {"SAT": (185, 28, 28), "FRI": (29, 78, 216), "THU": (15, 118, 110)}
ACCENT = (122, 31, 31)

# ---------------------------------------------------------------- stories
# (day, headline, subline, icon key) — 13 SAT + 15 FRI + 8 THU = 36 panels
PANELS = [
    # SAT — 5 December 2026
    ("SAT", "PAKISTAN MINE ATTACK", "30 hostages, 5 killed · 950+ rescued", "mine"),
    ("SAT", "PSOE RATIFIES CARETAKER TEAM", "Armengol to lead · Sánchez absent", "ballot"),
    ("SAT", "CHINA SAMPLES ASTEROID", "Kamo'oalewa · 1st for China", "asteroid"),
    ("SAT", "GAMBIA VOTES", "Barrow seeks 3rd term · marble ballots", "marble"),
    ("SAT", "F-16 PILOT RESCUED", "Saved off Oman by US drone ship", "jet"),
    ("SAT", "RIYADH HIT 3RD NIGHT", "Saudi intercepts · strikes back", "city"),
    ("SAT", "SAUDI STRIKES YEMEN", "Coalition hits Houthi positions", "burst"),
    ("SAT", "IRAN CLAIMS 5 TANKERS HIT", "Unverified · reported Sat evening", "tanker"),
    ("SAT", "UN CHIEF FLOATS HORMUZ DEAL", "Hormuz reopening for enrichment", "globe"),
    ("SAT", "MI6: AI RISKS 'CATASTROPHIC'", "Crisis hotline with China urged", "eye"),
    ("SAT", "HAMAS 'USED GAZA AID SITE'", "Video shows aid depot as combat base", "depot"),
    ("SAT", "TRUMP HAILS 'JUSTICE'", "'Act of justice for the 13 souls'", "star"),
    ("SAT", "SOIL DAY · VOLUNTEER DAY", "UN observances · Dec 5", "sprout"),
    # FRI — 4 December 2026
    ("FRI", "US LOSES 6,000 JOBS", "Jobless rate 4.0% · vs +90K expected", "chart"),
    ("FRI", "INDIA RAISES RATES TO 6%", "50bp hike · 5–1 vote · Malhotra", "bank"),
    ("FRI", "KYIV HIT AGAIN — DAY 4", "Ballistic missiles · east Kyiv hurt", "rocket"),
    ("FRI", "RUSSIA FIRES ~100 MISSILES", "7 killed in Kyiv · Poland hit", "rockets"),
    ("FRI", "UKRAINE HITS OIL HUB", "Kalekino, Russia · 3 tanks hit", "pump"),
    ("FRI", "EU GIVES €1.8BN TO UKRAINE", "Air defence and priority needs", "euro"),
    ("FRI", "IRAN: 3 TANKERS HIT MINES", "Hormuz · 3rd claim in days", "seamine"),
    ("FRI", "DUTERTE TRIAL, DAY 5", "UN rapporteur testifies in The Hague", "gavel"),
    ("FRI", "SARA DUTERTE TESTIFIES", "Defence rests · 3,000 protest outside", "podium"),
    ("FRI", "GUKESH ESCAPES GAME 9", "Sindarov leads 5.5–3.5 · rest day Sat", "chess"),
    ("FRI", "KIM HEADS HOME", "First state visit in 40 years ends", "train"),
    ("FRI", "NVIDIA PLUNGES 9%", "10-Q delay · AI rout · Nasdaq −2.6%", "chip"),
    ("FRI", "BITCOIN BELOW $50K", "Crashes 8% · first time in 2 years", "bitcoin"),
    ("FRI", "BOLTON GETS 6 MONTHS", "Classified notes · $2.25M fine", "bars"),
    ("FRI", "23 MIGRANTS DIE OFF TUNISIA", "4 children · boat sank off Chebba", "boat"),
    # THU — 3 December 2026
    ("THU", "5 KILLED AT NUCLEAR CENTRE", "Fire at Sarov · radiation normal", "atom"),
    ("THU", "KREMLIN READS OUT FAKE CALL", "Bogus Burnham–Macron call", "phone"),
    ("THU", "HOUTHI KILLS NAVY CHIEF", "Syria navy chief dies · Saudi base", "burst2"),
    ("THU", "STRONGEST EL NIÑO EVER", "November passes +2°C first time", "sun"),
    ("THU", "SENATE GRILLS NVIDIA CEO", "Huang admits chips smuggled to China", "capitol"),
    ("THU", "NORWAY OUSTS NOBEL CHAIR", "First time in 125 years", "medal"),
    ("THU", "SPAIN POLICE SEEK PM PROBE", "Sánchez denies graft allegations", "lens"),
    ("THU", "GAZA STORM FLOODS TENTS", "Boy, 5, drowns · 20,000 tents hit", "rain"),
]

LEAD_HEAD = "FIRST U.S. MILITARY EXECUTION IN 65 YEARS"
LEAD_SUB = ("Nidal Hasan executed by firing squad — pronounced dead 1:17 PM CT. "
            "Supreme Court refused his final stay Saturday morning. "
            "First by firing squad since 1945.")
KANIV_HEAD = "RUSSIA HITS KANIV DAM ON THE DNIPRO — AT LEAST 12 KILLED"
KANIV_SUB = "25 cruise missiles shot down · 123 drones · Day 5 of attacks on Kyiv"
AUDIT_LINE = ("EVERY STORY HAPPENED OR WAS FIRST REPORTED ON ITS LABELLED DAY  ·  "
              "SAT = TODAY  ·  FRI = YESTERDAY  ·  THU = THURSDAY")
FOOTER = "SOURCES: REUTERS · AP · BLS · RBI · CNSA · EL MUNDO · CENTCOM — ALL 38 STORIES DATE-CHECKED"


# ---------------------------------------------------------------- helpers
def wrap_text(text, fnt, max_w):
    """Greedy word wrap; returns list of lines fitting max_w pixels."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_center(d, cx, y, text, fnt, fill):
    d.text((cx - fnt.getlength(text) / 2, y), text, font=fnt, fill=fill)


def star_points(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


# ---------------------------------------------------------------- icons
def draw_icon(d, key, x, y, s, ink):
    """Draw one small pictogram inside the s×s box at (x, y)."""
    cx, cy = x + s // 2, y + s // 2
    if key == "mine":  # crossed pick + mountain
        d.polygon([(x + 4, y + s - 6), (x + s // 2, y + 8), (x + s - 4, y + s - 6)],
                  outline=ink, width=2)
        d.line([(x + 6, y + 6), (x + s - 6, y + s - 8)], fill=ink, width=3)
        d.line([(x + s - 6, y + 6), (x + 6, y + s - 8)], fill=ink, width=3)
    elif key == "ballot":  # ballot box + paper
        d.rectangle([x + 4, y + s // 2, x + s - 4, y + s - 4], outline=ink, width=2)
        d.rectangle([x + 8, y + s // 2 - 6, x + s - 8, y + s // 2 + 2], fill=ink)
        d.polygon([(x + s // 2 - 5, y + 4), (x + s // 2 + 5, y + 4),
                   (x + s // 2 + 3, y + s // 2 - 4), (x + s // 2 - 3, y + s // 2 - 4)],
                  fill=ink)
    elif key == "asteroid":
        d.ellipse([x + 6, y + 6, x + s - 6, y + s - 6], outline=ink, width=2)
        d.ellipse([x + 12, y + 12, x + 17, y + 17], fill=ink)
        d.ellipse([x + s - 18, y + s - 16, x + s - 13, y + s - 11], fill=ink)
        d.ellipse([x + 4, y + 2, x + s - 4, y + s - 2], outline=ink, width=1)
    elif key == "marble":  # marble + drum
        d.rectangle([x + 4, y + s - 12, x + s - 4, y + s - 4], outline=ink, width=2)
        d.ellipse([x + s // 2 - 7, y + 4, x + s // 2 + 7, y + 18], fill=ink)
        d.ellipse([x + s // 2 - 4, y + 7, x + s // 2, y + 11], fill=CREAM)
    elif key == "jet":
        d.polygon([(x + s - 2, cy), (x + 6, cy - 6), (x + 14, cy), (x + 6, cy + 6)],
                  fill=ink)
        d.polygon([(x + 12, cy - 2), (x + 22, cy - 12), (x + 24, cy - 2)], fill=ink)
        d.polygon([(x + 12, cy + 2), (x + 22, cy + 12), (x + 24, cy + 2)], fill=ink)
    elif key == "city":
        d.rectangle([x + 4, y + 12, x + 13, y + s - 4], outline=ink, width=2)
        d.rectangle([x + 15, y + 4, x + 24, y + s - 4], fill=ink)
        d.rectangle([x + 26, y + 16, x + s - 4, y + s - 4], outline=ink, width=2)
        d.line([(x + 4, y + s - 4), (x + s - 4, y + s - 4)], fill=ink, width=2)
    elif key in ("burst", "burst2"):
        d.polygon(star_points(cx, cy, s // 2 - 2, s // 5, points=8), fill=ink)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=CREAM)
    elif key == "tanker":
        d.polygon([(x + 4, y + s // 2 + 2), (x + s - 4, y + s // 2 + 2),
                   (x + s - 8, y + s - 8), (x + 8, y + s - 8)], fill=ink)
        d.rectangle([x + 8, y + 8, x + 14, y + s // 2], fill=ink)
        d.rectangle([x + 17, y + 12, x + 23, y + s // 2], fill=ink)
        d.line([(x + 2, y + s - 4), (x + s - 2, y + s - 4)], fill=ink, width=2)
    elif key == "globe":
        d.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], outline=ink, width=2)
        d.ellipse([cx - 6, y + 4, cx + 6, y + s - 4], outline=ink, width=1)
        d.line([(x + 4, cy), (x + s - 4, cy)], fill=ink, width=1)
    elif key == "eye":
        d.ellipse([x + 4, cy - 8, x + s - 4, cy + 8], outline=ink, width=2)
        d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=ink)
        d.arc([x + 6, y + 2, x + s - 6, y + 14], 200, 340, fill=ink, width=2)
    elif key == "depot":
        d.polygon([(x + 4, y + 14), (cx, y + 4), (x + s - 4, y + 14)], fill=ink)
        d.rectangle([x + 6, y + 14, x + s - 6, y + s - 4], outline=ink, width=2)
        d.rectangle([cx - 4, y + s - 14, cx + 4, y + s - 4], fill=ink)
    elif key == "star":
        d.polygon(star_points(cx, cy, s // 2 - 2, s // 5), fill=ink)
    elif key == "sprout":
        d.line([(cx, y + s - 4), (cx, y + 12)], fill=ink, width=2)
        d.ellipse([x + 4, y + 8, cx - 1, y + 20], fill=ink)
        d.ellipse([cx + 1, y + 6, x + s - 4, y + 18], fill=ink)
    elif key == "chart":  # falling bars
        d.line([(x + 4, y + s - 6), (x + s - 4, y + s - 6)], fill=ink, width=2)
        d.line([(x + 4, y + s - 6), (x + 4, y + 6)], fill=ink, width=2)
        for i, h in enumerate((18, 13, 8, 3)):
            bx = x + 7 + i * 6
            d.rectangle([bx, y + s - 8 - h, bx + 4, y + s - 8], fill=ink)
    elif key == "bank":
        d.polygon([(x + 2, y + 12), (cx, y + 2), (x + s - 2, y + 12)], fill=ink)
        for i in range(3):
            bx = x + 6 + i * 9
            d.rectangle([bx, y + 14, bx + 4, y + s - 8], fill=ink)
        d.rectangle([x + 4, y + s - 8, x + s - 4, y + s - 4], fill=ink)
    elif key == "rocket":
        d.polygon([(cx, y + 2), (cx + 6, y + 16), (cx, y + 28), (cx - 6, y + 16)],
                  fill=ink)
        d.polygon([(cx - 4, y + 24), (cx, y + s - 4), (cx + 4, y + 24)], fill=(214, 90, 40))
        d.ellipse([x + 4, y + 4, x + 12, y + 12], outline=ink, width=1)
    elif key == "rockets":
        for i, off in enumerate((0, 10, 20)):
            bx = x + off
            d.polygon([(bx + 5, y + 2), (bx + 9, y + 12), (bx + 5, y + 22),
                       (bx + 1, y + 12)], fill=ink)
    elif key == "pump":  # oil pumpjack
        d.line([(x + 6, y + s - 6), (x + s - 6, y + s - 6)], fill=ink, width=2)
        d.line([(cx, y + 8), (cx, y + s - 6)], fill=ink, width=2)
        d.line([(x + 6, y + 8), (x + s - 6, y + 12)], fill=ink, width=3)
        d.line([(x + s - 8, y + 12), (x + s - 8, y + 22)], fill=ink, width=2)
    elif key == "euro":
        d.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], outline=ink, width=2)
        for i in range(5):
            a = math.radians(-90 + i * 72)
            sx, sy = cx + 11 * math.cos(a), cy + 11 * math.sin(a)
            d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=ink)
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=ink)
    elif key == "seamine":
        d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=ink)
        for i in range(8):
            a = math.radians(i * 45)
            d.line([(cx + 9 * math.cos(a), cy + 9 * math.sin(a)),
                    (cx + 14 * math.cos(a), cy + 14 * math.sin(a))], fill=ink, width=2)
        d.line([(x + 2, y + s - 4), (x + s - 2, y + s - 4)], fill=ink, width=2)
    elif key == "gavel":
        d.rectangle([x + 6, y + 8, x + s - 8, y + 16], fill=ink)
        d.line([(cx, y + 16), (cx + 8, y + s - 8)], fill=ink, width=3)
        d.rectangle([x + 6, y + s - 8, x + s - 6, y + s - 4], fill=ink)
    elif key == "podium":
        d.polygon([(x + 8, y + 12), (x + s - 8, y + 12), (x + s - 4, y + s - 4),
                   (x + 4, y + s - 4)], fill=ink)
        d.line([(cx, y + 4), (cx, y + 12)], fill=ink, width=2)
        d.ellipse([cx - 3, y + 2, cx + 3, y + 8], fill=ink)
    elif key == "chess":
        for r in range(3):
            for c in range(3):
                if (r + c) % 2 == 0:
                    d.rectangle([x + 5 + c * 8, y + 5 + r * 8,
                                 x + 12 + c * 8, y + 12 + r * 8], fill=ink)
        d.rectangle([x + 4, y + 4, x + s - 4, y + s - 4], outline=ink, width=2)
    elif key == "train":
        d.rectangle([x + 4, y + 8, x + s - 4, y + s - 10], outline=ink, width=2)
        d.rectangle([x + 8, y + 12, x + 15, y + 19], fill=ink)
        d.rectangle([x + 19, y + 12, x + 26, y + 19], fill=ink)
        d.ellipse([x + 8, y + s - 12, x + 14, y + s - 6], fill=ink)
        d.ellipse([x + s - 14, y + s - 12, x + s - 8, y + s - 6], fill=ink)
    elif key == "chip":
        d.rectangle([x + 8, y + 8, x + s - 8, y + s - 8], outline=ink, width=2)
        d.rectangle([x + 13, y + 13, x + s - 13, y + s - 13], fill=ink)
        for i in range(3):
            d.line([(x + 10 + i * 8, y + 2), (x + 10 + i * 8, y + 8)], fill=ink, width=2)
            d.line([(x + 10 + i * 8, y + s - 8), (x + 10 + i * 8, y + s - 2)],
                   fill=ink, width=2)
    elif key == "bitcoin":
        d.ellipse([x + 4, y + 4, x + s - 4, y + s - 4], outline=ink, width=2)
        fnt = font(SANS_B, 20)
        d.text((cx - fnt.getlength("B") / 2, cy - 11), "B", font=fnt, fill=ink)
    elif key == "bars":
        d.rectangle([x + 4, y + 4, x + s - 4, y + s - 4], outline=ink, width=2)
        for i in range(4):
            bx = x + 9 + i * 6
            d.line([(bx, y + 6), (bx, y + s - 6)], fill=ink, width=2)
    elif key == "boat":
        d.polygon([(cx, y + 4), (cx, y + 20), (x + s - 8, y + 20)], fill=ink)
        d.line([(cx, y + 4), (cx, y + 22)], fill=ink, width=2)
        d.polygon([(x + 4, y + 22), (x + s - 4, y + 22), (x + s - 8, y + s - 6),
                   (x + 8, y + s - 6)], fill=ink)
        d.line([(x + 2, y + s - 3), (x + s - 2, y + s - 3)], fill=ink, width=1)
    elif key == "atom":
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=ink)
        d.ellipse([x + 4, y + 8, x + s - 4, y + s - 8], outline=ink, width=1)
        d.ellipse([x + 8, y + 4, x + s - 8, y + s - 4], outline=ink, width=1)
    elif key == "phone":
        d.rectangle([x + 10, y + 4, x + s - 10, y + s - 4], outline=ink, width=2)
        d.line([(x + 13, y + 8), (x + s - 13, y + s - 8)], fill=ink, width=2)
        d.line([(x + s - 13, y + 8), (x + 13, y + s - 8)], fill=ink, width=2)
    elif key == "sun":
        d.ellipse([cx - 8, cy - 8, cx + 8, cy + 8], fill=ink)
        for i in range(8):
            a = math.radians(i * 45)
            d.line([(cx + 11 * math.cos(a), cy + 11 * math.sin(a)),
                    (cx + 14 * math.cos(a), cy + 14 * math.sin(a))], fill=ink, width=2)
        d.line([(x + 2, y + s - 5), (x + 12, y + s - 8), (x + 22, y + s - 5),
                (x + s - 2, y + s - 8)], fill=ink, width=2)
    elif key == "capitol":
        d.pieslice([cx - 9, y + 2, cx + 9, y + 16], 180, 360, fill=ink)
        d.rectangle([x + 6, y + 16, x + s - 6, y + 20], fill=ink)
        for i in range(3):
            bx = x + 9 + i * 8
            d.rectangle([bx, y + 20, bx + 3, y + s - 8], fill=ink)
        d.rectangle([x + 4, y + s - 8, x + s - 4, y + s - 4], fill=ink)
    elif key == "medal":
        d.polygon([(cx - 8, y + 2), (cx + 8, y + 2), (cx + 4, y + 16),
                   (cx - 4, y + 16)], fill=ink)
        d.ellipse([cx - 10, cy - 2, cx + 10, cy + 18], outline=ink, width=2)
        d.polygon(star_points(cx, cy + 8, 5, 2), fill=ink)
    elif key == "lens":
        d.ellipse([x + 4, y + 4, x + 24, y + 24], outline=ink, width=2)
        d.line([(x + 22, y + 22), (x + s - 4, y + s - 4)], fill=ink, width=3)
    elif key == "rain":
        d.ellipse([x + 6, y + 6, x + 20, y + 18], fill=ink)
        d.ellipse([x + 14, y + 4, x + s - 6, y + 18], fill=ink)
        for i in range(3):
            bx = x + 10 + i * 8
            d.line([(bx, y + 22), (bx - 2, y + s - 4)], fill=ink, width=2)


# ---------------------------------------------------------------- sections
def draw_masthead(d):
    d.rectangle([0, 0, W, 116], fill=NAVY)
    d.rectangle([0, 114, W, 116], fill=GOLD)
    f_title = font(SERIF_B, 52)
    f_sub = font(SANS_B, 20)
    text_center(d, W // 2, 12, "SATURDAY 5 DECEMBER 2026", f_title, CREAM)
    text_center(d, W // 2, 76, "T H E   W O R L D   I N   O N E   D A Y", f_sub, GOLD)


def draw_lead(d):
    d.rectangle([0, 116, W, 232], fill=LEAD_BG)
    # firing-squad silhouette: gate posts + 5 figures
    ix, iy = 22, 138
    d.rectangle([ix, iy, ix + 8, iy + 72], fill=CREAM)
    d.rectangle([ix + 96, iy, ix + 104, iy + 72], fill=CREAM)
    d.rectangle([ix, iy, ix + 104, iy + 8], fill=CREAM)
    for i in range(5):
        fx = ix + 12 + i * 18
        d.ellipse([fx + 3, iy + 26, fx + 11, iy + 34], fill=CREAM)
        d.rectangle([fx, iy + 34, fx + 14, iy + 62], fill=CREAM)
        d.line([(fx + 12, iy + 40), (fx + 22, iy + 36)], fill=CREAM, width=3)
    f_head = font(SANS_B, 27)
    f_sub = font(SANS, 16)
    tx = 150
    d.text((tx, 130), LEAD_HEAD, font=f_head, fill=CREAM)
    for i, line in enumerate(wrap_text(LEAD_SUB, f_sub, W - tx - 130)):
        d.text((tx, 168 + i * 21), line, font=f_sub, fill=(232, 222, 200))
    # badge
    f_badge = font(SANS_B, 15)
    label = "SAT · EXECUTED"
    bw = f_badge.getlength(label) + 18
    d.rectangle([W - bw - 16, 128, W - 16, 152], fill=GOLD)
    d.text((W - bw - 7, 132), label, font=f_badge, fill=NAVY)


def draw_kaniv(d):
    d.rectangle([0, 232, W, 310], fill=KANIV_BG)
    d.rectangle([0, 232, W, 234], fill=ACCENT)
    # dam pictogram: wall + water + blast
    ix, iy = 24, 244
    d.rectangle([ix, iy + 22, ix + 92, iy + 52], fill=NAVY)
    for i in range(4):
        d.rectangle([ix + 8 + i * 22, iy + 26, ix + 16 + i * 22, iy + 48],
                    fill=CREAM)
    d.polygon(star_points(ix + 46, iy + 8, 14, 6, points=7), fill=ACCENT)
    d.line([(ix, iy + 56), (ix + 92, iy + 56)], fill=(60, 110, 160), width=3)
    d.line([(ix + 6, iy + 62), (ix + 86, iy + 62)], fill=(60, 110, 160), width=2)
    f_head = font(SANS_B, 21)
    f_sub = font(SANS, 15)
    tx = 136
    d.text((tx, 244), KANIV_HEAD, font=f_head, fill=ACCENT)
    d.text((tx, 274), KANIV_SUB, font=f_sub, fill=INK)
    f_badge = font(SANS_B, 14)
    label = "SAT"
    bw = f_badge.getlength(label) + 16
    d.rectangle([W - bw - 16, 244, W - 16, 266], fill=ACCENT)
    d.text((W - bw - 8, 247), label, font=f_badge, fill=CREAM)


def draw_audit_bar(d):
    d.rectangle([0, 310, W, 334], fill=NAVY)
    f = font(SANS_B, 12)
    text_center(d, W // 2, 316, AUDIT_LINE, f, GOLD)


def draw_panel(d, px, py, pw, ph, day, head, sub, icon):
    d.rectangle([px, py, px + pw, py + ph], fill=PANEL_BG, outline=PANEL_LINE)
    # icon zone (left, narrower so headlines fit in two lines)
    draw_icon(d, icon, px + 4, py + (ph - 30) // 2, 30, INK)
    tx = px + 38
    tw = px + pw - 6 - tx
    # day chip
    f_chip = font(SANS_B, 11)
    chip_w = f_chip.getlength(day) + 10
    d.rectangle([tx, py + 6, tx + chip_w, py + 20], fill=DAY[day])
    d.text((tx + 5, py + 7), day, font=f_chip, fill=CREAM)
    # headline (up to 2 lines by construction — see wrap check)
    f_head = font(SANS_B, 12)
    lines = wrap_text(head, f_head, tw)
    y = py + 24
    for line in lines[:2]:
        d.text((tx, y), line, font=f_head, fill=INK)
        y += 15
    # subline (up to 2 lines)
    f_sub = font(SANS, 10)
    for line in wrap_text(sub, f_sub, tw)[:2]:
        d.text((tx, y + 1), line, font=f_sub, fill=MUTED)
        y += 13


def draw_footer(d):
    d.rectangle([0, 1000, W, H], fill=NAVY)
    f = font(SANS_B, 11)
    text_center(d, W // 2, 1007, FOOTER, f, GOLD)


# ---------------------------------------------------------------- build
def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_lead(d)
    draw_kaniv(d)
    draw_audit_bar(d)
    # grid 6x6
    gx, gy = 6, 340
    gw, gh = W - 12, 1000 - 340
    gap = 4
    cw = (gw - gap * 5) // 6
    ch = (gh - gap * 5) // 6
    for i, (day, head, sub, icon) in enumerate(PANELS):
        r, c = divmod(i, 6)
        px = gx + c * (cw + gap)
        py = gy + r * (ch + gap)
        draw_panel(d, px, py, cw, ch, day, head, sub, icon)
    draw_footer(d)
    return img


def main():
    img = build()
    pal = img.quantize(colors=48, method=Image.MEDIANCUT, dither=Image.Dither.NONE)
    out = os.path.join(HERE, "entry.png")
    pal.save(out, optimize=True, compress_level=9)
    print("saved", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
