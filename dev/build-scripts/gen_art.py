import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

M = sys.argv[1]
# Word template fonts (set RTWT_FONTS to override).
FD = os.path.join(os.environ.get('RTWT_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'word-template', 'Word fonts')), '')
def F(name, size): return ImageFont.truetype(FD + name, size)
ABBESS = 'abbess-regular.ttf'; GOUDY = 'GOUDOS.TTF'; GOUDYB = 'GOUDOSB_0.TTF'; GOUDYI = 'GOUDOSI_0.TTF'
FUTURA = 'FuturaPTBook.otf'; BLACK = 'ariblk.ttf'
TEAL = (38, 140, 138); RED = (196, 48, 44); CREAM = (240, 230, 205); INK = (40, 30, 25)
random.seed(1968)

def vgrad(w, h, top, bot):
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line([(0, y), (w, y)], fill=tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return im

def glow(im, draw_fn, radius=18, strength=2):
    layer = Image.new('RGB', im.size, (0, 0, 0)); d = ImageDraw.Draw(layer); draw_fn(d)
    blur = layer.filter(ImageFilter.GaussianBlur(radius))
    out = ImageChops.add(im, blur)
    for _ in range(strength - 1): out = ImageChops.add(out, blur.point(lambda v: v // 2))
    return ImageChops.add(out, layer)

def stars(d, w, h, n=200, maxy=None, col=(255, 255, 240)):
    for _ in range(n):
        x, y = random.randint(0, w), random.randint(0, maxy or h)
        r = random.choice([1, 1, 1, 2, 2, 3])
        d.ellipse((x - r, y - r, x + r, y + r), fill=col)

def bolt(d, x, top, bottom, col, width=6, jag=40):
    pts = [(x, top)]; y = top
    while y < bottom:
        y += random.randint(30, 70); x += random.randint(-jag, jag); pts.append((x, min(y, bottom)))
    d.line(pts, fill=col, width=width, joint='curve')
    return pts

def text_center(d, xy, s, font, fill, shadow=None, anchor='mm', stroke=0, stroke_fill=None):
    if shadow: d.text((xy[0] + shadow[0], xy[1] + shadow[1]), s, font=font, fill=shadow[2], anchor=anchor)
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=stroke_fill)

# ---------------- postcard scenes (each returns RGB image W x H) ----------------
W, H = 1420, 900

def scene_thunder():
    im = vgrad(W, H, (40, 20, 70), (230, 120, 60)); d = ImageDraw.Draw(im)
    d.polygon([(0, 640), (300, 600), (650, 630), (1000, 590), (1420, 620), (1420, 900), (0, 900)], fill=(120, 70, 50))
    d.rectangle((0, 700, W, H), fill=(150, 90, 55))
    def bolts(g):
        random.seed(2)
        for x in [180, 420, 760, 1050, 1290]:
            bolt(g, x, 0, random.randint(560, 650), (235, 235, 255), 7, 45)
    im = glow(im, bolts, 22, 3); d = ImageDraw.Draw(im)
    # console TV
    d.rounded_rectangle((560, 600, 860, 820), 18, fill=(90, 55, 30), outline=(40, 25, 10), width=6)
    d.rounded_rectangle((590, 625, 790, 790), 30, fill=(140, 190, 230))
    d.ellipse((650, 650, 730, 730), fill=(60, 110, 200)); d.ellipse((665, 735, 710, 760), fill=(200, 200, 200))
    d.rectangle((600, 820, 620, 860), fill=(40, 25, 10)); d.rectangle((800, 820, 820, 860), fill=(40, 25, 10))
    for cx in (820, 840): d.ellipse((cx - 8, 680 - 8 + (cx - 820) * 3, cx + 8, 680 + 8 + (cx - 820) * 3), fill=(200, 170, 90))
    return im

def scene_falls():
    im = vgrad(W, H, (10, 10, 40), (40, 30, 90)); d = ImageDraw.Draw(im); stars(d, W, H, 250, 400)
    d.polygon([(0, 150), (420, 180), (520, 900), (0, 900)], fill=(25, 20, 35))
    d.polygon([(1420, 120), (950, 170), (880, 900), (1420, 900)], fill=(25, 20, 35))
    def falls(g):
        for i in range(60):
            x = 520 + i * 6 + random.randint(-3, 3)
            c = random.randint(180, 255)
            g.line([(x, 170), (x + random.randint(-10, 10), 700)], fill=(c, c, 200), width=4)
        g.ellipse((380, 650, 1060, 860), fill=(240, 230, 170))
    im = glow(im, falls, 30, 3); d = ImageDraw.Draw(im)
    return im

def scene_christmas():
    im = vgrad(W, H, (20, 25, 60), (70, 80, 120)); d = ImageDraw.Draw(im)
    d.rectangle((0, 700, W, H), fill=(225, 230, 240))
    xs = 0
    random.seed(4)
    while xs < W:
        bw = random.randint(140, 230); bh = random.randint(220, 420)
        col = random.choice([(70, 45, 40), (60, 60, 70), (90, 60, 45), (50, 50, 60)])
        d.rectangle((xs, 700 - bh, xs + bw, 700), fill=col)
        d.polygon([(xs - 10, 700 - bh), (xs + bw // 2, 700 - bh - 50), (xs + bw + 10, 700 - bh)], fill=(235, 240, 250))
        for wy in range(700 - bh + 40, 680, 70):
            for wx in range(xs + 20, xs + bw - 30, 50):
                d.rectangle((wx, wy, wx + 26, wy + 34), fill=(250, 210, 110))
        xs += bw + 10
    # clock tower
    d.rectangle((640, 160, 780, 700), fill=(80, 60, 55)); d.polygon([(620, 160), (710, 60), (800, 160)], fill=(60, 45, 40))
    d.ellipse((650, 190, 770, 310), fill=(250, 245, 220), outline=(30, 20, 20), width=5)
    cx, cy = 710, 250
    for ang, ln, wd in [(-90 + 359 * 0.0, 45, 6), (-90 - 6, 55, 4)]:
        pass
    d.line([(cx, cy), (cx - 5, cy - 45)], fill=(20, 20, 20), width=7)   # hour hand at ~12
    d.line([(cx, cy), (cx - 12, cy - 55)], fill=(20, 20, 20), width=4)  # minute ~58
    for _ in range(350):
        x, y = random.randint(0, W), random.randint(0, H); r = random.choice([2, 3, 4])
        d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255))
    return im

def scene_sea():
    im = Image.new('RGB', (W, H), (205, 180, 150)); d = ImageDraw.Draw(im)
    for x in range(0, W, 24): d.line([(x, 0), (x, H)], fill=(195, 168, 138), width=2)
    palettes = [((120, 200, 240), (240, 220, 160)), ((190, 200, 215), (240, 240, 245)), ((230, 150, 90), (170, 80, 50)),
                ((160, 210, 230), (90, 170, 80)), ((150, 160, 200), (120, 110, 100)), ((40, 50, 110), (20, 60, 120)),
                ((250, 200, 150), (60, 140, 190)), ((110, 130, 160), (200, 210, 220)), ((90, 180, 230), (230, 210, 150)),
                ((60, 30, 80), (230, 140, 60)), ((180, 220, 250), (30, 120, 170)), ((240, 170, 120), (90, 150, 110))]
    i = 0
    for row in range(3):
        for col in range(4):
            x0 = 80 + col * 330 + random.randint(-15, 15); y0 = 70 + row * 270 + random.randint(-10, 10)
            top, bot = palettes[i % len(palettes)]; i += 1
            win = vgrad(240, 190, top, bot); wd = ImageDraw.Draw(win)
            wd.line([(0, 110), (240, 110)], fill=tuple(max(0, c - 40) for c in bot), width=3)
            im.paste(win, (x0, y0))
            d.rectangle((x0 - 10, y0 - 10, x0 + 250, y0 + 200), outline=(250, 250, 245), width=12)
            d.line([(x0 + 120, y0), (x0 + 120, y0 + 190)], fill=(250, 250, 245), width=6)
    return im

def scene_green():
    im = vgrad(W, H, (150, 200, 200), (220, 230, 190)); d = ImageDraw.Draw(im)
    for i, (y, c) in enumerate([(380, (90, 140, 80)), (480, (60, 120, 60)), (600, (40, 95, 45)), (720, (30, 75, 35))]):
        pts = [(0, H)] + [(x, y + 40 * math.sin(x / 180 + i)) for x in range(0, W + 20, 20)] + [(W, H)]
        d.polygon(pts, fill=c)
    # house under vines
    d.rectangle((560, 420, 860, 640), fill=(130, 110, 90)); d.polygon([(540, 420), (710, 300), (880, 420)], fill=(90, 70, 60))
    random.seed(6)
    for _ in range(900):
        x = random.randint(520, 900); y = random.randint(290, 660); r = random.randint(5, 14)
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(random.randint(30, 70), random.randint(100, 160), random.randint(30, 60)))
    for _ in range(500):
        x = random.randint(0, W); y = random.randint(650, H); r = random.randint(6, 16)
        d.ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=(random.randint(20, 60), random.randint(90, 150), random.randint(20, 50)))
    return im

def scene_mirrors():
    im = Image.new('RGB', (W, H), (60, 20, 40)); d = ImageDraw.Draw(im)
    for k in range(14):
        m = k * 32
        c = (180 - k * 9, 150 - k * 8, 170 - k * 8)
        d.rectangle((m, m * 0.63, W - m, H - m * 0.63), outline=c, width=10)
    # couple back to back
    for cx, flip in [(650, -1), (770, 1)]:
        d.ellipse((cx - 30, 360, cx + 30, 420), fill=(30, 10, 20))
        d.polygon([(cx - 55, 640), (cx - 40, 430), (cx + 40, 430), (cx + 55, 640)], fill=(30, 10, 20))
    d.polygon([(560, 640), (860, 640), (900, 700), (520, 700)], fill=(200, 60, 90))
    return im

def scene_iron():
    im = vgrad(W, H, (60, 70, 90), (180, 170, 150)); d = ImageDraw.Draw(im)
    d.polygon([(100, 700), (700, 120), (1300, 700)], fill=(110, 100, 95))
    d.polygon([(560, 260), (700, 120), (840, 260), (760, 300), (700, 250), (640, 300)], fill=(240, 240, 245))
    # brass lodge
    d.rectangle((470, 500, 950, 760), fill=(185, 145, 60), outline=(110, 80, 30), width=6)
    d.polygon([(440, 500), (710, 370), (980, 500)], fill=(150, 110, 40))
    for x in range(510, 920, 90):
        d.rectangle((x, 560, x + 50, 640), fill=(200, 235, 245), outline=(110, 80, 30), width=4)
    random.seed(8)
    for _ in range(40):  # salt crystals
        x = random.randint(0, W); y = random.randint(720, H); s = random.randint(15, 45)
        d.polygon([(x, y - s), (x + s // 2, y), (x, y + s // 3), (x - s // 2, y)], fill=(235, 235, 240), outline=(200, 200, 215))
    d.rectangle((0, 760, W, H), fill=(150, 140, 125)); d.rectangle((0, 760, W, 770), fill=(120, 110, 100))
    return im

def scene_road():
    im = vgrad(W, H, (5, 10, 40), (20, 40, 110)); d = ImageDraw.Draw(im); stars(d, W, H, 500)
    d.polygon([(0, 560), (W, 520), (W, 600), (0, 640)], fill=(80, 80, 85))
    d.polygon([(0, 640), (W, 600), (W, 625), (0, 668)], fill=(150, 140, 120))  # gravel
    for x in range(0, W, 140): d.line([(x, 590 - x * 0.028), (x + 70, 590 - (x + 70) * 0.028)], fill=(230, 200, 60), width=6)
    def ghost(g):
        g.ellipse((880, 300, 960, 360), fill=(255, 250, 200)); g.ellipse((990, 300, 1070, 360), fill=(255, 250, 200))
        g.polygon([(900, 360), (1050, 360), (1090, 600), (860, 600)], fill=(60, 55, 40))
    im = glow(im, ghost, 30, 2); d = ImageDraw.Draw(im)
    # hitchhiker
    d.ellipse((640, 470, 680, 510), fill=(15, 15, 20)); d.rectangle((640, 510, 685, 600), fill=(60, 70, 40))
    d.line([(685, 530), (730, 505)], fill=(15, 15, 20), width=10); d.ellipse((722, 495, 740, 513), fill=(15, 15, 20))
    d.rounded_rectangle((590, 570, 650, 600), 10, fill=(120, 90, 50))
    return im

def scene_cards():
    im = Image.new('RGB', (W, H), (25, 20, 18)); d = ImageDraw.Draw(im)
    def lamp(g):
        g.polygon([(710, 90), (300, 820), (1120, 820)], fill=(90, 80, 40))
    im = glow(im, lamp, 60, 1); d = ImageDraw.Draw(im)
    d.ellipse((300, 560, 1120, 860), fill=(30, 110, 60), outline=(90, 60, 30), width=18)
    d.polygon([(650, 60), (770, 60), (810, 110), (610, 110)], fill=(40, 90, 50)); d.line([(710, 0), (710, 60)], fill=(80, 80, 80), width=4)
    random.seed(10)
    for i in range(7):
        x = 500 + i * 60; y = 650 + random.randint(-20, 20)
        d.rounded_rectangle((x, y, x + 55, y + 80), 6, fill=(250, 250, 245), outline=(60, 60, 60), width=2)
        d.text((x + 8, y + 6), random.choice('AKQJ1098'), fill=(180, 20, 20) if i % 2 else (20, 20, 20), font=F(BLACK, 26))
    for i in range(30):
        x = 760 + random.randint(-60, 60); y = 700 + random.randint(-40, 40)
        d.ellipse((x - 18, y - 8, x + 18, y + 8), fill=random.choice([(200, 30, 30), (30, 30, 200), (240, 240, 240)]), outline=(20, 20, 20))
    for _ in range(25):  # smoke
        x = random.randint(400, 1000); y = random.randint(150, 500); r = random.randint(40, 110)
        sm = Image.new('L', im.size, 0); ImageDraw.Draw(sm).ellipse((x - r, y - r // 2, x + r, y + r // 2), fill=35)
        sm = sm.filter(ImageFilter.GaussianBlur(25)); im = Image.composite(Image.new('RGB', im.size, (200, 200, 200)), im, sm)
    return im

def postcard(scene_img, title, room, slug, tagline):
    PW, PH = 1500, 1000
    card = Image.new('RGB', (PW, PH), (250, 246, 235)); d = ImageDraw.Draw(card)
    sc = scene_img.copy()
    # slight linen texture
    noise = Image.effect_noise((W, H), 20).convert('RGB')
    sc = Image.blend(sc, ImageChops.multiply(sc, noise.point(lambda v: 200 + v // 5)), 0.35)
    card.paste(sc, (40, 40))
    d.rectangle((40, 40, 40 + W, 40 + H), outline=(230, 220, 200), width=4)
    # title banner
    f1 = F(GOUDYI, 46); f2 = F(BLACK, 92)
    text_center(d, (PW // 2, 110), 'Greetings from', f1, (255, 250, 235), shadow=(3, 3, (30, 20, 20)))
    text_center(d, (PW // 2, 190), title.upper(), f2, (250, 210, 80), shadow=(6, 6, (120, 30, 30)), stroke=3, stroke_fill=(60, 20, 20))
    # room badge
    d.ellipse((PW - 200, PH - 230, PW - 60, PH - 90), fill=RED, outline=(255, 245, 225), width=6)
    text_center(d, (PW - 130, PH - 175), 'ROOM', F(FUTURA, 26), (255, 245, 225))
    text_center(d, (PW - 130, PH - 135), str(room), F(BLACK, 48), (255, 245, 225))
    text_center(d, (PW // 2, PH - 22), '“Somebody’s always on the road.” — Starlite Motor Court, Mile 31', F(GOUDYI, 26), (90, 70, 60))
    d.text((70, PH - 95), tagline, font=F(GOUDYI, 30), fill=(255, 250, 235), stroke_width=2, stroke_fill=(30, 20, 20))
    card.save(f'{M}/assets/postcards/{slug}.webp', 'WEBP', quality=88)

ROOMS = [
    (2, 'Thunder Flats', 'room-2-thunder-flats', scene_thunder, 'A sky full of standing lightning over a desert'),
    (3, 'Glory Falls', 'room-3-glory-falls', scene_falls, 'Sunrise at Glory Falls: a waterfall made of light'),
    (4, 'Old Christmas', 'room-4-old-christmas', scene_christmas, 'A small-town street in snow, every clock at 11:58'),
    (5, 'Everywhere-by-the-Sea', 'room-5-everywhere-by-the-sea', scene_sea, 'A beach seen through a dozen windows at once'),
    (6, 'The Green Country', 'room-6-the-green-country', scene_green, 'A valley entirely overgrown, a house under the vines'),
    (7, "Lover's Lookout", 'room-7-lovers-lookout', scene_mirrors, 'A bridal suite of mirrors facing mirrors'),
    (8, 'Iron Mountain', 'room-8-iron-mountain', scene_iron, 'A lodge made of brass, salt and glass'),
    (9, "Hitchhiker's Rest", 'room-9-hitchhikers-rest', scene_road, 'A road shoulder under stars, no ground beneath it'),
    (10, "Lucky Jack's", 'room-10-lucky-jacks', scene_cards, 'A card table, three men, a hand that never ends'),
]
for room, title, slug, fn, tag in ROOMS:
    random.seed(room)
    postcard(fn(), title, room, slug, tag)
    print('postcard', slug)

# ---------------- icon tokens ----------------
SPH = {'forces': (200, 120, 40), 'prime': (220, 190, 70), 'time': (90, 120, 180), 'corr': (60, 150, 170), 'life': (60, 150, 70),
       'mind': (150, 70, 160), 'matter': (140, 110, 80), 'spirit': (60, 70, 160), 'entropy': (110, 40, 40), 'none': (70, 70, 80)}

def icon_token(slug, label, bg, draw_icon, sub=None):
    S2 = 800
    im = Image.new('RGBA', (S2, S2), (0, 0, 0, 0))
    base = vgrad(S2, S2, tuple(min(255, c + 60) for c in bg), tuple(max(0, c - 40) for c in bg)).convert('RGBA')
    mask = Image.new('L', (S2, S2), 0); ImageDraw.Draw(mask).ellipse((24, 24, S2 - 24, S2 - 24), fill=255)
    im.paste(base, (0, 0), mask)
    d = ImageDraw.Draw(im)
    draw_icon(d, S2)
    d.ellipse((12, 12, S2 - 12, S2 - 12), outline=TEAL + (255,), width=28); d.ellipse((4, 4, S2 - 4, S2 - 4), outline=RED + (255,), width=8)
    # label ribbon
    f = F(GOUDYB, 64 if len(label) < 14 else 52)
    tw = d.textlength(label, font=f)
    d.rounded_rectangle((S2 / 2 - tw / 2 - 30, S2 - 210, S2 / 2 + tw / 2 + 30, S2 - 130), 16, fill=CREAM + (255,), outline=RED + (255,), width=5)
    d.text((S2 / 2, S2 - 170), label, font=f, fill=INK, anchor='mm')
    if sub:
        d.text((S2 / 2, 120), sub, font=F(FUTURA, 46), fill=(255, 250, 235), anchor='mm', stroke_width=3, stroke_fill=(30, 20, 20))
    im = im.resize((400, 400), Image.LANCZOS)
    im.save(f'{M}/assets/tokens/{slug}.webp', 'WEBP', quality=90)

def i_tv(d, s):
    d.rounded_rectangle((210, 230, 590, 520), 30, fill=(90, 55, 30), outline=(30, 20, 10), width=8)
    d.rounded_rectangle((240, 255, 500, 495), 40, fill=(150, 195, 235)); d.ellipse((300, 300, 440, 440), fill=(60, 110, 200))
    d.ellipse((320, 290, 420, 330), fill=(220, 220, 220))
    for y in (300, 360): d.ellipse((520, y, 560, y + 40), fill=(210, 180, 100))
def i_notes(d, s):
    for x, y in [(300, 470), (470, 420)]:
        d.ellipse((x - 50, y - 35, x + 50, y + 35), fill=(250, 245, 230)); d.rectangle((x + 38, y - 230, x + 52, y), fill=(250, 245, 230))
    d.polygon([(338, 240), (522, 190), (522, 240), (338, 290)], fill=(250, 245, 230))
def i_clock(d, s):
    d.rounded_rectangle((220, 380, 460, 560), 16, fill=(120, 80, 40), outline=(50, 30, 15), width=8); d.rectangle((300, 350, 380, 385), outline=(50, 30, 15), width=10)
    d.ellipse((400, 170, 600, 370), fill=(250, 245, 225), outline=(40, 30, 25), width=10)
    d.line([(500, 270), (490, 200)], fill=(20, 20, 20), width=12); d.line([(500, 270), (470, 190)], fill=(20, 20, 20), width=7)
def i_postcards(d, s):
    for i, c in enumerate([(240, 200, 120), (130, 190, 230), (250, 240, 220)]):
        x = 220 + i * 50; y = 230 + i * 50
        d.rectangle((x, y, x + 300, y + 200), fill=c, outline=(60, 40, 30), width=6)
    d.line([(420, 350), (420, 510)], fill=(60, 40, 30), width=4)
def i_nurse(d, s):
    d.polygon([(220, 420), (260, 250), (540, 250), (580, 420)], fill=(250, 250, 250), outline=(150, 150, 150))
    d.rectangle((370, 280, 430, 400), fill=RED); d.rectangle((340, 310, 460, 370), fill=RED)
def i_rings(d, s):
    d.ellipse((220, 240, 440, 460), outline=(240, 200, 80), width=30); d.ellipse((360, 240, 580, 460), outline=(240, 200, 80), width=30)
def i_flame(d, s):
    d.rounded_rectangle((330, 400, 470, 560), 14, fill=(240, 210, 90), outline=(120, 90, 20), width=6)
    d.polygon([(400, 160), (470, 300), (450, 390), (350, 390), (330, 300)], fill=(255, 150, 40)); d.polygon([(400, 240), (430, 330), (370, 330)], fill=(255, 240, 120))
def i_faerie(d, s):
    d.rounded_rectangle((290, 180, 510, 530), 18, fill=(30, 25, 60), outline=(220, 180, 80), width=10)
    d.text((400, 300), '0', font=F(BLACK, 120), fill=(230, 200, 100), anchor='mm'); stars(d, 0, 0, 0)
    d.text((400, 470), 'FAERIE', font=F(FUTURA, 40), fill=(230, 200, 100), anchor='mm')
def i_cards3(d, s):
    for ang, dx in [(-18, -90), (0, 0), (18, 90)]:
        c = Image.new('RGBA', (180, 260), (0, 0, 0, 0)); cd = ImageDraw.Draw(c)
        cd.rounded_rectangle((4, 4, 176, 256), 14, fill=(250, 250, 245), outline=(40, 40, 40), width=5)
        cd.text((90, 130), '♠' if dx else '7', font=F(BLACK, 90), fill=(20, 20, 20), anchor='mm')
        c = c.rotate(-ang, expand=True)
        d._image.paste(c, (400 - c.width // 2 + dx, 360 - c.height // 2), c)
def i_board(d, s):
    for r in range(3):
        for c in range(5):
            x = 230 + c * 80; y = 230 + r * 90
            d.ellipse((x, y, x + 50, y + 50), fill=(240, 200, 90) if (r + c) % 3 else (60, 50, 40), outline=(90, 60, 20), width=5)
    d.line([(255, 280), (420, 480), (575, 310)], fill=(30, 30, 30), width=10)
def i_headlights(d, s):
    d.ellipse((240, 260, 380, 400), fill=(255, 250, 200)); d.ellipse((420, 260, 560, 400), fill=(255, 250, 200))
    for k in range(6): d.arc((200 - k * 10, 200 - k * 10, 600 + k * 10, 600 + k * 10), 200, 340, fill=(200, 190, 160), width=6)
def i_chair(d, s):
    d.rectangle((420, 190, 580, 380), fill=(250, 220, 120), outline=(60, 40, 20), width=8)
    d.line([(500, 190), (500, 380)], fill=(60, 40, 20), width=6); d.line([(420, 285), (580, 285)], fill=(60, 40, 20), width=6)
    d.line([(260, 230), (280, 450)], fill=(20, 15, 15), width=18); d.line([(260, 450), (420, 450)], fill=(20, 15, 15), width=18)
    d.line([(380, 450), (390, 560)], fill=(20, 15, 15), width=14); d.line([(270, 450), (280, 560)], fill=(20, 15, 15), width=14)
    d.arc((210, 520, 450, 600), 180, 360, fill=(20, 15, 15), width=14)
def i_hardhat(d, s):
    d.chord((240, 230, 560, 520), 180, 360, fill=(240, 120, 30), outline=(120, 60, 10), width=8); d.rectangle((210, 370, 590, 400), fill=(240, 120, 30), outline=(120, 60, 10), width=6)
    d.ellipse((340, 430, 460, 510), outline=(250, 250, 250), width=10); d.ellipse((385, 455, 415, 485), fill=(250, 250, 250))
def i_dog(d, s):
    d.ellipse((280, 330, 520, 500), fill=(150, 100, 60)); d.ellipse((440, 230, 580, 360), fill=(150, 100, 60))
    d.polygon([(450, 250), (470, 180), (500, 250)], fill=(110, 70, 40)); d.ellipse((520, 280, 540, 300), fill=(20, 20, 20))
    for x in (300, 360, 440, 490): d.rectangle((x, 470, x + 25, 560), fill=(150, 100, 60))
def i_book(d, s):
    d.polygon([(220, 260), (400, 300), (400, 540), (220, 500)], fill=(250, 245, 225), outline=(80, 60, 40)); d.polygon([(580, 260), (400, 300), (400, 540), (580, 500)], fill=(245, 238, 215), outline=(80, 60, 40))
    for k in range(6): d.line([(245, 320 + k * 30), (380, 350 + k * 30)], fill=(120, 110, 150), width=4)

TOKENS = [
    ('walter-pruitt', 'Walter Pruitt', SPH['forces'], i_tv, 'ROOM 2'),
    ('agnes-lyle', 'Agnes Lyle', SPH['prime'], i_notes, 'ROOM 3'),
    ('e-marsh', 'E. Marsh', SPH['time'], i_clock, 'ROOM 4'),
    ('lorraine-bell', 'Lorraine Bell', SPH['corr'], i_postcards, 'ROOM 5'),
    ('ruth-calloway', 'Ruth Calloway', SPH['life'], i_nurse, 'ROOM 6'),
    ('gene-patty-doyle', 'The Doyles', SPH['mind'], i_rings, 'ROOM 7'),
    ('hollis-webb', 'Hollis Webb', SPH['matter'], i_flame, 'ROOM 8'),
    ('danny-rourke', 'Danny Rourke', SPH['spirit'], i_faerie, 'ROOM 9'),
    ('midwest-salesmen', 'The Salesmen', SPH['entropy'], i_cards3, 'ROOM 10'),
    ('harlan-at-the-board', 'Harlan Teague', (90, 60, 30), i_board, 'ROOM 0'),
    ('road-spirit', 'Road Spirit', (20, 30, 80), i_headlights, 'PENUMBRA'),
    ('the-lodger', 'The Lodger', (40, 35, 30), i_chair, 'ROOM 11?'),
    ('nwo-sweeper', 'Sweeper', (60, 60, 70), i_hardhat, 'N.W.O.'),
    ('biscuit', 'Biscuit', (80, 110, 60), i_dog, None),
    ('della-teague', 'Della Teague', (70, 60, 90), i_book, '1987'),
]
for t in TOKENS:
    icon_token(*t); print('token', t[0])

# pregen tokens from tarot art
def tarot_token(src, slug, center, zoom=0.5):
    im = Image.open(f'{M}/assets/art/{src}').convert('RGB'); w, h = im.size; s = int(min(w, h) * zoom * 1.6)
    cx, cy = int(w * center[0]), int(h * center[1])
    c = im.crop((cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2)).resize((400, 400), Image.LANCZOS)
    mask = Image.new('L', (400, 400), 0); ImageDraw.Draw(mask).ellipse((14, 14, 386, 386), fill=255)
    out = Image.new('RGBA', (400, 400), (0, 0, 0, 0)); out.paste(c, (0, 0), mask)
    d = ImageDraw.Draw(out); d.ellipse((6, 6, 394, 394), outline=(200, 160, 70, 255), width=14); d.ellipse((2, 2, 398, 398), outline=RED + (255,), width=4)
    out.save(f'{M}/assets/tokens/{slug}.webp', 'WEBP', quality=90)
tarot_token('tarot-ix-hermit.webp', 'pregen-hermit', (0.45, 0.35), 0.5)
tarot_token('tarot-xviii-luna.webp', 'pregen-luna', (0.5, 0.25), 0.45)
tarot_token('tarot-vii-chariot.webp', 'pregen-chariot', (0.5, 0.62), 0.5)
tarot_token('tarot-xvi-tower.webp', 'pregen-tower', (0.5, 0.45), 0.5)
print('done')
