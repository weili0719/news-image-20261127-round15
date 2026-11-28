"""World News in One Image - Friday 27 November 2026 (round 15).

A code-drawn newspaper front page: 52 verified stories from 27 November 2026,
13 pictured stories, a dotted world map, a UTC timeline and a 39-story index.
Rendered with PIL only. Deterministic: same code + same data = same bytes.
Run:  python3 compose.py   -> writes entry.jpg next to this file.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W = H = 1024
PAPER = (246, 241, 229)
INK = (26, 26, 26)
NAVY = (22, 36, 94)
RED = (176, 30, 36)
GOLD = (201, 162, 39)
GREY = (110, 106, 96)
RULE = (150, 144, 130)
MAPDOT = (58, 56, 50)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
SERIF = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANSB = "DejaVuSans-Bold.ttf"


def F(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


# ---------------------------------------------------------------- data
# region colours (hue families kept from the winning layout)
REG_COL = {
    "EUROPE": (36, 86, 166), "S ASIA": (31, 138, 112), "E ASIA": (122, 63, 160),
    "MIDEAST": (192, 57, 43), "AFRICA": (183, 121, 31), "SE ASIA": (91, 122, 106),
    "N AMER": (22, 54, 92), "GLOBAL": (107, 114, 128), "LATAM": (47, 125, 50),
    "OCEANIA": (14, 124, 123),
}
# (label, count) in bar order; the UN story counts as GLOBAL so the bar sums to 52
REGIONS = [("EUROPE", 16), ("S ASIA", 8), ("E ASIA", 7), ("MIDEAST", 7),
           ("AFRICA", 5), ("SE ASIA", 3)]
SMALL_REGIONS = [("N AMER", 2), ("GLOBAL", 2), ("LATAM", 1), ("OCEANIA", 1)]

STATS = [
    ("2", "Italians killed in Kuwait strike"),
    ("$97.71", "Brent intraday, top since 6 Nov"),
    ("EUR 45bn", "Ukraine loan backed by 24 states"),
    ("961,000", "Peak without power in US storm"),
    ("12,021", "Ebola cases in DR Congo"),
    ("77,000", "UK net migration at 29-year low"),
]

# (time, line one, line two) — times are UTC, as the day unfolded
TIMELINE = [
    ("00:00", "Storm peak:", "~961k out"),
    ("01:00", "NZ final count:", "hung House"),
    ("02:00", "EU summit ends,", "no deal"),
    ("07:45", "Brent hits", "$97.71"),
    ("11:00", "Kuwait strike", "kills 2"),
    ("16:00", "Russia fires", "155 drones"),
    ("18:50", "Chess Game 3", "drawn 1.5-1.5"),
]

# (num, place, region, topic, headline, body, tag, source, lon, lat)
PANELS = [
    (1, "KUWAIT", "MIDEAST", "DRONE WAR",
     "Drone strike kills two Italians in Kuwait",
     "Rheinmetall Italia technicians hit at an air-defence site; Italy blames Iran, Tehran denies it.",
     "CONFIRMED", "Reuters, CNN", 47.98, 29.38),
    (2, "STRAIT OF HORMUZ", "MIDEAST", "OIL",
     "Mines hit two tankers; Brent nears $97",
     "Ships catch fire off Oman; Brent climbed to $97.71, its highest since 6 November.",
     "CONFIRMED", "Reuters", 56.0, 26.3),
    (3, "BRUSSELS", "EUROPE", "EU SUMMIT",
     "EU summit ends with no budget deal",
     "24 states back a EUR 45bn Ukraine loan for 2027, but the 2028-34 budget talks fail. Dec retry.",
     "OFFICIAL", "Costa, von der Leyen", 4.35, 50.85),
    (4, "NEW YORK", "N AMER", "WEATHER",
     "Storm cuts power to nearly 1m on Thanksgiving",
     "Macy's 100th parade postponed, a first; 2,400+ flights delayed.",
     "CONFIRMED", "PowerOutage.us, NPR", -74.0, 40.71),
    (5, "MAR-A-LAGO", "N AMER", "TRUMP",
     "Trump says Putin welcome at G20",
     "Trump says Putin 'would like to make a deal' to end the Ukraine war.",
     "CONFIRMED", "Kyiv Post", -80.03, 26.68),
    (6, "GAZA", "MIDEAST", "CEASEFIRE",
     "Israel kills senior Hamas official in Gaza",
     "Khaled Abu Nada dies in a Deir al-Balah flat, third such killing since Tue.",
     "CONFIRMED", "AP, Dawn", 34.47, 31.50),
    (7, "E. CONGO", "AFRICA", "HEALTH",
     "Ebola outbreak passes 12,000 cases",
     "12,021 cases; 5,904 dead, ministry data show; fighting forces responders out.",
     "OFFICIAL", "DRC health ministry", 29.22, -1.66),
    (8, "KYIV", "EUROPE", "UKRAINE WAR",
     "Russia fires 155 drones overnight",
     "110 downed; hits at 27 sites. Estonia scrambles NATO jets as alerts sound.",
     "OFFICIAL", "Ukraine Air Force", 30.52, 50.45),
    (9, "WELLINGTON", "OCEANIA", "ELECTION",
     "NZ final count leaves hung House",
     "Coalition holds 65 of 130 seats, one short; Opportunity (7) now decides.",
     "OFFICIAL", "Electoral Commission", 174.78, -41.29),
    (10, "LONDON", "EUROPE", "MIGRATION",
     "UK net migration falls to 77,000",
     "Lowest since 1997 outside Covid; 738,000 in, 661,000 out in year to June.",
     "OFFICIAL", "ONS", -0.13, 51.51),
    (11, "SEOUL", "E ASIA", "ECONOMY",
     "Bank of Korea lifts rate to 3.25%",
     "Third hike since July, 5-2 vote; 2027 growth forecast lifted to 4.1% on chips.",
     "OFFICIAL", "Bank of Korea", 126.98, 37.57),
    (12, "GENEVA", "EUROPE", "CHESS",
     "Chess title match still level at 1.5-1.5",
     "Game 3 ends in 60-move draw; Gukesh holds Sindarov with Black. Game 4 on Sat.",
     "CONFIRMED", "Chess.com", 6.14, 46.20),
    (13, "JAZAN", "MIDEAST", "ENERGY",
     "Houthi strike hits Saudi Aramco refinery",
     "One Nepali worker killed, several hurt; part of the refinery halted.",
     "CONFIRMED", "Saudi Energy Ministry", 42.55, 16.89),
]

# (num, city, headline) — region counts reconcile with the bar via the UN item
MORE = [
    (14, "Karachi", "Building toll now 8; 13 missing"),
    (15, "Bangkok", "Fire at Bangchak refinery; units shut"),
    (16, "Paris", "Depardieu to face trial over 2018 case"),
    (17, "Nairobi", "Court halts US-backed Ebola facility"),
    (18, "Yangon", "Myanmar rejects parts of ICJ ruling"),
    (19, "Taiz", "Strike blamed on Saudis kills 11"),
    (20, "Quetta", "Convoy attack kills 7 soldiers"),
    (21, "Helsinki", "Finland extends border act to 2028"),
    (22, "Minsk", "Russia, Ukraine swap bodies of fallen"),
    (23, "Cairo", "AFP hit by cyberattack; site offline"),
    (24, "Kathmandu", "Nepal to declare 4,000 flood dead"),
    (25, "Dhaka", "Tear gas fired at garment protests"),
    (26, "Buenos Aires", "Argentina bans money printing"),
    (27, "Jakarta", "Candy factory fire toll rises to 26"),
    (28, "Berlin", "SAP weighs cutting 10,000 jobs"),
    (29, "Shanghai", "Nvidia chips at Huang-linked site"),
    (30, "New Delhi", "India wants Pakistan drama off Netflix"),
    (31, "Kyiv", "Zelenskyy warns on Black Sea exports"),
    (32, "Markets", "Gold steadies near $3,565"),
    (33, "Geneva", "UN: hunger to worsen in 16 areas"),
    (34, "Warsaw", "Poland to sign Palantir defence deal"),
    (35, "Kyiv", "Russia has lost 1.6m troops, Kyiv claims"),
    (36, "New Delhi", "Modi to revive women's quota bill"),
    (37, "Taipei", "Taiwan, EU eye closer defence ties"),
    (38, "Berlin", "India, Germany hold partnership talks"),
    (39, "Islamabad", "PTI condemns bid to detain Rehman"),
    (40, "Tokyo", "Japan eyes JPY 35bn defence over 5 years"),
    (41, "Cairo", "Tanker fire kills 31; driver detained"),
    (42, "Kuwait", "Kuwait summons Iran envoy over attacks"),
    (43, "Tallinn", "Estonia scrambles NATO jets"),
    (44, "New Delhi", "Building collapse kills 2; 8 rescued"),
    (45, "Seoul", "Samsung pays KRW 30tn dividend"),
    (46, "Riyadh", "Houthis claimed Ras Tanura strikes"),
    (47, "Brussels", "Costa gets 3 weeks for budget deal"),
    (48, "Beijing", "Trump plays down China-Iran intel row"),
    (49, "Budapest", "3 states sit out Ukraine loan"),
    (50, "London", "UK condemns Kuwait drone strike"),
    (51, "Kinshasa", "WHO unveils $1.58bn Ebola plan"),
    (52, "Seoul", "Finance chiefs hold fire after hike"),
]

# ---------------------------------------------------------------- helpers
def wrap(d, text, font, maxw):
    """Greedy word wrap, measured with the real font."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if d.textlength(trial, font=font) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_font(d, text, name, size, maxw, min_size=8):
    """Largest font size (down to min_size) that fits text on one line."""
    s = size
    while s > min_size and d.textlength(text, font=F(name, s)) > maxw:
        s -= 1
    return F(name, s)


def text_block(d, text, x, y, w, name, size, max_lines, leading, fill=INK,
               min_size=8):
    """Draw wrapped text, shrinking the font until it fits in max_lines.
    Returns the y just below the block."""
    s = size
    while s >= min_size:
        f = F(name, s)
        lines = wrap(d, text, f, w)
        if len(lines) <= max_lines:
            break
        s -= 1
    f = F(name, s)
    lines = wrap(d, text, f, w)[:max_lines]
    yy = y
    for ln in lines:
        d.text((x, yy), ln, font=f, fill=fill)
        yy += int(s * leading)
    return yy


def burst(d, cx, cy, r1, r2, n, fill):
    """Starburst: n spikes alternating outer/inner radius."""
    pts = []
    for i in range(n * 2):
        ang = math.pi * i / n - math.pi / 2
        r = r1 if i % 2 == 0 else r2
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    d.polygon(pts, fill=fill)


def cloud(d, x, y, w, h, fill):
    d.ellipse([x, y + h * 0.3, x + w * 0.45, y + h], fill=fill)
    d.ellipse([x + w * 0.25, y, x + w * 0.75, y + h * 0.8], fill=fill)
    d.ellipse([x + w * 0.55, y + h * 0.3, x + w, y + h], fill=fill)
    d.rectangle([x + w * 0.1, y + h * 0.6, x + w * 0.9, y + h], fill=fill)


def skyline(d, x, y, w, h, colour, windows=(240, 200, 90)):
    """Row of flat towers with lit windows."""
    n = max(2, int(w // 26))
    bw = w // n
    for i in range(n):
        bh = h * (0.45 + 0.5 * ((i * 37) % 10) / 10.0)
        bx = x + i * bw + 2
        d.rectangle([bx, y + h - bh, bx + bw - 4, y + h], fill=colour)
        for wy in range(2):
            for wx in range(2):
                if (i + wy + wx) % 2 == 0:
                    d.rectangle([bx + 4 + wx * 7, y + h - bh + 5 + wy * 9,
                                 bx + 8 + wx * 7, y + h - bh + 9 + wy * 9],
                                fill=windows)


# ---------------------------------------------------------------- scenes
# Every scene sits on a LIGHT background so the 13-picture grid reads bright
# at thumbnail size. Each painter gets the scene box (x, y, w, h).
def sc_kuwait(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(244, 214, 160))
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(214, 178, 118))
    # radar dish on a pole
    d.rectangle([x + w * 0.20, y + h * 0.30, x + w * 0.20 + 3, y + h * 0.72],
                fill=(60, 60, 60))
    d.pieslice([x + w * 0.12, y + h * 0.08, x + w * 0.30, y + h * 0.42],
               200, 340, fill=(70, 70, 70))
    # drone silhouette in the sky
    dx, dy = x + w * 0.62, y + h * 0.22
    d.ellipse([dx - 16, dy - 3, dx + 16, dy + 3], fill=(40, 40, 40))
    d.ellipse([dx - 4, dy - 6, dx + 4, dy + 6], fill=(40, 40, 40))
    d.line([dx - 22, dy - 6, dx - 12, dy], fill=(40, 40, 40), width=2)
    d.line([dx + 12, dy, dx + 22, dy - 6], fill=(40, 40, 40), width=2)
    # air-defence building with lit windows
    d.rectangle([x + w * 0.55, y + h * 0.52, x + w * 0.88, y + h * 0.72],
                fill=(96, 96, 96))
    for i in range(4):
        d.rectangle([x + w * (0.58 + i * 0.07), y + h * 0.58,
                     x + w * (0.62 + i * 0.07), y + h * 0.66],
                    fill=(250, 210, 90))
    burst(d, x + w * 0.90, y + h * 0.42, 12, 5, 8, (240, 120, 20))


def sc_hormuz(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(168, 208, 232))
    d.ellipse([x + w * 0.82, y + h * 0.06, x + w * 0.94, y + h * 0.26],
              fill=(250, 210, 90))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(38, 96, 150))
    d.rectangle([x, y + h * 0.55, x + w, y + h * 0.62], fill=(70, 140, 190))
    # big red tanker
    d.polygon([(x + w * 0.08, y + h * 0.62), (x + w * 0.92, y + h * 0.62),
               (x + w * 0.86, y + h * 0.88), (x + w * 0.14, y + h * 0.88)],
              fill=(178, 52, 44))
    for i, c in enumerate([(240, 200, 90), (90, 160, 90), (220, 220, 220)]):
        d.rectangle([x + w * (0.16 + i * 0.22), y + h * 0.40,
                     x + w * (0.34 + i * 0.22), y + h * 0.62], fill=c)
    burst(d, x + w * 0.30, y + h * 0.42, 11, 5, 8, (240, 120, 20))
    # sea mines
    for mx, my in [(0.78, 0.80), (0.68, 0.90)]:
        cx, cy = x + w * mx, y + h * my
        d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=(30, 30, 30))
        for ang in range(0, 360, 60):
            d.line([cx, cy, cx + 7 * math.cos(math.radians(ang)),
                    cy + 7 * math.sin(math.radians(ang))],
                   fill=(30, 30, 30), width=1)


def sc_brussels(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(158, 196, 228))
    # EU star circle in the sky
    cx, cy, r = x + w * 0.50, y + h * 0.26, 15
    for i in range(12):
        ang = 2 * math.pi * i / 12 - math.pi / 2
        sx, sy = cx + r * math.cos(ang), cy + r * math.sin(ang)
        burst(d, sx, sy, 3.5, 1.5, 5, (250, 210, 60))
    # flags
    for fx in (0.10, 0.86):
        d.rectangle([x + w * fx, y + h * 0.30, x + w * fx + 2, y + h * 0.62],
                    fill=(60, 60, 60))
        d.rectangle([x + w * fx + 2, y + h * 0.30, x + w * fx + 16,
                     y + h * 0.42], fill=(36, 86, 166))
    # navy EU building with yellow windows
    d.rectangle([x + w * 0.14, y + h * 0.42, x + w * 0.86, y + h], fill=(28, 44, 96))
    d.rectangle([x + w * 0.14, y + h * 0.42, x + w * 0.86, y + h * 0.50],
                fill=(20, 32, 72))
    for row in range(2):
        for col in range(6):
            d.rectangle([x + w * (0.18 + col * 0.115), y + h * (0.58 + row * 0.20),
                         x + w * (0.26 + col * 0.115), y + h * (0.72 + row * 0.20)],
                        fill=(250, 210, 90))


def sc_storm(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(190, 205, 220))
    cloud(d, x + w * 0.05, y + h * 0.05, w * 0.9, h * 0.38, (74, 84, 96))
    # rain
    for i in range(9):
        rx = x + w * (0.06 + i * 0.10)
        d.line([rx, y + h * 0.46, rx - 3, y + h * 0.58], fill=(120, 140, 160),
               width=2)
    # lightning
    d.polygon([(x + w * 0.72, y + h * 0.40), (x + w * 0.64, y + h * 0.62),
               (x + w * 0.70, y + h * 0.62), (x + w * 0.62, y + h * 0.82),
               (x + w * 0.74, y + h * 0.58), (x + w * 0.68, y + h * 0.58)],
              fill=(250, 210, 60))
    skyline(d, x + w * 0.04, y + h * 0.62, w * 0.92, h * 0.38, (52, 66, 84))


def sc_maralago(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(170, 210, 235))
    d.ellipse([x + w * 0.84, y + h * 0.06, x + w * 0.95, y + h * 0.24],
              fill=(250, 210, 90))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(120, 180, 110))
    # white house, red roof
    d.rectangle([x + w * 0.18, y + h * 0.38, x + w * 0.72, y + h * 0.72],
                fill=(245, 242, 235))
    d.polygon([(x + w * 0.14, y + h * 0.40), (x + w * 0.45, y + h * 0.20),
               (x + w * 0.76, y + h * 0.40)], fill=(178, 52, 44))
    for i in range(3):
        d.rectangle([x + w * (0.24 + i * 0.16), y + h * 0.50,
                     x + w * (0.32 + i * 0.16), y + h * 0.66],
                    fill=(36, 86, 166))
    # US flag: red field, white stripes, blue canton
    d.rectangle([x + w * 0.80, y + h * 0.22, x + w * 0.80 + 2, y + h * 0.72],
                fill=(80, 80, 80))
    d.rectangle([x + w * 0.82, y + h * 0.22, x + w * 0.97, y + h * 0.36],
                fill=(178, 52, 44))
    for i in range(3):
        d.rectangle([x + w * 0.82, y + h * (0.245 + i * 0.04),
                     x + w * 0.97, y + h * (0.262 + i * 0.04)],
                    fill=(245, 242, 235))
    d.rectangle([x + w * 0.82, y + h * 0.22, x + w * 0.88, y + h * 0.29],
                fill=(36, 86, 166))
    # palm
    d.rectangle([x + w * 0.06, y + h * 0.44, x + w * 0.06 + 3, y + h * 0.72],
                fill=(120, 90, 50))
    for ang in (-50, -15, 20, 55):
        d.line([x + w * 0.075, y + h * 0.44,
                x + w * 0.075 + 12 * math.cos(math.radians(ang - 90)),
                y + h * 0.44 + 10 * math.sin(math.radians(ang - 90))],
               fill=(40, 130, 70), width=2)


def sc_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 198))
    d.ellipse([x + w * 0.80, y + h * 0.08, x + w * 0.92, y + h * 0.26],
              fill=(250, 210, 90))
    # beige buildings
    for i, bh in enumerate((0.55, 0.72, 0.48)):
        bx = x + w * (0.08 + i * 0.30)
        d.rectangle([bx, y + h * (1 - bh), bx + w * 0.26, y + h], fill=(178, 164, 138))
        for wy in range(2):
            d.rectangle([bx + 4, y + h * (1 - bh) + 6 + wy * 12,
                         bx + 10, y + h * (1 - bh) + 12 + wy * 12],
                        fill=(90, 84, 70))
    cloud(d, x + w * 0.55, y + h * 0.06, w * 0.38, h * 0.30, (120, 118, 112))
    burst(d, x + w * 0.78, y + h * 0.42, 11, 5, 8, (240, 120, 20))


def sc_ebola(d, x, y, w, h):
    # PALE background (round 14's dark teal made this panel a dark block)
    d.rectangle([x, y, x + w, y + h], fill=(232, 244, 238))
    # red virus shapes
    for cx, cy, r in [(0.28, 0.34, 13), (0.68, 0.28, 11), (0.55, 0.62, 14),
                      (0.22, 0.68, 10)]:
        px, py = x + w * cx, y + h * cy
        for i in range(10):
            ang = 2 * math.pi * i / 10
            d.line([px, py, px + (r + 5) * math.cos(ang),
                    py + (r + 5) * math.sin(ang)], fill=(200, 60, 50), width=2)
        d.ellipse([px - r, py - r, px + r, py + r], fill=(214, 72, 60))
        d.ellipse([px - r * 0.4, py - r * 0.4, px + r * 0.4, py + r * 0.4],
                  fill=(240, 140, 130))
    # medical cross badge
    bx, by = x + w * 0.78, y + h * 0.72
    d.ellipse([bx - 13, by - 13, bx + 13, by + 13], fill=(255, 255, 255),
              outline=(31, 138, 112), width=2)
    d.rectangle([bx - 3, by - 8, bx + 3, by + 8], fill=(31, 138, 112))
    d.rectangle([bx - 8, by - 3, bx + 8, by + 3], fill=(31, 138, 112))


def sc_kyiv(d, x, y, w, h):
    # LIGHT sky (round 14's navy sky made this panel a dark block)
    d.rectangle([x, y, x + w, y + h * 0.60], fill=(178, 206, 232))
    for sx, sy in [(0.15, 0.15), (0.45, 0.10), (0.80, 0.18), (0.30, 0.28)]:
        burst(d, x + w * sx, y + h * sy, 3, 1.2, 4, (250, 210, 90))
    skyline(d, x + w * 0.04, y + h * 0.34, w * 0.92, h * 0.66, (74, 88, 110))
    burst(d, x + w * 0.30, y + h * 0.40, 12, 5, 8, (240, 120, 20))
    burst(d, x + w * 0.72, y + h * 0.50, 10, 4, 8, (240, 140, 30))
    # small jet
    jx, jy = x + w * 0.55, y + h * 0.16
    d.polygon([(jx - 12, jy), (jx + 12, jy - 3), (jx + 12, jy + 3)],
              fill=(50, 50, 50))


def sc_wellington(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.60], fill=(176, 210, 232))
    d.ellipse([x + w * 0.82, y + h * 0.08, x + w * 0.93, y + h * 0.26],
              fill=(250, 210, 90))
    d.rectangle([x, y + h * 0.60, x + w, y + h], fill=(120, 180, 110))
    # Beehive: round tower + dome
    d.rectangle([x + w * 0.30, y + h * 0.34, x + w * 0.62, y + h * 0.72],
                fill=(196, 182, 150))
    d.pieslice([x + w * 0.30, y + h * 0.16, x + w * 0.62, y + h * 0.52],
               180, 360, fill=(160, 146, 116))
    for i in range(3):
        d.rectangle([x + w * (0.34 + i * 0.10), y + h * 0.44,
                     x + w * (0.40 + i * 0.10), y + h * 0.54],
                    fill=(90, 84, 70))
    # flag
    d.rectangle([x + w * 0.72, y + h * 0.26, x + w * 0.72 + 2, y + h * 0.72],
                fill=(80, 80, 80))
    d.rectangle([x + w * 0.74, y + h * 0.26, x + w * 0.88, y + h * 0.38],
                fill=(36, 86, 166))


def sc_london(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.62], fill=(170, 206, 230))
    d.ellipse([x + w * 0.82, y + h * 0.06, x + w * 0.94, y + h * 0.26],
              fill=(250, 210, 90))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(140, 160, 170))
    # parliament block
    d.rectangle([x + w * 0.30, y + h * 0.48, x + w * 0.88, y + h * 0.78],
                fill=(150, 138, 110))
    for i in range(5):
        d.rectangle([x + w * (0.34 + i * 0.10), y + h * 0.54,
                     x + w * (0.40 + i * 0.10), y + h * 0.68],
                    fill=(90, 84, 70))
    # Big Ben
    d.rectangle([x + w * 0.10, y + h * 0.22, x + w * 0.24, y + h * 0.78],
                fill=(178, 164, 130))
    d.polygon([(x + w * 0.08, y + h * 0.24), (x + w * 0.17, y + h * 0.10),
               (x + w * 0.26, y + h * 0.24)], fill=(120, 108, 84))
    d.ellipse([x + w * 0.115, y + h * 0.26, x + w * 0.225, y + h * 0.40],
              fill=(245, 242, 230))
    d.line([x + w * 0.17, y + h * 0.33, x + w * 0.17, y + h * 0.28],
           fill=(40, 40, 40), width=2)
    d.line([x + w * 0.17, y + h * 0.33, x + w * 0.205, y + h * 0.33],
           fill=(40, 40, 40), width=2)


def sc_seoul(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.58], fill=(176, 208, 232))
    d.ellipse([x + w * 0.84, y + h * 0.06, x + w * 0.94, y + h * 0.22],
              fill=(250, 210, 90))
    # N Seoul Tower
    d.rectangle([x + w * 0.62, y + h * 0.18, x + w * 0.62 + 3, y + h * 0.62],
                fill=(90, 90, 90))
    d.ellipse([x + w * 0.585, y + h * 0.10, x + w * 0.655, y + h * 0.20],
              fill=(178, 52, 44))
    skyline(d, x + w * 0.04, y + h * 0.42, w * 0.92, h * 0.58, (96, 108, 124))
    # green hill + rising line
    d.pieslice([x - w * 0.2, y + h * 0.55, x + w * 0.7, y + h * 1.15],
               270, 360, fill=(90, 160, 100))
    pts = [(x + w * 0.10, y + h * 0.78), (x + w * 0.35, y + h * 0.66),
           (x + w * 0.60, y + h * 0.70), (x + w * 0.88, y + h * 0.52)]
    d.line(pts, fill=(34, 139, 60), width=3, joint="curve")


def sc_chess(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(214, 186, 138))
    # board, 8x8
    bs = min(w * 0.52, h * 0.92)
    bx, by = x + w * 0.08, y + (h - bs) / 2
    sq = bs / 8
    for r in range(8):
        for c in range(8):
            col = (238, 226, 198) if (r + c) % 2 == 0 else (120, 84, 52)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq,
                         by + (r + 1) * sq], fill=col)
    # a few pieces as simple crowns / pawns
    for (c, r, col) in [(3, 0, (40, 40, 40)), (4, 0, (40, 40, 40)),
                        (3, 7, (245, 242, 235)), (4, 7, (245, 242, 235)),
                        (2, 6, (245, 242, 235)), (5, 1, (40, 40, 40))]:
        px, py = bx + (c + 0.5) * sq, by + (r + 0.5) * sq
        d.ellipse([px - sq * 0.28, py - sq * 0.28, px + sq * 0.28,
                   py + sq * 0.28], fill=col, outline=(60, 60, 60))
    # score badge: gold, dark text — legible at thumbnail size
    d.rectangle([x + w * 0.64, y + h * 0.10, x + w * 0.96, y + h * 0.44],
                fill=(201, 162, 39))
    f = F(SANSB, 14)
    d.text((x + w * 0.80, y + h * 0.14), "1.5-1.5", font=f, fill=(26, 26, 26),
           anchor="ma")
    f2 = F(SANSB, 8)
    d.text((x + w * 0.80, y + h * 0.31), "60 MOVES", font=f2,
           fill=(26, 26, 26), anchor="ma")


def sc_jazan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h * 0.55], fill=(246, 214, 170))
    d.ellipse([x + w * 0.80, y + h * 0.06, x + w * 0.92, y + h * 0.26],
              fill=(250, 200, 90))
    d.rectangle([x, y + h * 0.55, x + w, y + h], fill=(120, 108, 92))
    # refinery towers and tanks
    for i, tw in enumerate((0.10, 0.14, 0.09)):
        tx = x + w * (0.12 + i * 0.20)
        d.rectangle([tx, y + h * (0.72 - tw * 2.2), tx + w * 0.07,
                     y + h * 0.92], fill=(70, 70, 70))
    d.ellipse([x + w * 0.58, y + h * 0.66, x + w * 0.86, y + h * 0.92],
              fill=(150, 148, 140))
    d.rectangle([x + w * 0.58, y + h * 0.72, x + w * 0.86, y + h * 0.92],
                fill=(150, 148, 140))
    cloud(d, x + w * 0.55, y + h * 0.10, w * 0.38, h * 0.30, (110, 108, 104))
    burst(d, x + w * 0.30, y + h * 0.42, 12, 5, 8, (240, 110, 20))
    burst(d, x + w * 0.44, y + h * 0.55, 8, 3, 8, (240, 160, 40))


SCENES = {1: sc_kuwait, 2: sc_hormuz, 3: sc_brussels, 4: sc_storm,
          5: sc_maralago, 6: sc_gaza, 7: sc_ebola, 8: sc_kyiv,
          9: sc_wellington, 10: sc_london, 11: sc_seoul, 12: sc_chess,
          13: sc_jazan}


# ---------------------------------------------------------------- layout
def ctext(d, cx, y, text, font, fill, lo=8, hi=1016):
    """Centred text clamped so it never leaves [lo, hi]."""
    w = d.textlength(text, font=font)
    x = min(max(cx - w / 2, lo), hi - w)
    d.text((x, y), text, font=font, fill=fill)
    return x


def draw_top(d):
    d.rectangle([0, 0, W, 26], fill=NAVY)
    f = F(SANSB, 13)
    d.text((10, 5), "THE WORLD IN ONE DAY", font=f, fill=GOLD)
    f2 = F(SANSB, 12)
    right = "52 STORIES  ·  10 REGIONS  ·  FRIDAY 27 NOVEMBER 2026"
    d.text((W - 10, 6), right, font=f2, fill=GOLD, anchor="ra")
    # masthead, shrink to fit the page width
    title = "Friday 27 November 2026"
    tf = fit_font(d, title, SERIF, 68, W - 16)
    d.text((W // 2, 30), title, font=tf, fill=NAVY, anchor="ma")
    kicker = ("Storm cuts power to nearly a million Americans  ·  "
              "Drone attack kills two Italians in Kuwait  ·  "
              "EU summit ends with no budget deal")
    kf = fit_font(d, kicker, SANSB, 14, W - 16)
    d.text((W // 2, 100), kicker, font=kf, fill=RED, anchor="ma")
    d.line([8, 118, W - 8, 118], fill=RULE, width=1)


def draw_stats(d):
    # Number on top, label clearly BELOW it: the digits' glyphs end around
    # y0+29 at 23pt, so the label sits at y0+30 with room to spare.
    y0, y1 = 122, 164
    n = len(STATS)
    bw = (W - 16 - (n - 1) * 4) / n
    for i, (num, label) in enumerate(STATS):
        x0 = 8 + i * (bw + 4)
        d.rectangle([x0, y0, x0 + bw, y1], outline=RULE, width=1)
        nf = fit_font(d, num, SANSB, 23, bw - 10)
        d.text((x0 + bw / 2, y0 + 2), num, font=nf, fill=NAVY, anchor="ma")
        lf = F(SANS, 10)
        d.text((x0 + bw / 2, y0 + 30), label, font=lf, fill=INK, anchor="ma")


def draw_region_bar(d):
    y0, y1 = 166, 184
    total = sum(c for _, c in REGIONS)
    x = 8
    for label, count in REGIONS:
        wseg = (W - 16) * count / total
        d.rectangle([x, y0, x + wseg, y1], fill=REG_COL[label])
        lf = fit_font(d, f"{label} {count}", SANSB, 11, wseg - 4, min_size=8)
        d.text((x + wseg / 2, y0 + 3), f"{label} {count}", font=lf,
               fill=(255, 255, 255), anchor="ma")
        x += wseg
    # small regions on their OWN line, each label measured and spaced apart:
    # fixed slots, centred, so they can never overlap (round 14's defect).
    y2 = 188
    slot = (W - 16) / 4
    for i, (label, count) in enumerate(SMALL_REGIONS):
        cx = 8 + slot * (i + 0.5)
        d.text((cx, y2), f"{label} {count}", font=F(SANSB, 10), fill=INK,
               anchor="ma")


def draw_timeline(d):
    y0 = 204
    d.rectangle([8, y0, 118, y0 + 52], fill=NAVY)
    f = F(SANSB, 13)
    d.text((63, y0 + 6), "THE DAY", font=f, fill=(255, 255, 255), anchor="ma")
    d.text((63, y0 + 24), "IN UTC", font=F(SANSB, 13), fill=GOLD, anchor="ma")
    line_y = y0 + 26
    d.line([128, line_y, W - 8, line_y], fill=INK, width=2)
    # even spacing keeps every label clear of its neighbours
    xs = [150 + i * 140 for i in range(len(TIMELINE))]
    for (tm, l1, l2), cx in zip(TIMELINE, xs):
        d.ellipse([cx - 4, line_y - 4, cx + 4, line_y + 4], fill=RED)
        ctext(d, cx, line_y - 22, tm, F(SANSB, 12), RED, lo=124)
        ctext(d, cx, line_y + 8, l1, F(SANS, 10), INK, lo=124)
        ctext(d, cx, line_y + 21, l2, F(SANS, 10), INK, lo=124)


def draw_panel(d, p, x0, y0, w, h, big):
    num, place, region, topic, headline, body, tag, source, lon, lat = p
    d.rectangle([x0, y0, x0 + w, y0 + h], outline=(140, 134, 120), width=1)
    sh = 58 if big else 56
    SCENES[num](d, x0 + 1, y0 + 1, w - 2, sh - 1)
    # number badge
    bx, by = x0 + 13, y0 + 13
    d.ellipse([bx - 11, by - 11, bx + 11, by + 11], fill=RED,
              outline=(255, 255, 255), width=2)
    d.text((bx, by), str(num), font=F(SANSB, 12), fill=(255, 255, 255),
           anchor="mm")
    # flowing text: kicker, headline (2 lines), body (2 lines), tag at bottom
    y = y0 + sh + 3
    kf = F(SANSB, 10 if big else 9)
    d.text((x0 + 6, y), f"{place} · {region} · {topic}", font=kf,
           fill=REG_COL[region])
    y += 13 if big else 12
    y = text_block(d, headline, x0 + 6, y, w - 12, SANSB, 15 if big else 13,
                   2, 1.05, fill=INK)
    y = text_block(d, body, x0 + 6, y + 1, w - 12, SANS, 10 if big else 9,
                   2, 1.12, fill=(60, 58, 52))
    tag_y = y0 + h - 13
    if y > tag_y - 1:
        print(f"OVERFLOW panel {num}: body ends {y}, tag at {tag_y}")
    tf = F(SANSB, 8)
    tw = d.textlength(tag, font=tf) + 8
    d.rectangle([x0 + 6, tag_y, x0 + 6 + tw, tag_y + 11],
                fill=(31, 138, 112) if tag == "CONFIRMED" else NAVY)
    d.text((x0 + 10, tag_y + 1), tag, font=tf, fill=(255, 255, 255))
    d.text((x0 + 10 + tw, tag_y + 1), source, font=F(SANS, 8), fill=GREY)


def draw_panels(d):
    # row 1: three wide panels
    y0, h = 262, 146
    xs = [8, 348, 688]
    ws = [330, 330, 328]
    for p, x0, w in zip(PANELS[:3], xs, ws):
        draw_panel(d, p, x0, y0, w, h, big=True)
    # rows 2 and 3: five panels each
    for row, (yy, chunk) in enumerate([(412, PANELS[3:8]), (560, PANELS[8:13])]):
        for i, p in enumerate(chunk):
            x0 = 8 + i * 202
            draw_panel(d, p, x0, yy, 196, 144, big=False)


def load_map():
    rows = (HERE / "worldmap.txt").read_text().splitlines()
    return rows


def draw_bottom(d):
    y0 = 708
    d.text((8, y0), "WHERE IT HAPPENED", font=F(SANSB, 13), fill=NAVY)
    d.text((498, y0 + 2), "pins = picture numbers, coloured by region",
           font=F(SANS, 9), fill=GREY, anchor="ra")
    d.text((508, y0), "ALSO ON 27 NOVEMBER: 39 MORE STORIES",
           font=F(SANSB, 13), fill=NAVY)
    # dotted world map from the baked Natural Earth grid
    rows = load_map()
    mx0, my0, mw, mh = 12, 730, 484, 182
    nrows, ncols = len(rows), len(rows[0])
    for r, line in enumerate(rows):
        for c, ch in enumerate(line):
            if ch == "#":
                cx = mx0 + (c + 0.5) * mw / ncols
                cy = my0 + (r + 0.5) * mh / nrows
                d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=MAPDOT)
    # pins: relax overlaps, then draw leader lines to true positions
    pts = []
    for p in PANELS:
        lon, lat = p[8], p[9]
        px = mx0 + (lon + 180) / 360 * mw
        py = my0 + (84 - lat) / 142 * mh
        pts.append([px, py, p[0], REG_COL[p[2]]])
    for _ in range(10):
        moved = False
        for i in range(len(pts)):
            for j in range(i + 1, len(pts)):
                dx, dy = pts[j][0] - pts[i][0], pts[j][1] - pts[i][1]
                dist = math.hypot(dx, dy)
                if dist < 21 and dist > 0.01:
                    push = (21 - dist) / 2
                    ux, uy = dx / dist, dy / dist
                    pts[i][0] -= ux * push
                    pts[i][1] -= uy * push
                    pts[j][0] += ux * push
                    pts[j][1] += uy * push
                    moved = True
        if not moved:
            break
    for (px, py, num, col), p in zip(pts, PANELS):
        tx = mx0 + (p[8] + 180) / 360 * mw
        ty = my0 + (84 - p[9]) / 142 * mh
        px = min(max(px, mx0 + 10), mx0 + mw - 10)
        py = min(max(py, my0 + 10), my0 + mh - 10)
        if math.hypot(px - tx, ty - ty) > 4:
            d.line([tx, ty, px, py], fill=(120, 118, 110), width=1)
            d.ellipse([tx - 2, ty - 2, tx + 2, ty + 2], fill=(60, 58, 52))
        d.ellipse([px - 9, py - 9, px + 9, py + 9], fill=col,
                  outline=(255, 255, 255), width=2)
        d.text((px, py), str(num), font=F(SANSB, 10), fill=(255, 255, 255),
               anchor="mm")
    d.text((8, 916), "Pins are pictured stories 1–13, coloured by region.",
           font=F(SANS, 9), fill=GREY)
    d.text((8, 928), "Europe and Gulf pins are spread with leader lines.",
           font=F(SANS, 9), fill=GREY)
    # 39-story index, two columns; shrink any line that would overflow
    col_x = [508, 766]
    col_w = [252, 250]
    for ci, chunk in enumerate((MORE[:20], MORE[20:])):
        x = col_x[ci]
        yy = 730
        for num, city, head in chunk:
            line = f"{city}: {head}"
            fnum = F(SANSB, 10)
            d.text((x, yy), str(num), font=fnum, fill=RED)
            nw = d.textlength(str(num), font=fnum) + 4
            size = 10
            while size > 8 and d.textlength(line, font=F(SANS, size)) > col_w[ci] - nw:
                size -= 1
            d.text((x + nw, yy), line, font=F(SANS, size), fill=INK)
            yy += 10
    d.line([8, 946, W - 8, 946], fill=NAVY, width=2)


def draw_footer(d):
    y = 954
    d.text((8, y), "DATE CHECK", font=F(SANSB, 10), fill=RED)
    date_txt = ("Every story was first reported on Friday 27 November 2026; events shown "
                "happened Thu 26–Fri 27 Nov. Older context flagged: NZ election was 7 Nov "
                "(final count Fri); UK migration covers year to Jun 2026; Ebola totals are "
                "cumulative; Cairo tanker fire and Karachi building collapse were Wed 25 Nov.")
    y = text_block(d, date_txt, 96, y, W - 104, SANS, 10, 2, 1.25)
    y += 2
    d.text((8, y), "HOW SURE", font=F(SANSB, 10), fill=RED)
    y = text_block(d, "OFFICIAL = said by a government, court or agency  ·  "
                   "CONFIRMED = carried by two or more outlets  ·  "
                   "CLAIM = one side's account, not verified",
                   96, y, W - 104, SANS, 10, 1, 1.25)
    y += 2
    d.text((8, y), "Sources: Reuters · AP · BBC · CNN · Dawn · Kyiv Post · NPR · ONS · "
           "Bank of Korea · NZ Electoral Commission · Ukraine Air Force · "
           "Saudi Energy Ministry · PowerOutage.us. Pictures and map drawn in code.",
           font=F(SANS, 9), fill=GREY)
    d.text((8, 1006), "PAGE 1  ·  WORLD NEWS  ·  PRINTED 27 NOVEMBER 2026  ·  "
           "EDITION NO. 11,429", font=F(SANS, 9), fill=GREY)
    d.text((W - 8, 1006), "52 STORIES  ·  ALL VERIFIED 27 NOV 2026",
           font=F(SANSB, 9), fill=NAVY, anchor="ra")


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_top(d)
    draw_stats(d)
    draw_region_bar(d)
    draw_timeline(d)
    draw_panels(d)
    draw_bottom(d)
    draw_footer(d)
    out = HERE / "entry.jpg"
    img.save(out, "JPEG", quality=88)
    print(f"wrote {out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
