#!/usr/bin/env python3
"""news-29 b47: equal-grid front page, 13 equal cards + 1 KPI cell, no hero.
Renders entry.png 1024x1024 deterministically (PIL, build-time only)."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
NAVY = (15, 42, 74)
NAVY2 = (23, 58, 99)
CREAM = (247, 243, 232)
PAPER = (255, 253, 245)
INK = (24, 24, 24)
GREY = (90, 90, 90)
RED = (192, 57, 43)
GOLD = (201, 162, 39)
GREEN = (39, 120, 70)
BLUE = (31, 90, 160)
SKY = (178, 214, 235)
SAND = (232, 214, 170)

def F(name, size):
    base = "/usr/share/fonts/truetype/dejavu/"
    m = {"sans": "DejaVuSans.ttf", "bold": "DejaVuSans-Bold.ttf",
         "serif": "DejaVuSerif.ttf", "serifb": "DejaVuSerif-Bold.ttf",
         "serifi": "DejaVuSerif-Italic.ttf"}
    try:
        return ImageFont.truetype(base + m[name], size)
    except Exception:
        return ImageFont.load_default()

def wrap(d, text, font, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(d, text, font, maxw):
    """Shrink font size until text fits maxw; returns (font, text)."""
    f = font
    while d.textlength(text, font=f) > maxw and f.size > 7:
        f = F("bold" if "Bold" in f.path else "sans", f.size - 1) if hasattr(f, "path") else f
        break
    return f

BADGE_COL = {"OFFICIAL": (31, 90, 160), "CONFIRMED": (39, 120, 70),
             "REPORTED": (176, 120, 20), "CLAIM": (192, 57, 43)}

CARDS = [
    (1, "MADRID", "Europe", "ELECTION", "OFFICIAL",
     "Spain's right wins 186 of 350 seats; Sanchez concedes",
     "PP 132 + UPN 2 - Vox 52 - PSOE 116. Majority is 176.",
     "Interior Ministry - RTE - CNN", "TURNOUT 79%+"),
    (2, "STRAIT OF HORMUZ", "Middle East", "CONFLICT", "CLAIM",
     "Iran's Guards say 3 tankers hit mines in Hormuz",
     "Not verified: US says main lanes are clear.",
     "Tasnim - Al Jazeera - CENTCOM", "3 TANKERS"),
    (3, "KYIV", "Eastern Europe", "DIPLOMACY", "CONFIRMED",
     "Zelensky offers a ceasefire on the current front line",
     "\"A very careful compromise,\" he says. About 08:00 UTC.",
     "Al Jazeera - Kyiv Post", "CEASEFIRE OFFER"),
    (4, "INNER MONGOLIA", "Asia-Pacific", "SPACE", "OFFICIAL",
     "Shenzhou-23 lands with Pakistan's first astronaut",
     "189 days in orbit for two of the three crew. 21:21 UTC.",
     "Xinhua - CMSA - RTHK", "LANDED 21:21 UTC"),
    (5, "BERN", "Europe", "REFERENDUM", "OFFICIAL",
     "Swiss voters ease limits on arms exports",
     "54.3% yes in the national referendum. 11:00 UTC polls close.",
     "swissinfo - AFP", "54.3% YES"),
    (6, "JERUSALEM", "Middle East", "SECURITY", "OFFICIAL",
     "Israel backs pilot deployment of Gaza stabilisation force",
     "Its task: disarm Hamas. Ben-Gvir votes no.",
     "France 24 - CNBC - Arab News", "PILOT APPROVED"),
    (7, "KOHLU, PAKISTAN", "South Asia", "ATTACK", "CONFIRMED",
     "Gunmen kill 11 coal miners in Balochistan",
     "11 dead, taken from two trucks, police say.",
     "Reuters - Dawn - Arab News", "11 MINERS KILLED"),
    (8, "WEST KORDOFAN, SUDAN", "Africa", "CONFLICT", "REPORTED",
     "Drone strikes kill 14 civilians in Sudan",
     "14 dead: 8 in a car, 6 in a restaurant.",
     "AFP - Sudan Tribune", "14 KILLED"),
    (9, "CRETE, GREECE", "Europe", "MIGRATION", "OFFICIAL",
     "Crete sees 2,027 migrant arrivals in one day",
     "2,027 in 24 h, most this year, minister says.",
     "Kathimerini - AA - Greek Herald", "2,027 ARRIVALS"),
    (10, "SHARIATPUR, BANGLADESH", "South Asia", "UNREST", "CONFIRMED",
     "Lockdown clashes kill 2 in Bangladesh",
     "2 dead as Awami League lockdown begins.",
     "Dhaka Tribune - TBS - ANI", "2 KILLED"),
    (11, "BOLOGNA, ITALY", "Europe", "SPORT", "OFFICIAL",
     "Italy beat Spain to win a 4th straight Davis Cup",
     "Italy 2-1 Spain, their 4th title in a row. About 22:00 UTC.",
     "ITF - Tennis Majors", "ITALY 2-1 SPAIN"),
    (12, "QUITO, ECUADOR", "Latin America", "ELECTION", "CONFIRMED",
     "Ecuador votes early for mayors; Quito mayor Munoz leads",
     "39.9% for Munoz; 79% of tallies counted. 22:00 UTC.",
     "Primicias - Vistazo - Extra", "PARTIAL COUNT"),
    (13, "CAPE CANAVERAL, USA", "North America", "SPACE", "OFFICIAL",
     "SpaceX launches Cygnus XL cargo ship to the ISS",
     "About 11,000 lb of cargo; due at ISS 1 Dec. 15:47 UTC.",
     "NASA - SpaceX - Space.com", "LAUNCHED 15:47 UTC"),
]

BRIEFS = [
    (14, "Kyiv: 101 of 140 Russian drones downed", "Air Force"),
    (15, "Ukraine: Russian strikes kill at least 3", "AP"),
    (16, "Moscow: says it downed 1,017 drones - CLAIM", "MoD"),
    (17, "Russia: drones hit a rubber factory", "Kyiv Independent"),
    (18, "Albania: second day of street clashes", "Euronews"),
    (19, "Moldova: Gagauzia elects a governor", "Moldova 1"),
    (20, "Vatican: Pope Leo XIV opens Advent", "Vatican News"),
    (21, "Football: Arsenal 2-2 Man City", "Premier League"),
    (22, "Rugby: France beat South Africa 40-34", "AP"),
    (23, "MotoGP: Fernandez wins in Valencia", "MotoGP"),
    (24, "Chess: Sindarov leads Gukesh 3-2 in Geneva", "FIDE"),
    (25, "Israel: Netanyahu-Eisenkot talks fail", "Reuters"),
    (26, "Riyadh: says it downed 3 missiles - CLAIM", "Coalition"),
    (27, "Pakistan: to send troops to Saudi Arabia", "AP"),
    (28, "Gulf: US says it hit Iran mine boat - CLAIM", "CENTCOM"),
    (29, "Iran: says US drone hit a fishing boat - CLAIM", "Xinhua"),
    (30, "Jordan: church attack toll rises to 10", "Petra"),
    (31, "OPEC+: puts off 2027 quotas until June", "OPEC"),
    (32, "Formula 1: Antonelli wins Qatar Grand Prix", "F1"),
    (33, "Kazakhstan: council elections, 58.6% turnout", "CEC"),
    (34, "Libya: recalls its ambassador to Ukraine", "AA"),
    (35, "Algeria: FLN leads local election results", "ANIE"),
    (36, "DR Congo: Ebola deaths pass 6,000", "AFP"),
    (37, "Karachi: building collapse toll rises to 16", "Dawn"),
    (38, "India: highway crash kills 13 pilgrims", "Police"),
    (39, "Seoul: Kim-Xi summit not confirmed", "Korea Times"),
    (40, "China: rocket puts 4 satellites in orbit", "Xinhua"),
    (41, "Cricket: NZ lead India by 243 runs", "Cricinfo"),
    (42, "United States: storms delay over 5,000 flights", "AP"),
    (43, "Skiing: Shiffrin's 100th slalom podium", "AP"),
]

PILLS = [("Europe", 11), ("Middle East", 9), ("Eastern Europe", 5),
         ("South Asia", 4), ("Africa", 4), ("North America", 3),
         ("East Asia", 2), ("Asia-Pacific", 1), ("Latin America", 1),
         ("Central Asia", 1), ("Global", 1), ("Oceania", 1)]

UTC = [("08:00", "Zelensky ceasefire offer"), ("11:00", "Swiss polls shut"),
       ("15:47", "Cygnus launch"), ("19:00", "Spain polls shut"),
       ("21:21", "Shenzhou lands"), ("22:00", "Italy win Davis Cup")]

KPI = [("186", "seats, Spain right"), ("3", "tankers, Hormuz"),
       ("1,246", "drones claimed"), ("2,027", "arrivals, Crete"),
       ("54.3%", "Swiss yes vote"), ("6,000", "Ebola deaths")]

def scene(d, n, x, y, w, h):
    """Mini-scene band for card n, drawn inside (x,y,w,h)."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    if n == 1:  # Spain: parliament + seat semicircle
        d.rectangle([x, y + h - 16, x + w, y + h], fill=SAND)
        d.rectangle([x + 30, y + 18, x + w - 30, y + h - 14], fill=(240, 235, 220))
        for i in range(5):
            d.rectangle([x + 34 + i * 34, y + 22, x + 62 + i * 34, y + h - 14], outline=(150, 140, 120))
        d.polygon([(x + 20, y + 18), (x + w // 2, y + 2), (x + w - 20, y + 18)], fill=(200, 60, 50))
        d.pieslice([x + w // 2 - 34, y + h - 52, x + w // 2 + 34, y + h + 16], 180, 360, fill=BLUE)
        d.pieslice([x + w // 2 - 20, y + h - 38, x + w // 2 + 20, y + h + 16], 180, 360, fill=GREEN)
        d.pieslice([x + w // 2 - 8, y + h - 26, x + w // 2 + 8, y + h + 16], 180, 360, fill=RED)
        d.text((x + w - 44, y + 2), "186", font=F("bold", 13), fill=NAVY)
    elif n == 2:  # Hormuz: sea, 3 tankers, mines
        d.rectangle([x, y + h // 2, x + w, y + h], fill=(28, 80, 130))
        for i, tx in enumerate((14, 92, 168)):
            d.rectangle([x + tx, y + h // 2 - 12, x + tx + 58, y + h // 2 + 4], fill=(40, 40, 40))
            d.rectangle([x + tx + 20, y + h // 2 - 22, x + tx + 36, y + h // 2 - 12], fill=(120, 40, 40))
        for mx, my in ((60, 30), (150, 22), (210, 34)):
            d.ellipse([x + mx, y + my, x + mx + 7, y + my + 7], fill=(20, 20, 20))
        d.ellipse([x + 8, y + 4, x + 26, y + 22], fill=(255, 220, 120))
    elif n == 3:  # Kyiv: dove + dashed front line
        d.line([x + 6, y + h - 14, x + w - 6, y + h - 14], fill=RED, width=2)
        for i in range(8):
            d.line([x + 10 + i * 28, y + h - 14, x + 24 + i * 28, y + h - 14], fill=(255, 255, 255), width=3)
        d.ellipse([x + w // 2 - 26, y + 6, x + w // 2 + 26, y + 30], fill=(255, 255, 255))
        d.polygon([(x + w // 2 - 26, y + 16), (x + w // 2 - 52, y + 4), (x + w // 2 - 30, y + 28)], fill=(255, 255, 255))
        d.polygon([(x + w // 2 + 26, y + 16), (x + w // 2 + 52, y + 4), (x + w // 2 + 30, y + 28)], fill=(255, 255, 255))
        d.ellipse([x + w // 2 + 24, y + 12, x + w // 2 + 30, y + 18], fill=INK)
        d.line([x + w // 2 + 30, y + 15, x + w // 2 + 44, y + 15], fill=GREEN, width=2)
    elif n == 4:  # Shenzhou: capsule + parachute over desert
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(214, 164, 110))
        d.polygon([(x + w // 2 - 52, y + 4), (x + w // 2 + 52, y + 4), (x + w // 2 + 26, y + 22), (x + w // 2 - 26, y + 22)], fill=(220, 60, 50))
        for lx in (-30, 0, 30):
            d.line([x + w // 2 + lx, y + 22, x + w // 2 + lx // 2, y + 32], fill=(90, 90, 90), width=1)
        d.rectangle([x + w // 2 - 14, y + 32, x + w // 2 + 14, y + h - 12], fill=(200, 200, 200), outline=INK)
        d.ellipse([x + w // 2 - 5, y + 36, x + w // 2 + 5, y + 46], fill=BLUE)
    elif n == 5:  # Bern: ballot box + Swiss cross
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(120, 170, 120))
        d.rectangle([x + w // 2 - 42, y + 16, x + w // 2 + 42, y + h - 12], fill=(150, 110, 70))
        d.rectangle([x + w // 2 - 48, y + 10, x + w // 2 + 48, y + 18], fill=(120, 85, 50))
        d.rectangle([x + w // 2 - 8, y + 12, x + w // 2 + 8, y + 16], fill=INK)
        d.rectangle([x + 8, y + 6, x + 34, y + 32], fill=RED)
        d.rectangle([x + 18, y + 9, x + 24, y + 29], fill=(255, 255, 255))
        d.rectangle([x + 11, y + 16, x + 31, y + 22], fill=(255, 255, 255))
        d.text((x + w - 62, y + 2), "54.3%", font=F("bold", 13), fill=NAVY)
    elif n == 6:  # Jerusalem: dome + wall
        d.rectangle([x, y + h - 16, x + w, y + h], fill=(210, 190, 150))
        d.rectangle([x + 20, y + 26, x + w - 20, y + h - 14], fill=(235, 225, 200))
        d.pieslice([x + w // 2 - 26, y + 2, x + w // 2 + 26, y + 40], 180, 360, fill=GOLD)
        d.rectangle([x + w // 2 - 2, y + 0, x + w // 2 + 2, y + 8], fill=GOLD)
        for i in range(4):
            d.rectangle([x + 30 + i * 46, y + 32, x + 56 + i * 46, y + h - 14], outline=(150, 130, 100))
    elif n == 7:  # Kohlu: mountains + truck
        d.polygon([(x, y + h), (x + 60, y + 6), (x + 120, y + h)], fill=(120, 100, 80))
        d.polygon([(x + 90, y + h), (x + 170, y + 2), (x + w, y + h)], fill=(90, 75, 60))
        d.rectangle([x, y + h - 10, x + w, y + h], fill=(160, 130, 90))
        d.rectangle([x + 30, y + h - 26, x + 150, y + h - 10], fill=(60, 60, 60))
        d.rectangle([x + 120, y + h - 34, x + 150, y + h - 26], fill=(60, 60, 60))
        d.ellipse([x + 44, y + h - 10, x + 56, y + h + 2], fill=INK)
        d.ellipse([x + 128, y + h - 10, x + 140, y + h + 2], fill=INK)
    elif n == 8:  # Sudan: drone over town
        d.rectangle([x, y + h - 18, x + w, y + h], fill=(205, 170, 120))
        for bx in (16, 66, 116, 166):
            d.rectangle([x + bx, y + h - 34, x + bx + 40, y + h - 18], fill=(150, 130, 100))
        d.ellipse([x + w // 2 - 18, y + 6, x + w // 2 + 18, y + 16], fill=(60, 60, 60))
        d.line([x + w // 2 - 34, y + 11, x + w // 2 - 18, y + 11], fill=(60, 60, 60), width=2)
        d.line([x + w // 2 + 18, y + 11, x + w // 2 + 34, y + 11], fill=(60, 60, 60), width=2)
        d.ellipse([x + w // 2 - 38, y + 8, x + w // 2 - 30, y + 14], fill=(120, 120, 120))
        d.ellipse([x + w // 2 + 30, y + 8, x + w // 2 + 38, y + 14], fill=(120, 120, 120))
        d.polygon([(x + 150, y + 20), (x + 158, y + 30), (x + 142, y + 30)], fill=(255, 180, 60))
    elif n == 9:  # Crete: boat on sea
        d.rectangle([x, y + h // 2 + 4, x + w, y + h], fill=(28, 100, 150))
        d.polygon([(x + 60, y + h // 2 - 6), (x + 180, y + h // 2 - 6), (x + 168, y + h // 2 + 14), (x + 72, y + h // 2 + 14)], fill=(180, 90, 40))
        d.line([x + 120, y + 4, x + 120, y + h // 2 - 6], fill=(60, 60, 60), width=2)
        d.polygon([(x + 120, y + 6), (x + 150, y + h // 2 - 8), (x + 120, y + h // 2 - 8)], fill=(255, 255, 255))
        for px, py in ((80, 12), (96, 20), (160, 12), (176, 22), (200, 14)):
            d.ellipse([x + px, y + py, x + px + 6, y + py + 6], fill=INK)
        d.ellipse([x + 8, y + 4, x + 26, y + 22], fill=(255, 220, 120))
    elif n == 10:  # Bangladesh: street barricade
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(110, 110, 110))
        for bx in (20, 90, 160):
            d.rectangle([x + bx, y + h - 30, x + bx + 52, y + h - 12], fill=(140, 60, 50))
        d.line([x + 10, y + h - 30, x + w - 10, y + h - 30], fill=(255, 200, 60), width=3)
        for px in (40, 110, 180):
            d.ellipse([x + px, y + 8, x + px + 8, y + 16], fill=INK)
            d.rectangle([x + px - 2, y + 16, x + px + 10, y + 30], fill=(80, 80, 120))
    elif n == 11:  # Bologna: tennis court + trophy
        d.rectangle([x, y + h - 14, x + w, y + h], fill=(70, 140, 90))
        d.rectangle([x + 16, y + 10, x + w - 16, y + h - 14], fill=(90, 160, 110), outline=(255, 255, 255))
        d.line([x + w // 2, y + 10, x + w // 2, y + h - 14], fill=(255, 255, 255), width=1)
        d.line([x + 16, y + h // 2, x + w - 16, y + h // 2], fill=(255, 255, 255), width=1)
        d.ellipse([x + w - 46, y + 2, x + w - 26, y + 22], fill=(230, 220, 40), outline=INK)
        d.ellipse([x + 10, y + 4, x + 26, y + 20], fill=(230, 220, 40), outline=INK)
        d.text((x + w // 2 - 14, y + h - 13), "2-1", font=F("bold", 11), fill=(255, 255, 255))
    elif n == 12:  # Quito: ballot box + Andes
        d.polygon([(x, y + h), (x + 70, y + 8), (x + 140, y + h)], fill=(90, 120, 90))
        d.polygon([(x + 110, y + h), (x + 190, y + 2), (x + w, y + h)], fill=(70, 100, 75))
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(150, 125, 90))
        d.rectangle([x + w // 2 - 40, y + 18, x + w // 2 + 40, y + h - 10], fill=(140, 100, 60))
        d.rectangle([x + w // 2 - 8, y + 14, x + w // 2 + 8, y + 18], fill=INK)
        d.rectangle([x + 8, y + 6, x + 30, y + 26], fill=(255, 255, 255), outline=INK)
        d.line([x + 12, y + 20, x + 18, y + 14], fill=GREEN, width=2)
        d.line([x + 18, y + 14, x + 26, y + 22], fill=GREEN, width=2)
    else:  # 13 Cape Canaveral: rocket launch
        d.rectangle([x, y + h - 12, x + w, y + h], fill=(170, 150, 120))
        d.polygon([(x + w // 2 - 10, y + 4), (x + w // 2 + 10, y + 4), (x + w // 2, y + 2)], fill=RED)
        d.rectangle([x + w // 2 - 10, y + 4, x + w // 2 + 10, y + 34], fill=(240, 240, 240), outline=INK)
        d.polygon([(x + w // 2 - 10, y + 20), (x + w // 2 - 22, y + 34), (x + w // 2 - 10, y + 34)], fill=RED)
        d.polygon([(x + w // 2 + 10, y + 20), (x + w // 2 + 22, y + 34), (x + w // 2 + 10, y + 34)], fill=RED)
        d.polygon([(x + w // 2 - 8, y + 34), (x + w // 2 + 8, y + 34), (x + w // 2 + 16, y + h - 12), (x + w // 2 - 16, y + h - 12)], fill=(255, 160, 40))
        d.polygon([(x + w // 2 - 4, y + 34), (x + w // 2 + 4, y + 34), (x + w // 2 + 8, y + h - 12), (x + w // 2 - 8, y + h - 12)], fill=(255, 220, 80))
        for sx in (20, 60, 200, 220):
            d.ellipse([x + sx, y + 8, x + sx + 3, y + 11], fill=(255, 255, 255))

# ---------------------------------------------------------------- layout
CW, CH, GAP, GX, GY = 245, 132, 6, 12, 120
MAPY, MAP_H = 686, 64
RED2 = (220, 38, 38)

def pill(d, x, y, text, font, fg, bg=None, pad=6, h=14):
    tw = d.textlength(text, font=font)
    if bg is not None:
        d.rounded_rectangle([x, y, x + tw + pad * 2, y + h], radius=h // 2, fill=bg)
    d.text((x + pad, y + 2), text, font=font, fill=fg)
    return tw + pad * 2

def utility(d):
    d.rectangle([0, 0, W, 14], fill=NAVY)
    f = F("bold", 8)
    d.text((12, 3), "THE WORLD IN ONE DAY", font=f, fill=(255, 255, 255))
    mid = "43 STORIES · 12 REGIONS · 13 DRAWN SCENES"
    d.text(((W - d.textlength(mid, font=f)) / 2, 3), mid, font=f, fill=(255, 255, 255))
    r = "SUN 29 NOV 2026"
    d.text((W - 12 - d.textlength(r, font=f), 3), r, font=f, fill=(255, 255, 255))

def masthead(d):
    t = "Sunday 29 November 2026"
    f = F("serifb", 40)
    d.text(((W - d.textlength(t, font=f)) / 2, 16), t, font=f, fill=NAVY)
    deck = "Spain swings right, Iran claims 3 tankers hit Hormuz mines, Zelensky offers a front-line ceasefire"
    fd = F("serifi", 15)
    d.text(((W - d.textlength(deck, font=fd)) / 2, 58), deck, font=fd, fill=(140, 50, 40))

def utc_strip(d):
    d.rectangle([0, 78, W, 98], fill=(235, 232, 222))
    d.line([0, 78, W, 78], fill=(200, 195, 180))
    d.line([0, 98, W, 98], fill=(200, 195, 180))
    x = 12
    f = F("bold", 9)
    d.text((x, 85), "SUNDAY IN UTC", font=f, fill=NAVY)
    x += d.textlength("SUNDAY IN UTC", font=f) + 14
    ft, fl = F("bold", 9), F("sans", 9)
    for i, (tm, lab) in enumerate(UTC):
        d.text((x, 85), tm, font=ft, fill=RED2)
        x += d.textlength(tm, font=ft) + 4
        d.text((x, 85), lab, font=fl, fill=INK)
        x += d.textlength(lab, font=fl)
        if i < len(UTC) - 1:
            d.text((x, 85), "  ·  ", font=fl, fill=GREY)
            x += d.textlength("  ·  ", font=fl)

def region_pills(d):
    x = 12
    f = F("bold", 8)
    y = 101
    for name, cnt in PILLS:
        t = "%s %d" % (name, cnt)
        w = pill(d, x, y, t, f, NAVY, bg=(235, 230, 215), pad=7, h=15)
        d.rounded_rectangle([x, y, x + w, y + 15], radius=7, outline=NAVY)
        x += w + 5

def card(d, n, x, y):
    num, place, region, topic, badge, head, body, src, callout = CARDS[n - 1]
    d.rectangle([x, y, x + CW, y + CH], fill=PAPER, outline=(180, 175, 160))
    scene(d, n, x + 1, y + 1, CW - 2, 52)
    cx, cy = x + 14, y + 14
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=NAVY, outline=(255, 255, 255))
    ns = str(n)
    d.text((cx - d.textlength(ns, font=F("bold", 10)) / 2, cy - 7), ns,
           font=F("bold", 10), fill=(255, 255, 255))
    ky = y + 57
    kicker = "%s · %s · %s" % (place, region, topic)
    pills = []
    if n == 1:
        pills.append(("LEAD", GOLD))
    pills.append((badge, BADGE_COL[badge]))
    pf = F("bold", 8)
    pw = sum(d.textlength(t, font=pf) + 12 for t, _ in pills) + 4 * (len(pills) - 1)
    kf = F("bold", 9)
    while d.textlength(kicker, font=kf) + pw + 6 > CW - 12 and kf.size > 7:
        kf = F("bold", kf.size - 1)
    if d.textlength(kicker, font=kf) + pw + 6 > CW - 12:
        kicker = "%s · %s" % (place, topic)
    d.text((x + 6, ky), kicker, font=kf, fill=NAVY)
    px = x + CW - 6
    for t, c in reversed(pills):
        tw = d.textlength(t, font=pf)
        px -= tw + 12
        d.rounded_rectangle([px, ky - 1, px + tw + 12, ky + 13], radius=6, fill=c)
        d.text((px + 6, ky + 1), t, font=pf, fill=(255, 255, 255))
        px -= 4
    hy = y + 71
    hf = F("bold", 12)
    lines = wrap(d, head, hf, CW - 12)
    while len(lines) > 2 and hf.size > 9:
        hf = F("bold", hf.size - 1)
        lines = wrap(d, head, hf, CW - 12)
    for i, ln in enumerate(lines[:2]):
        d.text((x + 6, hy + i * 14), ln, font=hf, fill=INK)
    by = hy + len(lines[:2]) * 14 + 3
    bf = F("sans", 9)
    blines = wrap(d, body, bf, CW - 12)
    while len(blines) > 2 and bf.size > 8:
        bf = F("sans", bf.size - 1)
        blines = wrap(d, body, bf, CW - 12)
    for i, ln in enumerate(blines[:2]):
        d.text((x + 6, by + i * 11), ln, font=bf, fill=(50, 50, 50))
    sy = by + len(blines[:2]) * 11 + 2
    if sy > y + CH - 11:
        sy = y + CH - 11
    sf = F("sans", 8)
    d.text((x + 6, sy), src, font=sf, fill=GREY)
    cf = F("bold", 8)
    cw = d.textlength(callout, font=cf)
    d.text((x + CW - 6 - cw, sy), callout, font=cf, fill=NAVY)

def kpi_cell(d, x, y):
    d.rectangle([x, y, x + CW, y + CH], fill=(238, 232, 210), outline=NAVY)
    d.text((x + 6, y + 5), "BY THE NUMBERS", font=F("bold", 10), fill=NAVY)
    d.line([x + 6, y + 20, x + CW - 6, y + 20], fill=NAVY, width=1)
    for i, (num, lab) in enumerate(KPI):
        cx = x + 6 + (i % 2) * 118
        cy = y + 26 + (i // 2) * 36
        d.text((cx, cy), num, font=F("bold", 15), fill=NAVY)
        d.text((cx, cy + 17), lab, font=F("sans", 8), fill=(60, 60, 60))

def grid(d):
    for i in range(13):
        r, c = divmod(i, 4)
        card(d, i + 1, GX + c * (CW + GAP), GY + r * (CH + GAP))
    kpi_cell(d, GX + 3 * (CW + GAP), GY + 3 * (CH + GAP))

def map_strip(d, y0=858):
    d.text((12, y0), "WHERE IT HAPPENED", font=F("bold", 11), fill=NAVY)
    d.text((180, y0 + 1), "pins = picture numbers", font=F("serifi", 10), fill=GREY)
    my = y0 + 16
    d.rectangle([12, my, 1012, my + MAP_H], fill=(198, 224, 236),
                outline=(150, 170, 185))
    land = (232, 214, 170)
    outl = (180, 160, 120)
    dy = my - MAPY
    polys = [
        [(28, 690), (90, 686), (150, 688), (210, 692), (235, 700), (225, 712),
         (190, 716), (150, 714), (120, 720), (80, 722), (40, 716), (24, 702)],
        [(245, 688), (268, 688), (272, 694), (250, 696)],
        [(205, 720), (240, 718), (258, 726), (250, 742), (228, 750), (210, 738),
         (198, 728)],
        [(468, 690), (520, 688), (545, 692), (540, 702), (510, 706), (478, 704),
         (462, 696)],
        [(470, 706), (540, 704), (565, 712), (560, 730), (535, 746), (500, 744),
         (478, 728), (466, 714)],
        [(548, 690), (640, 686), (760, 688), (880, 692), (905, 700), (880, 712),
         (820, 720), (740, 722), (660, 720), (600, 716), (560, 710), (548, 700)],
        [(845, 726), (915, 724), (935, 732), (920, 742), (860, 744), (842, 736)],
    ]
    for p in polys:
        d.polygon([(px, py + dy) for px, py in p], fill=land, outline=outl)
    pins = {1: (484, 702), 2: (610, 710), 3: (546, 690), 4: (738, 696),
            5: (498, 690), 6: (570, 714), 7: (650, 706), 8: (520, 730),
            9: (534, 710), 10: (702, 714), 11: (514, 700), 12: (220, 732),
            13: (138, 708)}
    for n, (px, py) in pins.items():
        py += dy
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=NAVY,
                  outline=(255, 255, 255))
        s = str(n)
        d.text((px - d.textlength(s, font=F("bold", 7)) / 2, py - 5), s,
               font=F("bold", 7), fill=(255, 255, 255))
    leg = ("1 Madrid · 2 Hormuz · 3 Kyiv · 4 Inner Mongolia · 5 Bern · "
           "6 Jerusalem · 7 Kohlu · 8 West Kordofan · 9 Crete · 10 Shariatpur · "
           "11 Bologna · 12 Quito · 13 Cape Canaveral")
    d.text((12, my + MAP_H + 4), leg, font=F("sans", 8), fill=(60, 60, 60))

def also(d, y0=670):
    d.text((12, y0), "ALSO ON SUNDAY 29 NOVEMBER", font=F("bold", 11), fill=NAVY)
    d.text((300, y0 + 1), "30 more stories, each with its source",
           font=F("serifi", 10), fill=GREY)
    d.line([12, y0 + 14, 1012, y0 + 14], fill=NAVY, width=1)
    nf, tf, sf = F("bold", 9), F("sans", 9), F("sans", 9)
    for i, (n, txt, src) in enumerate(BRIEFS):
        col, row = divmod(i, 15)
        bx = 12 + col * 510
        by = y0 + 18 + row * 11
        d.text((bx, by), str(n), font=nf, fill=NAVY)
        tx = bx + 20
        d.text((tx, by), txt, font=tf, fill=INK)
        sx = tx + d.textlength(txt, font=tf) + 3
        d.text((sx, by), "(%s)" % src, font=sf, fill=GREY)

def date_check(d):
    d.rectangle([12, 954, 1012, 982], outline=RED2, width=2)
    f = F("bold", 9)
    pillw = d.textlength("DATE CHECK", font=f) + 12
    d.rectangle([14, 956, 14 + pillw, 972], fill=RED2)
    d.text((20, 959), "DATE CHECK", font=f, fill=(255, 255, 255))
    l1 = ("Not Sunday's news — Sat 28: Taiwan local elections · Victoria votes · "
          "Kunar blast · Myanmar air strikes · LA quake · Libertadores final · "
          "Falklands ruling.")
    l2 = "Not yet happened — Mon 30: Duterte ICC trial opens."
    d.text((14 + pillw + 8, 959), l1, font=F("sans", 9), fill=INK)
    d.text((20, 971), l2, font=F("sans", 9), fill=INK)

def footer(d):
    y = 988
    x = 12
    segs = [("OFFICIAL", BLUE, True), (" — an authority's word · ", INK, False),
            ("CONFIRMED", GREEN, True), (" — 2+ outlets · ", INK, False),
            ("REPORTED", (176, 120, 20), True),
            (" — witnesses or one outlet · ", INK, False),
            ("CLAIM", RED, True), (" — one side, unverified.", INK, False)]
    for t, col, bold in segs:
        f = F("bold", 9) if bold else F("sans", 9)
        d.text((x, y), t, font=f, fill=col)
        x += d.textlength(t, font=f)
    d.text((12, 1002), "Times are UTC. 'Sun 29 Nov' = hour not reported · "
           "all scenes are drawn.", font=F("sans", 9), fill=GREY)
    r = "Equal grid · 13 cards + KPI · no hero"
    d.text((1012 - d.textlength(r, font=F("sans", 9)), 1002), r,
           font=F("sans", 9), fill=GREY)

def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    utility(d)
    masthead(d)
    utc_strip(d)
    region_pills(d)
    grid(d)
    also(d)
    map_strip(d)
    date_check(d)
    footer(d)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, optimize=True)
    print(out, os.path.getsize(out))

if __name__ == "__main__":
    main()
