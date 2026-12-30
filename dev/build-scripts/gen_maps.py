import sys, os, math, random, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

M = sys.argv[1]
OUTJSON = sys.argv[2]
G = 100
# Word template fonts (set RTWT_FONTS to override).
FD = os.path.join(os.environ.get('RTWT_FONTS', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'word-template', 'Word fonts')), '')
def F(name, size): return ImageFont.truetype(FD + name, size)
GOUDYB = 'GOUDOSB_0.TTF'; GOUDYI = 'GOUDOSI_0.TTF'; FUTURA = 'FuturaPTBook.otf'; BLACK = 'ariblk.ttf'; ABBESS = 'abbess-regular.ttf'
rng = np.random.default_rng(31)

def noise_tex(w, h, base, var=18, scale=1, blur=1.2):
    n = rng.normal(0, 1, (h // scale + 1, w // scale + 1))
    img = Image.fromarray(np.uint8(np.clip(128 + n * 40, 0, 255)), 'L').resize((w, h), Image.BILINEAR).filter(ImageFilter.GaussianBlur(blur))
    a = (np.asarray(img, dtype=np.float32) - 128) / 128.0 * var
    arr = np.stack([np.clip(base[i] + a, 0, 255) for i in range(3)], -1)
    return Image.fromarray(np.uint8(arr), 'RGB')

def big_noise(w, h, base, var=14, cells=40):
    n = rng.normal(0, 1, (cells, int(cells * w / h) + 1))
    img = Image.fromarray(np.uint8(np.clip(128 + n * 40, 0, 255)), 'L').resize((w, h), Image.BICUBIC)
    a = (np.asarray(img, dtype=np.float32) - 128) / 128.0 * var
    return Image.fromarray(np.uint8(np.stack([np.clip(base[i] + a, 0, 255) for i in range(3)], -1)), 'RGB')

def tex(w, h, base, fine=14, coarse=12):
    a = np.asarray(noise_tex(w, h, (0, 0, 0), fine, 1, 0.8), dtype=np.int16)
    b = np.asarray(big_noise(w, h, base, coarse, 30), dtype=np.int16)
    return Image.fromarray(np.uint8(np.clip(b + a, 0, 255)), 'RGB')

def paste_rect(canvas, box, texture_img):
    x0, y0, x1, y1 = [int(v) for v in box]
    canvas.paste(texture_img.crop((x0, y0, x1, y1)), (x0, y0))

def P(x, y): return (x * G, y * G)
def R(x0, y0, x1, y1): return (x0 * G, y0 * G, x1 * G, y1 * G)

walls = []
lights = []
notes = []
def wall(x0, y0, x1, y1, **kw):
    w = {'c': [x0 * G, y0 * G, x1 * G, y1 * G]}; w.update(kw); walls.append(w)
def box_walls(x0, y0, x1, y1, skip=()):
    segs = {'n': (x0, y0, x1, y0), 's': (x0, y1, x1, y1), 'w': (x0, y0, x0, y1), 'e': (x1, y0, x1, y1)}
    for k, s in segs.items():
        if k not in skip: wall(*s)
def door(x0, y0, x1, y1, locked=False):
    wall(x0, y0, x1, y1, door=1, ds=2 if locked else 0)
def window(x0, y0, x1, y1):
    wall(x0, y0, x1, y1, move=20, sight=0, light=0, sound=10)
def light(x, y, bright, dim, color, alpha=0.5, anim=None):
    l = {'x': x * G, 'y': y * G, 'bright': bright, 'dim': dim, 'color': color, 'alpha': alpha}
    if anim: l['anim'] = anim
    lights.append(l)

def label(d, xy, s, size=40, fill=(240, 235, 220), font=FUTURA, stroke=3):
    d.text(P(*xy), s, font=F(font, size), fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=(20, 15, 10))

def grid_overlay(img, alpha=40):
    d = ImageDraw.Draw(img, 'RGBA')
    for x in range(0, img.width, G): d.line([(x, 0), (x, img.height)], fill=(0, 0, 0, alpha), width=1)
    for y in range(0, img.height, G): d.line([(0, y), (img.width, y)], fill=(0, 0, 0, alpha), width=1)

def shade(img, factor):
    return Image.eval(img, lambda v: int(v * factor))

# ======================================================================
# STARLITE MOTOR COURT  (40 x 30 squares)
# ======================================================================
GW, GH = 40, 30
OFF = (6, 5, 14, 13)       # office bounds
R0 = (10.5, 5, 14, 9.5)     # Room 0 (manager's quarters) inside office NE
WING = (16, 4, 35.5, 9)     # guest wing
WALK = (14, 9, 37, 11)      # covered breezeway
ROOM_W = (35.0 - 16) / 9
POOL_C = (24.5, 17.5)

def kidney(d, cx, cy, s, fill, outline=None, width=0):
    pts = []
    for i in range(120):
        t = i / 120 * 2 * math.pi
        r = 1 + 0.18 * math.cos(2 * t) - 0.12 * math.sin(t)
        pts.append(((cx + math.cos(t) * 4.2 * r * s) * G, (cy + math.sin(t) * 2.4 * r * s) * G))
    d.polygon(pts, fill=fill, outline=outline, width=width)
    return pts

def motel(variant):
    awake = variant == 'awake'
    W, H = GW * G, GH * G
    img = tex(W, H, (92, 84, 62), 16, 14)  # field / dirt
    d = ImageDraw.Draw(img, 'RGBA')
    # corn stubble rows in fields
    for y in range(0, H, 34):
        d.line([(0, y), (W, y + 6)], fill=(70, 62, 40, 110), width=5)
    # Lot asphalt
    lot = R(5.5, 2.5, 39, 24.5)
    asp = tex(W, H, (58, 58, 60) if awake else (78, 76, 72), 12, 10)
    paste_rect(img, lot, asp)
    d = ImageDraw.Draw(img, 'RGBA')
    # cracks & weeds
    random.seed(9)
    for _ in range(140 if not awake else 60):
        x = random.uniform(6, 38); y = random.uniform(3, 24)
        pts = [(x * G, y * G)]
        for k in range(random.randint(3, 8)):
            x += random.uniform(-0.6, 0.6); y += random.uniform(-0.6, 0.6); pts.append((x * G, y * G))
        d.line(pts, fill=(30, 30, 30, 160), width=3)
        if not awake or random.random() < 0.3:
            for _k in range(random.randint(2, 8)):
                px, py = pts[-1][0] + random.uniform(-25, 25), pts[-1][1] + random.uniform(-25, 25)
                d.ellipse((px - 7, py - 7, px + 7, py + 7), fill=(90, 110, 50, 200))
    # Asphalt edge (the boundary of the motel's grounds)
    d.rectangle(lot, outline=(200, 190, 140, 160) if awake else (120, 115, 100, 120), width=6)
    # Roads
    road = tex(W, H, (45, 45, 48), 10, 8)
    paste_rect(img, R(0, 26, 40, 30), road); paste_rect(img, R(0.5, 0, 4.5, 30), road)
    d = ImageDraw.Draw(img, 'RGBA')
    for x in range(0, W, 120):
        if not (0.5 * G < x < 4.5 * G): d.line([(x, 28 * G), (x + 60, 28 * G)], fill=(210, 180, 60, 230), width=8)
    for y in range(0, 26 * G, 120): d.line([(2.5 * G, y), (2.5 * G, y + 60)], fill=(210, 180, 60, 230), width=8)
    # gravel shoulders
    grav = tex(W, H, (120, 112, 96), 22, 8)
    paste_rect(img, R(4.5, 24.5, 40, 26), grav); paste_rect(img, R(4.5, 0, 5.5, 24.5), grav)
    d = ImageDraw.Draw(img, 'RGBA')
    label(d, (20, 28.9), 'OLD STATE ROUTE 9', 46); label(d, (2.5, 13), 'COUNTY FARM RD', 34)
    d.text(P(1.2, 26.6), 'MILE 31', font=F(BLACK, 30), fill=(240, 240, 230), stroke_width=3, stroke_fill=(20, 60, 20))
    # Lane to the hill + dead orchard
    lane = tex(W, H, (110, 100, 80), 20, 8)
    paste_rect(img, R(5.6, 0, 6.6, 2.5), lane)
    d = ImageDraw.Draw(img, 'RGBA')
    label(d, (9.5, 1.2), '↑ gravel lane to the Teague house (200 yds)', 30)
    for tx, ty in [(14, 1.2), (17.5, 0.8), (21, 1.4), (24.5, 0.9), (28, 1.3), (31.5, 0.7), (35, 1.2), (38, 1.6)]:
        for k in range(7):
            a = random.uniform(0, 2 * math.pi); ln = random.uniform(0.4, 0.9)
            d.line([P(tx, ty), P(tx + math.cos(a) * ln, ty + math.sin(a) * ln)], fill=(25, 20, 18, 255), width=7)
        d.ellipse((tx * G - 14, ty * G - 14, tx * G + 14, ty * G + 14), fill=(30, 22, 18))

    # ---- Pool
    pts = kidney(d, *POOL_C, 1.04, (200, 195, 180) if awake else (170, 165, 150))  # deck coping
    kidney(d, *POOL_C, 0.9, (110, 150, 160) if awake else (95, 100, 95), outline=(60, 70, 70), width=6)
    kidney(d, POOL_C[0] + 0.6, POOL_C[1] + 0.2, 0.55, (80, 115, 125) if awake else (80, 82, 75))  # deep end shading
    d.ellipse((POOL_C[0] * G - 22, POOL_C[1] * G - 22, POOL_C[0] * G + 22, POOL_C[1] * G + 22), fill=(25, 25, 25), outline=(150, 150, 150), width=4)  # drain
    label(d, (POOL_C[0], POOL_C[1] + 0.55), 'drain', 26)
    d.rectangle(R(19.6, 16.9, 21.4, 17.5), fill=(225, 220, 200), outline=(80, 70, 60), width=3)  # diving board
    if not awake: d.text(P(20.0, 17.0), 'T+R', font=F(FUTURA, 22), fill=(200, 30, 30))
    d.line([P(28.4, 15.6), P(28.4, 16.3)], fill=(140, 140, 140), width=6); d.line([P(28.8, 15.6), P(28.8, 16.3)], fill=(140, 140, 140), width=6)
    d.ellipse(R(30.0, 14.3, 30.5, 14.8), fill=(240, 230, 170) if awake else (90, 90, 90), outline=(40, 40, 40), width=3)  # pool lamp
    if not awake:  # burnt mattress and fire ring in deep end, beer cans
        d.rectangle(R(25.2, 17.2, 27.0, 18.2), fill=(50, 40, 35), outline=(20, 15, 10), width=4)
        d.ellipse(R(23.5, 17.9, 24.3, 18.6), outline=(30, 25, 20), width=10)
        for _ in range(60):
            x = random.uniform(23, 27.5); y = random.uniform(17, 19.2)
            d.rectangle((x * G, y * G, x * G + 10, y * G + 16), fill=random.choice([(180, 180, 180), (190, 40, 40), (40, 90, 160)]))
    # deck chairs
    for cx, cy in [(19.5, 20.5), (21, 21.2), (29.5, 20.3)]:
        d.rounded_rectangle(R(cx, cy, cx + 0.5, cy + 1.2), 8, fill=(230, 230, 220) if awake else (120, 115, 105), outline=(60, 60, 60), width=3)

    # ---- Parking stalls in front of wing
    for i in range(10):
        x = 16 + i * ROOM_W
        d.line([P(x, 11.4), P(x, 13.8)], fill=(235, 235, 220, 200 if awake else 90), width=6)

    # ---- Guest wing (roofed)
    roof = tex(W, H, (96, 92, 84) if awake else (88, 82, 74), 18, 10)
    paste_rect(img, R(*WING), roof)
    d = ImageDraw.Draw(img, 'RGBA')
    for k in range(int(WING[0] * 10), int(WING[2] * 10), 3):
        d.line([(k * 10, WING[1] * G), (k * 10, WING[3] * G)], fill=(70, 66, 60, 60), width=2)
    d.rectangle(R(*WING), outline=(35, 30, 28), width=14)
    if not awake:
        for hx, hy, hr in [(20, 6, 1.0), (27.5, 5.5, 1.3), (32, 7, 0.8)]:
            d.ellipse(R(hx - hr, hy - hr * 0.6, hx + hr, hy + hr * 0.6), fill=(40, 34, 30))
    for i in range(9):
        x0 = WING[0] + i * ROOM_W
        if i: d.line([P(x0, WING[1]), P(x0, WING[3])], fill=(55, 50, 45), width=6)
        n = i + 2
        label(d, (x0 + ROOM_W / 2, 6.5), str(n), 64, (250, 230, 170) if awake else (180, 170, 150), BLACK, 4)
    # ---- Breezeway (covered walk)
    conc = tex(W, H, (150, 146, 136) if awake else (128, 124, 116), 14, 8)
    paste_rect(img, R(*WALK), conc)
    d = ImageDraw.Draw(img, 'RGBA')
    d.line([P(WALK[0], 11), P(WALK[2], 11)], fill=(40, 36, 32), width=5)
    d.line([P(18, 10.1), P(25, 10.5), P(31, 10.2)], fill=(60, 55, 50), width=4)  # the long crack
    for i in range(10):
        x = 16 + i * ROOM_W
        d.rectangle(R(x - 0.15, 10.7, x + 0.15, 11.0), fill=(170, 165, 155), outline=(60, 55, 50), width=3)
    # doors on wing
    for i in range(9):
        x0 = WING[0] + i * ROOM_W + ROOM_W * 0.3; x1 = x0 + ROOM_W * 0.4
        col = (40, 130, 128) if awake else (70, 80, 78)
        d.rectangle(R(x0, 8.85, x1, 9.15), fill=col, outline=(20, 20, 20), width=3)
        door(x0, 9, x1, 9, locked=True)
        if awake: light((x0 + x1) / 2, 9.4, 0, 2, '#ffd27a', 0.35)
        # window
        d.rectangle(R(WING[0] + i * ROOM_W + ROOM_W * 0.75, 8.9, WING[0] + i * ROOM_W + ROOM_W * 0.95, 9.1), fill=(230, 200, 120) if awake else (30, 30, 30))
    # wing walls with door gaps
    xs = [WING[0]]
    for i in range(9):
        x0 = WING[0] + i * ROOM_W + ROOM_W * 0.3; x1 = x0 + ROOM_W * 0.4
        wall(xs[-1], 9, x0, 9); xs.append(x1)
    wall(xs[-1], 9, WING[2], 9)
    wall(*[WING[0], WING[1], WING[2], WING[1]]); wall(WING[0], WING[1], WING[0], WING[3]); wall(WING[2], WING[1], WING[2], WING[3])
    # end wall past Room 10
    d.rectangle(R(35.5, 4, 36, 11), fill=(170, 165, 150), outline=(40, 35, 30), width=4)
    wall(35.5, 4, 35.5, 11); wall(36, 4, 36, 11)
    if not awake:
        d.text(P(35.0, 10.2), 'KEEP DRIVING', font=F(BLACK, 30), fill=(240, 240, 240), anchor='mm', stroke_width=2, stroke_fill=(0, 0, 0))
    d.text(P(37.6, 6.2), 'ROOM 11\nTHIS WAY →', font=F(FUTURA, 26), fill=(20, 20, 20) if not awake else (60, 60, 60), anchor='mm', align='center')
    # camp nobody struck (past Room 10)
    d.polygon([P(36.2, 9.2), P(38.6, 9.0), P(38.8, 11.4), P(36.3, 11.6)], fill=(40, 80, 160, 220), outline=(20, 40, 90))
    d.rounded_rectangle(R(36.6, 9.6, 37.4, 11.2), 20, fill=(120, 40, 40))  # sleeping bag
    d.rectangle(R(37.7, 9.7, 38.2, 10.1), fill=(80, 80, 80)); d.ellipse(R(37.8, 10.3, 38.1, 10.6), fill=(150, 140, 120))
    d.rectangle(R(36.05, 8.0, 36.35, 8.3), fill=(70, 45, 25)); d.rectangle(R(36.05, 8.4, 36.35, 8.7), fill=(70, 45, 25))  # boots
    label(d, (37.5, 12.1), "Ray's camp", 26)

    # ---- Office (interior visible)
    floor = tex(W, H, (150, 120, 85) if awake else (110, 95, 75), 12, 10)
    paste_rect(img, R(*OFF), floor)
    d = ImageDraw.Draw(img, 'RGBA')
    for yy in range(int(OFF[1] * G), int(OFF[3] * G), 30):
        d.line([(OFF[0] * G, yy), (OFF[2] * G, yy)], fill=(100, 75, 50, 70), width=2)
    # Room 0 floor (carpet)
    paste_rect(img, R(*R0), tex(W, H, (120, 60, 50) if awake else (85, 60, 55), 10, 8))
    d = ImageDraw.Draw(img, 'RGBA')
    WT = 14
    d.rectangle(R(*OFF), outline=(45, 35, 28), width=WT)
    d.line([P(R0[0], R0[1]), P(R0[0], R0[3])], fill=(45, 35, 28), width=WT)
    d.line([P(R0[0], R0[3]), P(R0[2], R0[3])], fill=(45, 35, 28), width=WT)
    # office walls & doors
    wall(OFF[0], OFF[1], OFF[2], OFF[1]); wall(OFF[0], OFF[1], OFF[0], OFF[3])
    wall(OFF[2], OFF[1], OFF[2], 6.5); window(OFF[2], 6.5, OFF[2], 8.0); wall(OFF[2], 8.0, OFF[2], OFF[3])   # Room 0 window looks east onto walkway
    wall(OFF[0], OFF[3], 9.0, OFF[3]); door(9.0, OFF[3], 10.2, OFF[3]); wall(10.2, OFF[3], 11.0, OFF[3]); window(11.0, OFF[3], 13.0, OFF[3]); wall(13.0, OFF[3], OFF[2], OFF[3])
    wall(R0[0], R0[1], R0[0], R0[3])
    wall(R0[0], R0[3], 11.6, R0[3]); door(11.6, R0[3], 12.8, R0[3], locked=True); wall(12.8, R0[3], R0[2], R0[3])
    # draw door gaps / windows
    d.rectangle(R(9.0, OFF[3] - 0.08, 10.2, OFF[3] + 0.08), fill=(160, 110, 60))
    d.rectangle(R(11.0, OFF[3] - 0.06, 13.0, OFF[3] + 0.06), fill=(200, 220, 230) if awake else (40, 40, 40))
    d.rectangle(R(OFF[2] - 0.06, 6.5, OFF[2] + 0.06, 8.0), fill=(200, 220, 230) if awake else (40, 40, 40))
    d.rectangle(R(11.6, R0[3] - 0.08, 12.8, R0[3] + 0.08), fill=(110, 70, 40))
    d.text(P(12.2, R0[3] - 0.32), '0', font=F(BLACK, 28), fill=(240, 220, 150), anchor='mm')
    # counter (front desk) running E-W in front of Room 0's door
    d.rectangle(R(9.6, 10.2, 14.0 - 0.1, 10.9), fill=(110, 70, 40), outline=(50, 30, 15), width=4)
    if awake:
        d.rectangle(R(11.0, 10.35, 11.8, 10.75), fill=(245, 240, 225), outline=(60, 50, 40), width=2)  # register
        d.ellipse(R(12.1, 10.4, 12.4, 10.7), fill=(220, 180, 70))  # bell
    # pegboard on Room 0's south wall (behind desk)
    d.rectangle(R(12.9, 9.55, 13.9, 9.85), fill=(190, 160, 110), outline=(60, 40, 20), width=3)
    for k in range(11): d.ellipse(R(12.95 + k * 0.085, 9.65, 13.0 + k * 0.085, 9.72), fill=(40, 30, 20) if k else (200, 40, 40))
    # jukebox (corner SW), postcard rack by door, brochure rack, chairs
    if awake:
        d.rounded_rectangle(R(6.3, 11.4, 7.4, 12.6), 30, fill=(200, 60, 60), outline=(250, 200, 80), width=6); light(6.85, 12.0, 0.5, 2.5, '#ff6a3d', 0.5, {'type': 'pulse', 'speed': 2, 'intensity': 3})
    else:
        d.rectangle(R(6.3, 11.4, 7.4, 12.6), outline=(80, 70, 60), width=3)
    d.ellipse(R(8.2, 12.0, 8.8, 12.6), fill=(180, 180, 190) if awake else (130, 130, 130), outline=(60, 60, 70), width=3)  # wire rack
    d.rectangle(R(6.3, 8.0, 7.0, 10.0), fill=(120, 80, 50), outline=(40, 25, 15), width=3)  # bench
    if not awake:
        for _ in range(40):
            x = random.uniform(6.3, 10.3); y = random.uniform(5.3, 12.7)
            d.rectangle((x * G, y * G, x * G + random.randint(20, 60), y * G + random.randint(20, 50)), fill=(150, 145, 135, 200))
        d.rectangle(R(13.3, 10.95, 13.7, 11.4), fill=(190, 40, 40))  # red rain jacket
        d.rectangle(R(13.2, 11.5, 13.6, 11.75), fill=(30, 30, 30))   # camera
    # office back room (west half north): desk with locked drawer, cashbox, photo
    d.rectangle(R(6.4, 5.4, 8.6, 6.3), fill=(100, 65, 35), outline=(40, 25, 15), width=4)
    label(d, (8.2, 7.2), 'OFFICE', 38)
    # Room 0 furnishings
    d.rectangle(R(10.6, 5.15, 13.9, 5.45), fill=(60, 50, 40), outline=(20, 15, 10), width=3)  # switchboard wall
    for r_ in range(2):
        for k in range(11):
            d.ellipse(R(10.75 + k * 0.29, 5.2 + r_ * 0.12, 10.83 + k * 0.29, 5.28 + r_ * 0.12), fill=(230, 190, 80) if (awake and (k + r_) % 3) else (70, 60, 40))
    d.ellipse(R(11.9, 5.6, 12.6, 6.3), fill=(40, 40, 50), outline=(20, 20, 20), width=3)  # operator chair
    d.rectangle(R(13.0, 7.0, 13.9, 9.3), fill=(230, 225, 215), outline=(80, 70, 60), width=3)  # bed
    d.rectangle(R(13.0, 7.0, 13.9, 7.4), fill=(250, 250, 245))
    d.rectangle(R(10.7, 8.6, 11.4, 9.3), fill=(80, 80, 80), outline=(30, 30, 30), width=2)  # hot plate stand
    label(d, (11.6, 7.6), 'ROOM 0', 30)
    # ice + coke machines on walkway between office and wing
    d.rectangle(R(14.25, 9.15, 15.15, 9.95), fill=(210, 215, 220) if awake else (150, 150, 150), outline=(50, 50, 55), width=4)
    d.text(P(14.7, 9.55), 'ICE', font=F(BLACK, 24), fill=(30, 90, 160), anchor='mm')
    d.rectangle(R(14.25, 10.05, 15.15, 10.75), fill=(200, 30, 30) if awake else (110, 50, 45), outline=(50, 20, 20), width=4)
    # walkway area between office and wing
    paste_rect(img, R(14, 8.3, 16, 9), conc); d = ImageDraw.Draw(img, 'RGBA')
    # housekeeping cart outside room 6
    cx6 = WING[0] + 4 * ROOM_W + 0.5
    d.rectangle(R(cx6, 9.6, cx6 + 0.9, 10.1), fill=(200, 200, 205), outline=(60, 60, 60), width=3)
    # neon sign pole & VACANCY sign + rate board + mailbox
    d.ellipse(R(11.6, 21.6, 12.4, 22.4), fill=(70, 70, 70), outline=(20, 20, 20), width=4)
    if awake:
        def star(cx, cy, s, fill):
            pts = []
            for k in range(8):
                rr = s if k % 2 == 0 else s * 0.35
                a = k * math.pi / 4 - math.pi / 2
                pts.append(((cx + math.cos(a) * rr) * G, (cy + math.sin(a) * rr) * G))
            d.polygon(pts, fill=fill)
        star(12, 21.2, 0.9, (255, 120, 90, 230))
        d.rectangle(R(10.6, 22.6, 13.4, 23.2), fill=(30, 40, 60), outline=(120, 200, 255), width=4)
        d.text(P(12, 22.9), 'VACANCY', font=F(BLACK, 30), fill=(130, 210, 255), anchor='mm')
        light(12, 22, 1.5, 9, '#ff5e5e', 0.55, {'type': 'flicker', 'speed': 3, 'intensity': 2})
        light(12, 22.9, 0.5, 3, '#7fd0ff', 0.45, {'type': 'flicker', 'speed': 5, 'intensity': 4})
        light(30.25, 14.55, 1, 5, '#ffe9a8', 0.4)
        light(9.6, 13.4, 0.5, 4, '#ffd27a', 0.45)
        light(12.0, 13.3, 0.5, 4, '#ffd27a', 0.45)
        light(12.25, 7.2, 1, 3, '#ffd9a0', 0.5)
        light(8.5, 9.0, 1.5, 4, '#ffd9a0', 0.45)
    else:
        d.text(P(12, 23.0), 'VACANCY  12-24-87', font=F(FUTURA, 30), fill=(230, 230, 230), anchor='mm', stroke_width=2, stroke_fill=(20, 20, 20))
    # roadside board (on the shoulder)
    d.rectangle(R(6.0, 24.9, 9.0, 25.3), fill=(210, 200, 170), outline=(60, 45, 30), width=4)
    for k in range(18):
        x = 6.1 + k * 0.16
        d.rectangle(R(x, 24.92, x + 0.14, 25.28), fill=random.choice([(240, 240, 230), (220, 210, 150), (200, 220, 240), (250, 200, 200)]))
    d.rectangle(R(6.1, 25.3, 6.25, 25.5), fill=(60, 40, 25)); d.rectangle(R(8.75, 25.3, 8.9, 25.5), fill=(60, 40, 25))
    label(d, (7.5, 25.8), 'roadside board', 24)
    d.rectangle(R(9.6, 24.95, 10.0, 25.25), fill=(90, 90, 95), outline=(30, 30, 30), width=3); label(d, (9.8, 25.6), 'mailbox', 22)
    label(d, (20, 24.0), '— edge of the asphalt: the motel’s grounds end here —', 28, (230, 220, 170) if awake else (200, 200, 190))
    label(d, (33, 25.3), 'road shoulder (vans stage here)', 24)
    # title cartouche
    t = 'THE STARLITE MOTOR COURT' if awake else 'THE RUIN AT MILE 31'
    d.rectangle(R(27.5, 26.4, 39.5, 27.6), fill=(20, 18, 30, 210), outline=(200, 160, 70), width=4)
    d.text(P(33.5, 27.0), t, font=F(GOUDYB, 54), fill=(240, 210, 120), anchor='mm')
    if not awake:
        img = Image.blend(img, Image.new('RGB', img.size, (150, 150, 140)), 0.12)
    grid_overlay(img, 28)
    return img

nm = {}
for v, fn in [('awake', 'starlite-motor-court-night.webp'), ('ruin', 'starlite-ruin-sleeper-view.webp')]:
    walls.clear(); lights.clear()
    im = motel(v)
    im.save(f'{M}/assets/maps/{fn}', 'WEBP', quality=82)
    nm[v] = {'file': fn, 'w': im.width, 'h': im.height, 'walls': list(walls), 'lights': list(lights)}
    print('map', fn, im.size, len(walls), len(lights))

# ======================================================================
# TEAGUE HOUSE (two floors side by side + cellar inset)  36 x 24
# ======================================================================
walls.clear(); lights.clear()
TW, TH = 36, 24
img = tex(TW * G, TH * G, (55, 55, 45), 16, 12)
d = ImageDraw.Draw(img, 'RGBA')
wood = tex(TW * G, TH * G, (120, 92, 62), 12, 10)
def room(x0, y0, x1, y1, floorimg=wood, name=None, walls_on=True):
    paste_rect(img, R(x0, y0, x1, y1), floorimg)
    dd = ImageDraw.Draw(img, 'RGBA')
    for yy in range(int(y0 * G), int(y1 * G), 26): dd.line([(x0 * G, yy), (x1 * G, yy)], fill=(80, 60, 40, 60), width=2)
    dd.rectangle(R(x0, y0, x1, y1), outline=(35, 28, 22), width=14)
    if name: dd.text(P((x0 + x1) / 2, y0 + 0.5), name, font=F(FUTURA, 34), fill=(240, 235, 220), anchor='mm', stroke_width=3, stroke_fill=(20, 15, 10))
# --- ground floor x1..17
d.text(P(9, 0.8), 'GROUND FLOOR', font=F(GOUDYB, 56), fill=(230, 210, 150), anchor='mm', stroke_width=3, stroke_fill=(20, 15, 10))
porch = tex(TW * G, TH * G, (100, 85, 65), 18, 8)
paste_rect(img, R(2, 18, 16, 21), porch); d = ImageDraw.Draw(img, 'RGBA')
d.text(P(9, 20.3), 'sagging porch', font=F(FUTURA, 30), fill=(230, 225, 210), anchor='mm', stroke_width=3, stroke_fill=(20, 15, 10))
room(2, 2, 16, 18)
room(2, 2, 8, 10, name='Parlor'); room(8, 2, 16, 10, name='Kitchen'); room(2, 10, 16, 18, name='Front Hall')
room(13, 10, 16, 13, name='Pantry')
d = ImageDraw.Draw(img, 'RGBA')
# staircase in hall
for k in range(10): d.rectangle(R(4 + k * 0.5, 11.5, 4.5 + k * 0.5, 13.2), fill=(140, 105, 70), outline=(60, 40, 25), width=3)
d.text(P(6.5, 13.7), 'stairs up  (3rd step: NOT UP THERE)', font=F(FUTURA, 26), fill=(240, 120, 110), anchor='mm', stroke_width=2, stroke_fill=(10, 10, 10))
# kitchen table w/ 3 cards, calendar, stove
d.rectangle(R(10, 5, 13, 7), fill=(150, 115, 75), outline=(60, 40, 20), width=4)
for k in range(3): d.rectangle(R(10.4 + k * 0.7, 5.6, 10.9 + k * 0.7, 6.4), fill=(240, 230, 200), outline=(80, 60, 40), width=2)
d.ellipse(R(12.4, 6.3, 12.7, 6.6), fill=(240, 240, 240))
d.rectangle(R(14.6, 2.3, 15.8, 3.5), fill=(60, 60, 60), outline=(20, 20, 20), width=3); d.text(P(15.2, 3.9), 'stove', font=F(FUTURA, 22), fill=(230, 230, 230), anchor='mm')
# parlor sheeted furniture
for bx in [(2.6, 3.4, 4.6, 4.6), (5.4, 6.4, 7.4, 8.0), (2.8, 7.0, 4.0, 8.4)]:
    d.rounded_rectangle(R(*bx), 25, fill=(190, 190, 180), outline=(120, 120, 110), width=3)
# back stairs to fruit cellar
d.rectangle(R(13.2, 8.3, 15.8, 9.8), fill=(90, 70, 50), outline=(40, 30, 20), width=3); d.text(P(14.5, 9.0), 'to fruit cellar ↓', font=F(FUTURA, 22), fill=(240, 235, 220), anchor='mm')
# walls/doors ground floor
box_walls(2, 2, 16, 18, skip=('s',)); wall(2, 18, 8.4, 18); door(8.4, 18, 9.6, 18); wall(9.6, 18, 16, 18)
wall(8, 2, 8, 10); wall(2, 10, 4.5, 10); door(4.5, 10, 5.7, 10); wall(5.7, 10, 10, 10); door(10, 10, 11.2, 10); wall(11.2, 10, 16, 10)
wall(13, 10, 13, 11.2); door(13, 11.2, 13, 12.2); wall(13, 12.2, 13, 13); wall(13, 13, 16, 13)
# --- upstairs x19..35
d.text(P(27, 0.8), 'UPSTAIRS', font=F(GOUDYB, 56), fill=(230, 210, 150), anchor='mm', stroke_width=3, stroke_fill=(20, 15, 10))
room(19, 2, 34, 17)
room(19, 2, 26, 9, name="Harlan's Room"); room(26, 2, 34, 9, name="Ida's Bedroom"); room(19, 9, 34, 12, name='Hall'); room(19, 12, 26, 17, name='Spare Room'); room(26, 12, 30, 17, name='Bath')
room(30, 12, 34, 17, name='Tower')
d = ImageDraw.Draw(img, 'RGBA')
# footprints
for k in range(14):
    x = 20 + k * 0.85; y = 10.4 + (0.18 if k % 2 else -0.05)
    d.ellipse(R(x, y, x + 0.18, y + 0.32), fill=(30, 25, 20, 180))
# Ida's room: rocking chair facing window (north wall), slippers, vanity, bed, lamp on sill
d.rectangle(R(29.0, 2.0, 32.0, 2.25), fill=(200, 225, 240))  # window
window(29.0, 2, 32.0, 2)
d.ellipse(R(29.9, 3.0, 31.1, 4.2), fill=(80, 55, 35), outline=(30, 20, 10), width=4)   # rocking chair
d.ellipse(R(30.1, 2.55, 30.35, 2.9), fill=(200, 160, 170)); d.ellipse(R(30.6, 2.55, 30.85, 2.9), fill=(200, 160, 170))  # slippers
d.rectangle(R(31.3, 2.3, 31.6, 2.6), fill=(220, 180, 70))  # lamp on sill
light(31.45, 2.45, 0.5, 3, '#ffdf9a', 0.5)
d.rectangle(R(26.5, 5.5, 29.0, 8.5), fill=(245, 245, 240), outline=(120, 120, 110), width=4)  # chenille bed
d.rectangle(R(32.5, 5.0, 33.8, 6.2), fill=(140, 100, 60), outline=(60, 40, 20), width=3); d.text(P(33.15, 6.6), 'vanity', font=F(FUTURA, 22), fill=(230, 230, 230), anchor='mm')
# Harlan's room: drafting table, narrow bed, plans
d.polygon([P(20, 3.5), P(22.5, 3.2), P(22.7, 5.0), P(20.2, 5.3)], fill=(200, 190, 160), outline=(80, 70, 50))
d.rectangle(R(24, 4, 25.6, 8.2), fill=(170, 160, 140), outline=(70, 60, 50), width=3)
for k in range(4): d.rectangle(R(19.3 + k * 1.4, 2.2, 20.4 + k * 1.4, 2.6), fill=(230, 230, 220))
d.text(P(22.5, 8.4), "Starlite plan, 1958 (11th unit in margin)", font=F(FUTURA, 20), fill=(230, 230, 220), anchor='mm')
# stairs up arrive in hall
for k in range(5): d.rectangle(R(19.2 + k * 0.45, 10.0, 19.6 + k * 0.45, 11.6), fill=(140, 105, 70), outline=(60, 40, 25), width=2)
# walls upstairs
box_walls(19, 2, 34, 17); wall(26, 2, 26, 9); wall(19, 9, 22, 9); door(22, 9, 23.2, 9); wall(23.2, 9, 31, 9); door(31, 9, 32.2, 9); wall(32.2, 9, 34, 9)
wall(19, 12, 22, 12); door(22, 12, 23.2, 12); wall(23.2, 12, 27.4, 12); door(27.4, 12, 28.6, 12); wall(28.6, 12, 31.4, 12); door(31.4, 12, 32.6, 12); wall(32.6, 12, 34, 12)
wall(26, 12, 26, 17); wall(30, 12, 30, 17)
# remove duplicate north wall where window is: (fine, window overlays)
# --- fruit cellar inset
room(19, 18.5, 26, 23, floorimg=tex(TW * G, TH * G, (90, 85, 75), 18, 8), name='Fruit Cellar')
d = ImageDraw.Draw(img, 'RGBA')
for k in range(6): d.rectangle(R(19.3 + k * 1.1, 19.4, 20.2 + k * 1.1, 19.8), fill=(230, 170, 80), outline=(80, 60, 30), width=2)
d.text(P(22.5, 22.3), 'fieldstone wall nearest the Node', font=F(FUTURA, 22), fill=(230, 230, 220), anchor='mm')
box_walls(19, 18.5, 26, 23)
d.text(P(30.5, 21), 'THE TEAGUE HOUSE', font=F(GOUDYB, 60), fill=(240, 210, 120), anchor='mm', stroke_width=3, stroke_fill=(20, 15, 10))
grid_overlay(img, 28)
img.save(f'{M}/assets/maps/teague-house.webp', 'WEBP', quality=82)
nm['house'] = {'file': 'teague-house.webp', 'w': img.width, 'h': img.height, 'walls': list(walls), 'lights': list(lights)}
print('map teague-house', img.size, len(walls))
json.dump(nm, open(OUTJSON, 'w'), indent=1)
