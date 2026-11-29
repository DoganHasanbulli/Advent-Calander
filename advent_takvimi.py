"""
PIKSEL KALP KUTU  -  pygame
---------------------------
Hic gorsel dosyasi yok, her sey kodla cizilen renkli piksellerden olusur.

 * Kirmizi kalp kutu: iki kapagi saga ve sola acilir.
 * Icinde birlesince kalp olan 3 kutu var (mavi, mor, yesil).
 * Bir kutuya tiklayinca kutu asagida kalir, ustunde mavi cerceveli bir
   ekran acilir ve sahne ekranin icinde oynar:
     - mavi kutu : okunaklı çok dilli "seni seviyorum" kalbi
     - mor kutu  : zarf cizilir, daginip gule donusur
     - yesil kutu: tek kalpli kolye
Kontroller:  Sol tik = ac / sec      ESC veya sag tik = geri
"""
import math
import random
import sys
import colorsys
import pygame

W, H = 240, 210
SCALE = 4
FPS = 60

pygame.init()
screen = pygame.display.set_mode((W * SCALE, H * SCALE))
pygame.display.set_caption("Piksel Kalp Kutu")
canvas = pygame.Surface((W, H))          # ASCII'ye donusecek katman
ov = pygame.Surface((W, H), pygame.SRCALPHA)   # net kalan katman (cerceve, yildiz)
clock = pygame.time.Clock()


def _unicode_font(size, bold=False):
    """Cok dilli yazilar icin Latin / Yunan / Kiril harflerini bilen bir font bul."""
    for name in ("dejavusans", "segoeui", "arial", "notosans", "liberationsans",
                 "freesans", "roboto"):
        try:
            if pygame.font.match_font(name, bold=bold) or pygame.font.match_font(name):
                return pygame.font.SysFont(name, size, bold=bold)
        except Exception:
            continue
    return pygame.font.Font(None, size)


# ======================================================== yardimcilar
def clamp01(x):
    return max(0.0, min(1.0, x))


def lerp(a, b, t):
    return a + (b - a) * t


def lerp_col(c1, c2, t):
    return tuple(int(lerp(a, b, t)) for a, b in zip(c1, c2))


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)


def hue(h, s=0.65, v=1.0):
    r, g, b = colorsys.hsv_to_rgb(h % 1.0, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def ease_out_cubic(p):
    return 1 - (1 - p) ** 3


def ease_in_out(p):
    return p * p * (3 - 2 * p)


# ======================================================== PIKSEL RAKAM
# Kutularin ustundeki 1/2/3 kucuk 3x5 desenlerle cizilir.
DIGITS = {
    "1": ("010", "110", "010", "010", "111"),
    "2": ("111", "001", "111", "100", "111"),
    "3": ("111", "001", "111", "001", "111"),
}


def draw_seal_digit(surf, digit, cx, cy, col):
    """3x5 minik piksel rakam; muhurun tam ortasina oturur."""
    rows = DIGITS.get(str(digit))
    if rows is None:
        return
    x0, y0 = int(cx) - 1, int(cy) - 2
    for j, row in enumerate(rows):
        for i, ch in enumerate(row):
            if ch == "1":
                pygame.draw.rect(surf, col, (x0 + i, y0 + j, 1, 1))


def draw_seal(surf, cx, cy, digit, base, hover=False, done=False):
    """Fiyonk dugumunun yerine oturan, kutunun renginde cerceveli kucuk altin muhur."""
    rim = (255, 255, 240) if hover else shade(base, 0.55)
    gold = (255, 214, 112) if not done else (170, 138, 84)
    pygame.draw.circle(surf, rim, (cx, cy), 5)
    pygame.draw.circle(surf, gold, (cx, cy), 4)
    pygame.draw.rect(surf, shade(gold, 1.18), (cx - 3, cy - 2, 1, 2))     # isik vurgusu
    draw_seal_digit(surf, digit, cx, cy, shade(base, 0.32))


HEART_YOFF = 0.12


def _build_heart_rows():
    pts = []
    n = 240
    for i in range(n):
        t = 2 * math.pi * i / n
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((x / 16 * 1.14, -1 + (y + 17) / 29 * 2.25))
    vmin, vmax, nv = -1.03, 1.28, 1400
    dv = (vmax - vmin) / nv
    rows = []
    for k in range(nv):
        v = vmin + (k + 0.5) * dv
        xs = []
        for i in range(n):
            (u1, v1), (u2, v2) = pts[i], pts[(i + 1) % n]
            if v1 <= v < v2 or v2 <= v < v1:
                xs.append(u1 + (v - v1) / (v2 - v1) * (u2 - u1))
        xs.sort()
        rows.append(xs)
    return vmin, vmax, dv, rows


_VMIN, _VMAX, _DV, _HROWS = _build_heart_rows()


def heart_inside(u, v):
    """Parametrik (daha kalbimsi) kalp: ustte derin yarik, yuvarlak loblar"""
    if v < _VMIN or v >= _VMAX:
        return False
    c = 0
    for x in _HROWS[int((v - _VMIN) / _DV)]:
        if x < u:
            c += 1
        else:
            break
    return c % 2 == 1


def hcells(cx, cy, s, cell=2):
    """Kalp icindeki piksel hucreleri: (px, py, u, v)"""
    out = []
    r = int(s * 1.4)
    x0 = (cx - r) // cell * cell
    y0 = (cy - r) // cell * cell
    for py in range(y0, cy + r + 1, cell):
        for px in range(x0, cx + r + 1, cell):
            u = (px + cell / 2 - cx) / s
            v = -(py + cell / 2 - cy) / s + HEART_YOFF
            if heart_inside(u, v):
                out.append((px, py, u, v))
    return out


def is_border(cset, px, py, cell=2):
    return ((px + cell, py) not in cset or (px - cell, py) not in cset or
            (px, py + cell) not in cset or (px, py - cell) not in cset)


MINI_HEART = ["01010", "11111", "11111", "01110", "00100"]


def draw_mini_heart(surf, x, y, col, sc=1):
    for j, row in enumerate(MINI_HEART):
        for i, ch in enumerate(row):
            if ch == "1":
                pygame.draw.rect(surf, col, (int(x) + i * sc, int(y) + j * sc, sc, sc))


def sparkle(x, y, size, col=(255, 255, 255)):
    x, y = int(x), int(y)
    pygame.draw.rect(ov, col, (x, y, 1, 1))
    for k in range(1, size + 1):
        c = lerp_col(col, (200, 220, 255), k / (size + 1))
        for dx, dy in ((k, 0), (-k, 0), (0, k), (0, -k)):
            pygame.draw.rect(ov, c, (x + dx, y + dy, 1, 1))


def sample_cells(surf, step=2):
    out = []
    for y in range(0, H, step):
        for x in range(0, W, step):
            c = surf.get_at((x, y))
            if c.a > 0:
                out.append((x, y, (c.r, c.g, c.b)))
    return out


# ======================================================== arka plan
rnd = random.Random(7)
stars = [[rnd.randrange(W), rnd.randrange(H), rnd.random() * 6.28] for _ in range(55)]


PASTELS = [(255, 150, 190), (255, 200, 220), (190, 170, 255), (255, 220, 150), (160, 220, 255)]
fhearts = []
fh_timer = [0.0]


def draw_glow(cx, cy, r, col, pulse=1.0):
    for rr in range(r, 0, -5):
        k = (1 - rr / r) ** 2.2
        pygame.draw.circle(canvas, shade(col, (0.07 + 0.36 * k) * pulse), (cx, cy), rr)


def draw_background(t, dt):
    fh_timer[0] += dt
    if fh_timer[0] > 0.8 and len(fhearts) < 12:
        fh_timer[0] = 0
        fhearts.append([random.uniform(6, W - 12), H + 4, random.uniform(9, 20),
                        random.uniform(0, 6.28), 0.0, random.choice(PASTELS)])
    for h in fhearts[:]:
        h[1] -= h[2] * dt
        h[4] += dt
        if h[1] < -8:
            fhearts.remove(h)
            continue
        a = clamp01(min(h[4] * 1.2, h[1] / 40))
        if mode == "scene" and FR_OUT.inflate(10, 10).collidepoint(int(h[0]), int(h[1])):
            continue
        draw_mini_heart(ov, h[0] + math.sin(h[4] * 2 + h[3]) * 5, h[1],
                        shade(h[5], 0.3 + 0.7 * a), 1)
    for x, y, ph in stars:
        v = (math.sin(t * 2 + ph) + 1) / 2
        if v > 0.35:
            c = int(110 + 145 * v)
            pygame.draw.rect(ov, (c, c, min(255, c + 20)), (int(x), int(y), 1, 1))
            if v > 0.93:
                pygame.draw.rect(ov, (c, c, c), (int(x) - 1, int(y), 3, 1))
                pygame.draw.rect(ov, (c, c, c), (int(x), int(y) - 1, 1, 3))


particles = []


def burst(x, y, n=30, speed=60, up=0, cols=None):
    for _ in range(n):
        a = random.uniform(0, 6.283)
        v = random.uniform(speed * 0.3, speed)
        c = random.choice(cols) if cols else hue(random.random(), 0.7)
        particles.append([x, y, math.cos(a) * v, math.sin(a) * v - up,
                          random.uniform(0.6, 1.3), c])


def update_particles(dt):
    for p in particles[:]:
        p[0] += p[2] * dt
        p[1] += p[3] * dt
        p[3] += 80 * dt
        p[4] -= dt
        if p[4] <= 0:
            particles.remove(p)
            continue
        sz = 2 if p[4] > 0.45 else 1
        pygame.draw.rect(canvas, p[5], (int(p[0]), int(p[1]), sz, sz))


# ======================================================== KALP KUTU
BX, BY, BS = 120, 106, 54
box_cells = hcells(BX, BY, BS)
box_set = {(p, q) for p, q, _, _ in box_cells}
GOLD1, GOLD2 = (255, 228, 120), (232, 175, 50)
CREAM = (255, 236, 190)


def lid_color(px, py, u, v, border, ring):
    if border:
        if (px // 2 + py // 2) % 7 == 0:
            return hue(px * 0.011 + py * 0.017, 0.5, 1.0)       # mucevher
        return GOLD1 if (px + py) % 8 < 4 else GOLD2
    if ring:
        return (255, 190, 110) if (px + py) % 8 < 4 else (225, 140, 70)
    if abs(u) < 0.045:
        return CREAM if (py // 2) % 2 == 0 else (205, 170, 120)
    t = clamp01((1.1 - v) / 2.2)
    col = lerp_col((240, 55, 65), (170, 15, 40), t)
    if ((u + 0.55) / 0.2) ** 2 + ((v - 0.72) / 0.28) ** 2 < 1:
        col = shade(col, 1.2)
    if (py // 2) % 2:
        col = shade(col, 0.86)
    gx, gy = px // 2 % 9, py // 2 % 9
    if abs(gx - 4) + abs(gy - 4) <= 1:
        col = (255, 225, 130)                                      # altin elmas susu
    elif gx == 0 and gy == 0:
        col = (255, 200, 210)
    return col


lid_L, lid_R = [], []
for px, py, u, v in box_cells:
    bd = is_border(box_set, px, py)
    rg = (not bd) and is_border(box_set, px, py, 4)
    c = lid_color(px, py, u, v, bd, rg)
    (lid_L if px < BX else lid_R).append((px, py, c))
HINGE_L = min(p for p, _, _ in lid_L)
HINGE_R = max(p for p, _, _ in lid_R) + 2

inner_cells = hcells(BX, BY, BS * 0.88)
inner_set = {(p, q) for p, q, _, _ in inner_cells}


def draw_box_back(dy):
    for px, py, u, v in box_cells:
        pygame.draw.rect(canvas, GOLD2 if (px + py) % 8 < 4 else (190, 135, 40),
                         (px, py + dy, 2, 2))
    for px, py, u, v in inner_cells:
        t = clamp01((1.1 - v) / 2.2)
        col = lerp_col((95, 15, 30), (45, 6, 20), t)
        if is_border(inner_set, px, py):
            col = (35, 4, 16)
        pygame.draw.rect(canvas, col, (px, py + dy, 2, 2))


def draw_lids(f, dy):
    k = 0.55 + 0.45 * f
    for cells, h in ((lid_L, HINGE_L), (lid_R, HINGE_R)):
        for px, py, c in cells:
            x1 = h + (px - h) * f
            x2 = h + (px + 2 - h) * f
            xi = int(min(x1, x2))
            w = max(1, int(max(x1, x2) + 0.999) - xi)
            pygame.draw.rect(canvas, shade(c, k), (xi, py + dy, w, 2))


def draw_bow(dy):
    for sx in (-1, 1):
        r = pygame.Rect(BX + (2 if sx > 0 else -28), BY - 5 + dy, 26, 13)
        pygame.draw.ellipse(canvas, CREAM, r)
        pygame.draw.ellipse(canvas, (205, 165, 110), r, 2)
        pygame.draw.ellipse(canvas, (255, 255, 255), (r.x + 5, r.y + 3, 8, 3))
    for sx in (-1, 1):                                              # kurdele kuyruklari
        pygame.draw.rect(canvas, CREAM, (BX + sx * 4 - 2, BY + 6 + dy, 4, 12))
        pygame.draw.rect(canvas, (205, 165, 110), (BX + sx * 4 - 2, BY + 16 + dy, 4, 2))
    pygame.draw.circle(canvas, (255, 70, 110), (BX, BY + 2 + dy), 5)
    pygame.draw.circle(canvas, (255, 235, 245), (BX - 1, BY + 1 + dy), 2)


# ---- parcalar (icerideki 3 kutu, birlesince kalp)
PCX, PCY, PS = 120, 109, 45
pc = hcells(PCX, PCY, PS)
REG = {}
for px, py, u, v in pc:
    REG[(px, py)] = 2 if v < 0.2 else (0 if u < 0 else 1)
PIECE_COL = [(60, 135, 255), (150, 105, 255), (55, 200, 120)]
RIBBON = (255, 215, 90)
piece_surf, piece_hover, piece_done, piece_mask = [], [], [], []
LABEL_POS = []
for i in range(3):
    srf = pygame.Surface((W, H), pygame.SRCALPHA)
    mine = [(px, py, u, v) for px, py, u, v in pc if REG[(px, py)] == i]
    EDGE_SET = {(px, py) for px, py, u, v in mine
                if any(REG.get((px + dx, py + dy)) != i
                       for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))}
    mcx = sum(p for p, _, _, _ in mine) / len(mine)
    mcy = sum(q for _, q, _, _ in mine) / len(mine)
    for px, py, u, v in mine:
        edge = any(REG.get((px + dx, py + dy)) != i
                   for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)))
        base = PIECE_COL[i]
        if edge:
            col = shade(base, 0.4)
        else:
            col = shade(base, 1.2 - 0.45 * clamp01((1.1 - v) / 2.2))
            if (py // 2) % 2:
                col = shade(col, 0.85)
            gx, gy = px // 2, py // 2
            if i == 0 and gx % 6 == 3 and gy % 6 == 3:
                col = (235, 245, 255)
            elif i == 1 and (gx + gy) % 8 < 2:
                col = shade(base, 1.35)
            elif i == 2 and abs(gx % 6 - 3) + abs(gy % 6 - 3) <= 1:
                col = (255, 245, 170)
            if any((px + dx, py + dy) in EDGE_SET for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))):
                col = (255, 220, 120) if (px + py) % 8 < 4 else (230, 170, 60)
            if REG.get((px, py - 2)) == i and REG.get((px, py - 4)) != i:
                col = shade(base, 1.4)
            if abs(px + 1 - mcx) <= 2 or abs(py + 1 - mcy) <= 2:
                col = shade(RIBBON, 1.0 if (px + py) % 16 else 0.85)
        pygame.draw.rect(srf, col, (px, py, 2, 2))
    bx, by = int(mcx) - 1, int(mcy) - 1
    for lx_ in (bx - 12, bx + 1):
        pygame.draw.ellipse(srf, RIBBON, (lx_, by - 9, 12, 8))
        pygame.draw.ellipse(srf, shade(RIBBON, 0.6), (lx_, by - 9, 12, 8), 1)
        pygame.draw.rect(srf, (255, 255, 235), (lx_ + 3, by - 7, 3, 1))
    pygame.draw.circle(srf, (255, 90, 130), (bx + 1, by - 4), 3)
    pygame.draw.circle(srf, (255, 235, 245), (bx, by - 5), 1)
    LABEL_POS.append((int(mcx), int(mcy) - 5))      # fiyonk dugumu
    hv = srf.copy()
    hv.fill((50, 50, 50, 0), special_flags=pygame.BLEND_RGB_ADD)
    dn = srf.copy()
    dn.fill((60, 60, 60, 0), special_flags=pygame.BLEND_RGB_SUB)
    piece_surf.append(srf)
    piece_hover.append(hv)
    piece_done.append(dn)
    piece_mask.append(pygame.mask.from_surface(srf))

# ======================================================== EKRAN (mavi cerceve) ve kaide
FR_OUT = pygame.Rect(52, 12, 136, 128)
FR_CY = FR_OUT.centery
FR_IN = pygame.Rect(60, 19, 120, 114)
def draw_pedestal(col):
    top, hgt = 148, 44
    cx = 120
    for j in range(0, hgt, 2):
        y = top + j
        hw = int(20 + 36 * math.sin(min(1.0, j / hgt) * math.pi / 2))
        for x in range(cx - hw, cx + hw, 2):
            c = shade(col, 1.15 - 0.5 * j / hgt)
            gx, gy = x // 2, j // 2
            if (gx + gy) % 6 == 0 or (gx - gy) % 6 == 0:            # kapitone cizgiler
                c = shade(c, 1.3)
            if (gx % 6 == 3) and (gy % 6 == 0):
                c = (255, 235, 170)                                 # inci
            if j >= hgt - 4:
                c = GOLD1 if (x + j) % 8 < 4 else GOLD2             # alt kenar
            if abs(x + 1 - cx) <= 2:
                c = shade(RIBBON, 1.0 if (j // 2) % 2 else 0.85)
            pygame.draw.rect(canvas, c, (x, y, 2, 2))
    for sx in (-1, 1):
        r = pygame.Rect(cx + (1 if sx > 0 else -19), top - 8, 18, 10)
        pygame.draw.ellipse(canvas, RIBBON, r)
        pygame.draw.ellipse(canvas, shade(RIBBON, 0.6), r, 1)
        pygame.draw.rect(canvas, (255, 255, 235), (r.x + 4, r.y + 3, 4, 1))
    pygame.draw.circle(canvas, (255, 90, 130), (cx, top - 3), 3)
    pygame.draw.circle(canvas, (255, 235, 245), (cx - 1, top - 4), 1)


def frame_open_height(t):
    return int(FR_OUT.h * ease_out_cubic(clamp01(t / 0.5)))


def draw_frame_bg(t):
    h = frame_open_height(t)
    r = pygame.Rect(FR_OUT.x, FR_CY - h // 2, FR_OUT.w, h)
    pygame.draw.rect(canvas, (3, 3, 12), r)
    return r


def draw_frame_border(r):
    if r.h < 8:
        return
    pygame.draw.rect(ov, (20, 70, 200), r.inflate(4, 4), 1)
    pygame.draw.rect(ov, (35, 110, 255), r, 3)
    pygame.draw.rect(ov, (215, 228, 255), r.inflate(-8, -8), 1)
    # koselerde altin elmaslar
    for sx, sy in ((r.x, r.y), (r.right - 1, r.y), (r.x, r.bottom - 1), (r.right - 1, r.bottom - 1)):
        pts = [(sx, sy - 5), (sx + 5, sy), (sx, sy + 5), (sx - 5, sy)]
        pygame.draw.polygon(ov, GOLD1, pts)
        pygame.draw.polygon(ov, GOLD2, pts, 1)
        pygame.draw.rect(ov, (255, 255, 255), (sx - 1, sy - 1, 2, 2))
    draw_mini_heart(ov, r.centerx - 2, r.y - 7, (255, 120, 160), 1)
    # kosusan isiklar
    pts = [(x, r.y) for x in range(r.x + 8, r.right - 6, 8)]
    pts += [(r.right - 3, y) for y in range(r.y + 8, r.bottom - 6, 8)]
    pts += [(x, r.bottom - 3) for x in range(r.right - 8, r.x + 6, -8)]
    pts += [(r.x, y) for y in range(r.bottom - 8, r.y + 6, -8)]
    for n, (x, y) in enumerate(pts):
        on = (n - int(T * 12)) % 4 == 0
        pygame.draw.rect(ov, hue(T * 0.6 + n * 0.07, 0.35, 1.0) if on else (120, 170, 255),
                         (x, y, 2, 2))


# ======================================================== SAHNE 1: okunaklı çok dilli "seni seviyorum" kalbi
WH_CX, WH_CY, WH_S = 120, 76, 49

HM_IN = [(235, 40, 55), (215, 28, 62), (245, 70, 70), (200, 24, 58), (250, 95, 85)]
HM_EDGE = [(255, 140, 165), (255, 105, 140), (255, 175, 195)]
HM_GOLD = (255, 222, 120)

HC = 8  # mozaik hucre boyutu: ASCII okunabilirligi ile performans dengesi

_hr = random.Random(21)
HEART_CELLS = []
for px, py, u, v in hcells(WH_CX, WH_CY, WH_S, HC):
    HEART_CELLS.append(dict(
        x=px, y=py, u=u, v=v,
        delay=0.15 + math.hypot(u, v) * 0.38 + _hr.random() * 0.22,
        phase=_hr.random() * 6.28,
        tint=_hr.random(),
    ))
_hset = {(c["x"], c["y"]) for c in HEART_CELLS}
for c in HEART_CELLS:
    c["edge"] = is_border(_hset, c["x"], c["y"], HC)
    c["base"] = _hr.choice(HM_EDGE if c["edge"] else HM_IN)

HEART_OUTLINE = []
_n = 220
for _i in range(_n):
    _t = 2 * math.pi * _i / _n + math.pi
    _x = 16 * math.sin(_t) ** 3
    _y = 13 * math.cos(_t) - 5 * math.cos(2 * _t) - 2 * math.cos(3 * _t) - math.cos(4 * _t)
    _u = _x / 16 * 1.14
    _v = -1 + (_y + 17) / 29 * 2.25
    HEART_OUTLINE.append((int(WH_CX + _u * (WH_S + 1)) // 2 * 2,
                          int(WH_CY - (_v - HEART_YOFF) * (WH_S + 1)) // 2 * 2))

LOVE_WORDS = [
    "Seni seviyorum", "I love you", "Te amo", "Je t'aime", "Ich liebe dich",
    "Ti amo", "Te quiero", "Ik hou van je", "Jag älskar dig", "Kocham cię",
    "Te iubesc", "Szeretlek", "Mahal kita", "Σ' αγαπώ", "Я тебя люблю",
    "Eu te amo", "Rakastan sinua", "Volim te", "Aishiteru", "Saranghae",
    "Wo ai ni", "Jeg elsker deg", "Miluji tě", "Aşkım", "Canım", "Kalbim",
    "Mon amour", "Amor mio", "Liebling", "Nakupenda", "Të dua", "T'estimo",
    "Mīlu tevi", "Armastan sind", "Anh yêu em", "Ég elska þig", "Aku cinta kamu",
    "Я тебе кохаю", "Обичам те", "Ľúbim ťa", "Aš tave myliu", "Ek is lief vir jou",
    "Dooset daram", "Uhibbuki", "Jeg elsker dig", "Sevgilim",
]

# Yazi, ASCII katmanina degil dogrudan ekran cozunurlugunde (keskin) cizilir.
LC_X, LC_Y = FR_IN.x * SCALE, FR_IN.y * SCALE
LC_W, LC_H = FR_IN.w * SCALE, FR_IN.h * SCALE
LC_ST = 2


def _love_inside(x, y):
    u = ((LC_X + x) / SCALE - WH_CX) / WH_S
    v = -((LC_Y + y) / SCALE - WH_CY) / WH_S + HEART_YOFF
    return heart_inside(u, v)


def _love_runs(ys, margin):
    """Verilen satir bandinin kalbin icinde kaldigi yatay araliklar."""
    runs, start = [], None
    for x in range(0, LC_W + LC_ST, LC_ST):
        ok = x < LC_W and all(_love_inside(x, y) for y in ys)
        if ok and start is None:
            start = x
        elif not ok and start is not None:
            a, b = start + margin, x - margin
            if b - a > 0:
                runs.append((a, b))
            start = None
    return runs


def _build_love_cloud():
    """Kalp seklinde, her satirda TAM kelimeler olan okunakli cok dilli yazi."""
    surf = pygame.Surface((LC_W, LC_H), pygame.SRCALPHA)
    st = LC_ST
    inside = set()
    for y in range(0, LC_H, st):
        for x in range(0, LC_W, st):
            if _love_inside(x, y):
                inside.add((x, y))
    ymin = min(y for _, y in inside)
    ymax = max(y for _, y in inside)

    def missing(x, y, d):
        return any((x + dx, y + dy) not in inside
                   for dx, dy in ((d, 0), (-d, 0), (0, d), (0, -d)))

    for x, y in inside:
        if missing(x, y, st) or missing(x, y, 2 * st):
            col = (255, 214, 120, 255)                       # altin cerceve
        elif missing(x, y, 3 * st) or missing(x, y, 4 * st):
            col = (255, 120, 152, 255)                       # pembe ic halka
        else:
            r, g, b = lerp_col((208, 30, 68), (116, 6, 40), (y - ymin) / (ymax - ymin))
            col = (r, g, b, 238)
        pygame.draw.rect(surf, col, (x, y, st, st))

    font = _unicode_font(22, True)
    lh, margin, hgap = 27, 18, 26
    rr = random.Random(11)
    avail = []
    colors = ((255, 246, 238), (255, 212, 226), (255, 232, 170))
    ci = 0
    y = ymin + 10
    while y + lh <= ymax - 6:
        ys = (y + 3, y + lh // 2, y + lh - 4)
        for a, b in _love_runs(ys, margin):
            width = b - a
            if width < 70:
                continue
            if len(avail) < 10:
                extra = [w for w in LOVE_WORDS if w not in avail]
                rr.shuffle(extra)
                avail += extra
            chosen, used = [], 0
            for w_ in list(avail):
                wd = font.size(w_)[0]
                need = wd + (hgap if chosen else 0)
                if used + need <= width:
                    chosen.append((w_, wd))
                    used += need
                    avail.remove(w_)
            if not chosen:
                continue
            n = len(chosen)
            tot = sum(wd for _, wd in chosen)
            gap = min((width - tot) / (n - 1), 58) if n > 1 else 0
            x = a + (width - tot - gap * (n - 1)) / 2
            for k, (w_, wd) in enumerate(chosen):
                shadow = font.render(w_, True, (86, 0, 30))
                im = font.render(w_, True, colors[ci % 3])
                ci += 1
                ty = y + (lh - im.get_height()) // 2
                surf.blit(shadow, (int(x) + 2, ty + 2))
                surf.blit(im, (int(x), ty))
                x += wd
                if k < n - 1:
                    draw_mini_heart(surf, int(x + gap / 2 - 5), y + lh // 2 - 5,
                                    (255, 150, 178), 2)
                    x += gap
        y += lh
    return surf


LOVE_CLOUD = _build_love_cloud()


def scene_heart(t, dt):
    # Once piksel kalp hucreleri toplanir, sonra yazi kalbi ustune oturur.
    for c in HEART_CELLS:
        if c["edge"]:                    # kenar hucreleri yazi kalbinin disina tasmasin
            continue
        k = clamp01((t - c["delay"]) / 0.5)
        if k <= 0:
            continue
        pygame.draw.rect(canvas, shade(c["base"], 0.30 * k),
                         (c["x"], c["y"], HC, HC))

    if t > 0.6:
        shown = int(len(HEART_OUTLINE) * clamp01((t - 0.6) / 1.3))
        for n in range(shown):
            x, y = HEART_OUTLINE[n]
            b = 0.45 + 0.55 * max(0.0, math.sin(t * 4 - n * 0.35)) ** 2
            pygame.draw.rect(ov, shade((255, 130, 170), b), (x, y, 2, 2))

    for n, (sx, sy) in enumerate(((68, 25), (167, 25), (68, 125), (167, 125))):
        if t > 2.0:
            b = (math.sin(t * 2.2 + n * 1.3) + 1) / 2
            draw_mini_heart(ov, sx, sy, shade((255, 110, 150), 0.45 + 0.55 * b), 1)


# ======================================================== SAHNE 2: zarf -> gul
def draw_bloom(surf, cx, cy, r, rot):
    PET = [(105, 8, 38), (165, 14, 52), (215, 28, 66), (250, 80, 105)]
    R = int(r * 1.2) + 2
    for py in range(-R, R + 1, 2):
        for px in range(-R, R + 1, 2):
            d = math.hypot(px, py)
            if d > r * 1.2:
                continue
            a = math.atan2(py, px)
            edge = r * (1 + 0.10 * math.sin(5 * a + rot) + 0.05 * math.sin(8 * a - rot))
            if d > edge:
                continue
            dn = d / edge
            s = (dn * 2.4 + a / (2 * math.pi) * 3) % 1.0
            col = PET[int(s * 4)]
            if dn < 0.14:
                col = PET[0]
            elif px + py < -r * 0.45 and dn > 0.3:
                col = shade(col, 1.12)
            if dn > 0.9:
                col = (85, 4, 28)
            pygame.draw.rect(surf, col, (cx + px, cy + py, 2, 2))


def draw_leaf(surf, x, y, ang, length, width):
    ca, sa = math.cos(ang), math.sin(ang)
    R = int(length) + 2
    for py in range(-R, R + 1, 2):
        for px in range(-R, R + 1, 2):
            lx = px * ca + py * sa
            ly = -px * sa + py * ca
            if 0 <= lx <= length:
                w = width * math.sin(math.pi * lx / length) ** 0.8
                if abs(ly) <= w:
                    if abs(ly) < 1.5:
                        col = (130, 215, 120)
                    elif abs(ly) > w - 1.8:
                        col = (25, 95, 45)
                    else:
                        col = (45, 160, 75) if ly < 0 else (32, 125, 58)
                    pygame.draw.rect(surf, col, (x + px, y + py, 2, 2))


def make_rose_surface():
    srf = pygame.Surface((W, H), pygame.SRCALPHA)

    def sx(y):
        return 120 + int(4 * math.sin((y - 78) * 0.05))
    for y in range(78, 132, 2):
        x = sx(y)
        pygame.draw.rect(srf, (30, 110, 50), (x - 2, y, 4, 2))
        pygame.draw.rect(srf, (70, 175, 85), (x - 2, y, 1, 2))
        pygame.draw.rect(srf, (20, 80, 38), (x + 1, y, 1, 2))
    draw_leaf(srf, sx(112), 112, math.radians(-145), 22, 6)
    draw_leaf(srf, sx(98), 98, math.radians(-35), 21, 5.5)
    for dx in (-8, 8):
        pygame.draw.ellipse(srf, (35, 135, 60), (120 + dx - 4, 56 + 15, 8, 9))
    # yan dal ve tomurcuk
    for k in range(0, 21):
        tt = k / 20
        bx_ = int(lerp(sx(118), 150, tt)) // 2 * 2
        by_ = int(lerp(118, 96, tt) - 6 * math.sin(tt * math.pi)) // 2 * 2
        pygame.draw.rect(srf, (30, 110, 50) if k % 2 else (45, 140, 65), (bx_, by_, 3, 2))
    pygame.draw.ellipse(srf, (35, 135, 60), (146, 92, 12, 8))
    draw_bloom(srf, 152, 86, 8, 0.7)
    draw_bloom(srf, 120, 56, 21, 0)
    return srf


def make_envelope_surface():
    srf = pygame.Surface((W, H), pygame.SRCALPHA)
    x0, y0, w, h = 78, 50, 84, 56
    cx, cy = x0 + w // 2, y0 + h // 2
    dark = (170, 100, 50)
    pygame.draw.rect(srf, (240, 200, 135), (x0, y0, w, h))
    pygame.draw.polygon(srf, (222, 170, 105), [(x0, y0 + h), (cx, cy), (x0 + w, y0 + h)])
    pygame.draw.lines(srf, dark, False, [(x0, y0 + h - 1), (cx, cy), (x0 + w, y0 + h - 1)], 2)
    pygame.draw.polygon(srf, (255, 228, 170), [(x0, y0), (x0 + w, y0), (cx, cy)])
    pygame.draw.polygon(srf, dark, [(x0, y0), (x0 + w, y0), (cx, cy)], 2)
    # havayolu cercevesi (kirmizi-mavi seritler)
    for k, x in enumerate(range(x0, x0 + w, 6)):
        c = (225, 50, 70) if k % 2 == 0 else (60, 110, 230)
        pygame.draw.rect(srf, c, (x, y0, min(6, x0 + w - x), 3))
        pygame.draw.rect(srf, c, (x, y0 + h - 3, min(6, x0 + w - x), 3))
    for k, y in enumerate(range(y0, y0 + h, 6)):
        c = (225, 50, 70) if k % 2 == 0 else (60, 110, 230)
        pygame.draw.rect(srf, c, (x0, y, 3, min(6, y0 + h - y)))
        pygame.draw.rect(srf, c, (x0 + w - 3, y, 3, min(6, y0 + h - y)))
    # ic cerceve, pul ve adres cizgileri (ASCII'de zarf daha net okunsun)
    pygame.draw.rect(srf, (150, 90, 45), (x0 + 3, y0 + 3, w - 6, h - 6), 1)
    stamp = pygame.Rect(x0 + w - 24, y0 + 7, 15, 13)
    pygame.draw.rect(srf, (255, 248, 235), stamp)
    pygame.draw.rect(srf, (190, 55, 80), stamp, 1)
    draw_mini_heart(srf, stamp.x + 5, stamp.y + 4, (220, 50, 80), 1)
    pygame.draw.rect(srf, (170, 105, 55), (x0 + 10, y0 + h - 17, 30, 1))
    pygame.draw.rect(srf, (170, 105, 55), (x0 + 10, y0 + h - 13, 38, 1))
    # yan kalpler
    draw_mini_heart(srf, x0 + 9, cy + 4, (255, 120, 160), 2)
    draw_mini_heart(srf, x0 + w - 19, cy + 4, (255, 120, 160), 2)
    # mum muhur: tam ortada
    pygame.draw.circle(srf, (150, 20, 40), (cx, cy), 13)
    pygame.draw.circle(srf, (215, 35, 60), (cx, cy), 11)
    pygame.draw.circle(srf, (255, 200, 90), (cx, cy), 13, 2)
    draw_mini_heart(srf, cx - 7, cy - 7, (255, 235, 190), 3)
    return srf


def draw_rising_heart(t):
    """Zarftan cikan, gule eriyip giden kucuk piksel kalp."""
    # Zarf 2.0 sn'ye kadar toplaniyor; kalp ancak ondan sonra ciksin.
    if t < 2.2 or t > 3.6:
        return
    p = clamp01((t - 2.2) / 0.9)
    e = ease_out_cubic(p)
    fade = 1.0
    if t > 3.0:
        fade = 1.0 - clamp01((t - 3.0) / 0.6)
    if fade <= 0.02:
        return
    cy = int(lerp(82, 48, e))
    sc = 2 if p < 0.55 else 3
    col = lerp_col((255, 90, 130), (255, 225, 150), clamp01((p - 0.5) / 0.5))
    col = shade(col, 0.45 + 0.55 * fade)
    draw_mini_heart(ov, 120 - 5 * sc // 2, cy - 5 * sc // 2, col, sc)
    for i, (ox, oy) in enumerate(((-10, 6), (9, 3))):
        if p > 0.25 + i * 0.12 and fade > 0.3:
            draw_mini_heart(ov, 120 + ox - 2, cy + oy - 2,
                            shade((255, 150, 180), fade), 1)
    if t < 3.0:
        b = (math.sin(t * 7) + 1) / 2
        sparkle(129, cy + 5, 1 + int(b * 2))


def build_morph():
    rr = random.Random(3)
    A = sample_cells(make_envelope_surface())
    B = sample_cells(make_rose_surface())
    rr.shuffle(A)
    rr.shuffle(B)
    n = max(len(A), len(B))
    items = []
    for i in range(n):
        a = A[i % len(A)]
        b = B[i % len(B)]
        items.append(dict(sx=rr.uniform(55, 185), sy=rr.uniform(15, 135), ax=a[0], ay=a[1],
                          ac=a[2], bx=b[0], by=b[1], bc=b[2], d1=rr.uniform(0, 1.1),
                          d2=3.6 + rr.uniform(0, 0.8), h=rr.random()))
    return items


MORPH = build_morph()
petals = []
pt_timer = [0.0]


def scene_rose(t, dt):
    if t > 5.7:  # gul tam bicimlenince parlamaya basla
        draw_glow(120, 62, 46, (255, 60, 100), clamp01((t - 5.7) / 1.5) * (0.75 + 0.25 * math.sin(t * 2)))
    for it in MORPH:
        p1 = clamp01((t - it["d1"]) / 0.9)
        if p1 < 1.0:
            e1 = ease_out_cubic(p1)
            wob = 1.0 - p1
            x = lerp(it["sx"], it["ax"], e1) + math.sin(t * 6 + it["h"] * 20) * wob * 6
            y = lerp(it["sy"], it["ay"], e1) + math.cos(t * 5 + it["h"] * 20) * wob * 6
            col = lerp_col(hue(it["h"] + t * 0.3), it["ac"], e1)
        else:
            x, y, col = it["ax"], it["ay"], it["ac"]
        if t >= it["d2"]:
            p2 = clamp01((t - it["d2"]) / 1.3)
            if p2 < 1.0:
                e2 = ease_in_out(p2)
                sw = math.sin(p2 * math.pi) * 10
                x = lerp(it["ax"], it["bx"], e2) + math.sin(it["h"] * 30 + p2 * 8) * sw
                y = lerp(it["ay"], it["by"], e2) + math.cos(it["h"] * 30 + p2 * 8) * sw
                col = lerp_col(it["ac"], it["bc"], e2)
            else:
                x, y, col = it["bx"], it["by"], it["bc"]
            if t > 5.4 and it["by"] < 76:
                x += math.sin(t * 1.6) * 1.3
        elif 2.0 < t < 3.4:  # zarf yerlesince kisa bir isik gecisi
            d = abs(it["ax"] + it["ay"] - ((t - 2.0) * 90 - 20))
            if d < 8:
                col = lerp_col(col, (255, 255, 255), 0.7 * (1 - d / 8))
        pygame.draw.rect(canvas, col, (int(x), int(y), 2, 2))
    draw_rising_heart(t)
    if t > 5.8:
        for i, (dx, dy) in enumerate(((-9, 5), (6, 11), (-3, 20), (11, 27), (-12, 16))):
            b = 0.55 + 0.45 * math.sin(t * 3 + i * 1.7)
            pygame.draw.rect(ov, (200, 235, 255), (120 + dx, 56 + dy, 1, 2))
            pygame.draw.rect(ov, shade((255, 255, 255), 0.6 + 0.4 * b),
                             (120 + dx, 56 + dy, 1, 1))
    if t > 5.9:
        pt_timer[0] += dt
        if pt_timer[0] > 0.6:
            pt_timer[0] = 0
            petals.append([120 + random.uniform(-20, 20), 56 + random.uniform(0, 16),
                           random.uniform(10, 18), random.uniform(0, 6.28), 0.0])
        for sp in range(5):
            a = t * 2.5 + sp * 1.7
            if math.sin(a * 1.3) > 0.9:
                sparkle(120 + math.cos(a) * 34, 60 + math.sin(a * 1.4) * 30, 2)
    for p in petals[:]:
        p[1] += p[2] * dt
        p[4] += dt
        if p[1] > 128:
            petals.remove(p)
            continue
        x = p[0] + math.sin(p[4] * 2.2 + p[3]) * 8
        pygame.draw.rect(canvas, (215, 28, 66), (int(x), int(p[1]), 3, 2))
        pygame.draw.rect(canvas, (250, 90, 110), (int(x), int(p[1]), 1, 1))


# ======================================================== SAHNE 3: kalpli kolye
PD_CX, PD_CY, PD_S = 120, 101, 22          # pandantif merkezi ve boyu
NECK_SPARKS = ((108, 89, 0.0), (133, 86, 2.1), (104, 113, 4.0), (138, 109, 1.0),
               (120, 126, 3.2), (82, 40, 5.0), (158, 40, 2.6))


def _erode(cells):
    return {(x, y) for (x, y) in cells
            if (x + 1, y) in cells and (x - 1, y) in cells
            and (x, y + 1) in cells and (x, y - 1) in cells}


def make_necklace_surface():
    srf = pygame.Surface((W, H), pygame.SRCALPHA)
    SIL1, SIL2 = (186, 198, 220), (240, 245, 255)

    def arm(ax, ay, bx, by):
        """Sarkan ince zincir: altin/gumus halkalar, arada inciler."""
        n = 30
        for k in range(n + 1):
            tt = k / n
            xi = int(lerp(ax, bx, tt))
            yi = int(lerp(ay, by, tt) + 9 * math.sin(math.pi * tt))
            if k % 6 == 3:
                pygame.draw.rect(srf, (222, 188, 205), (xi - 1, yi - 1, 3, 3))
                pygame.draw.rect(srf, (255, 244, 248), (xi - 1, yi - 1, 2, 2))
                pygame.draw.rect(srf, (255, 255, 255), (xi - 1, yi - 1, 1, 1))
            elif k % 2 == 0:
                pygame.draw.rect(srf, GOLD2, (xi - 1, yi, 3, 2))
                pygame.draw.rect(srf, GOLD1, (xi - 1, yi, 3, 1))
            else:
                pygame.draw.rect(srf, SIL1, (xi, yi - 1, 2, 3))
                pygame.draw.rect(srf, SIL2, (xi, yi - 1, 1, 3))
    arm(64, 21, 120, 76)
    arm(176, 21, 120, 76)
    # halka ve kapak
    pygame.draw.circle(srf, GOLD2, (120, 82), 5, 2)
    pygame.draw.circle(srf, GOLD1, (120, 82), 4, 1)
    pygame.draw.rect(srf, GOLD2, (118, 86, 5, 3))
    pygame.draw.rect(srf, GOLD1, (118, 86, 5, 1))

    cells = [(px, py) for px, py, _, _ in hcells(PD_CX, PD_CY, PD_S, 1)]
    L0 = set(cells)
    L1 = _erode(L0)
    L2 = _erode(L1)
    L3 = _erode(L2)
    L4 = _erode(L3)
    L5 = _erode(L4)
    ccy = PD_CY - 1
    table = {(px, py) for (px, py) in L5
             if heart_inside((px + 0.5 - PD_CX) / (PD_S * 0.5),
                             -(py + 0.5 - ccy) / (PD_S * 0.5) + HEART_YOFF)}
    table_edge = table - _erode(table)
    for (px, py) in cells:
        dx, dy = px + 0.5 - PD_CX, py + 0.5 - ccy
        if (px, py) not in L2:                                  # altin kasa
            c = GOLD1 if (px + py) % 4 < 2 else GOLD2
            c = shade(c, 1.1 if dx + dy < 0 else 0.86)
        elif (px, py) not in L4:                                # elmas halka
            c = (255, 255, 255) if (px // 2 + py // 2) % 2 == 0 else (178, 218, 255)
        elif (px, py) not in L5:                                # ince ic kasa
            c = GOLD2
        else:                                                   # kesme yakut
            v = -(py + 0.5 - PD_CY) / PD_S + HEART_YOFF
            base = lerp_col((255, 78, 108), (118, 6, 34), clamp01((1.15 - v) / 2.2))
            a = math.atan2(-dy, dx)
            s = (a + math.pi) / (2 * math.pi) * 10
            k = int(s) % 10
            frac = s - int(s)
            light = 0.72 + 0.45 * max(0.0, math.cos(a - 2.3))
            light *= 1.08 if k % 2 == 0 else 0.92
            if (px, py) in table:
                base = lerp_col(base, (255, 150, 172), 0.28)
                light = 1.2 + 0.25 * max(0.0, math.cos(a - 2.3))
                if frac < 0.07:
                    light *= 1.12
            elif frac < 0.07:
                light *= 0.78
            if (px, py) in table_edge:
                light = 0.62
            c = shade(base, light)
        pygame.draw.rect(srf, c, (px, py, 1, 1))
    # isik vurgulari
    pygame.draw.rect(srf, (255, 255, 255), (107, 89, 3, 2))
    pygame.draw.rect(srf, (255, 255, 255), (111, 88, 1, 1))
    pygame.draw.rect(srf, (255, 205, 218), (108, 91, 1, 1))
    pygame.draw.rect(srf, (255, 236, 242), (127, 91, 2, 1))
    return srf


_neck_surf = None


def get_neck_surf():
    """Kolye bir kez cizilir, her karede ayni yuzey blit edilir."""
    global _neck_surf
    if _neck_surf is None:
        _neck_surf = make_necklace_surface()
    return _neck_surf


def scene_necklace(t, dt):
    # Arkada ASCII isik halesi, onde keskin piksel kolye; sadece hafif parilti oynar.
    draw_glow(PD_CX, PD_CY, 56, (255, 70, 110), 0.8 + 0.2 * math.sin(t * 2.0))
    ov.blit(get_neck_surf(), (0, 0))
    for sx, sy, ph in NECK_SPARKS:
        b = math.sin(t * 2.4 + ph)
        if b > 0.55:
            sparkle(sx, sy, 1 + int((b - 0.55) / 0.45 * 2))


SCENES = {0: scene_heart, 1: scene_rose, 2: scene_necklace}

# ======================================================== durum
mode = "box"            # box | open | scene
mode_t = 0.0
scene_id = None
scene_t = 0.0
opened = set()
trans = None
fade = 0.0
T = 0.0


def reset_scene_state():
    """Sahneye ozel gecici parcalari ve zamanlayicilari her giriste sifirla."""
    petals.clear()
    pt_timer[0] = 0.0


def box_dy():
    return 0   # kutu sabit


def inside_box(mp):
    u = (mp[0] - BX) / BS
    v = -(mp[1] - BY - box_dy()) / BS + HEART_YOFF
    return heart_inside(u, v)


def piece_off(i):
    return 0, 0, 1.0   # parcalar sabit, animasyon yok


def piece_at(mp):
    if mode != "open" or mode_t < 1.4:
        return None
    for i in (2, 1, 0):
        dx, dy, _ = piece_off(i)
        x, y = mp[0] - dx, mp[1] - dy
        if 0 <= x < W and 0 <= y < H and piece_mask[i].get_at((x, y)):
            return i
    return None


def start_trans(to):
    global trans
    if trans is None:
        trans = {"to": to, "phase": "out", "t": 0.0}


def apply_trans(to):
    global mode, mode_t, scene_id, scene_t
    particles.clear()
    reset_scene_state()
    if to is None:
        mode, mode_t, scene_id = "open", 3.0, None
    else:
        mode, scene_id, scene_t = "scene", to, 0.0
        opened.add(to)


def draw_box_screen(mp):
    dy = box_dy()
    draw_glow(BX, BY + 4, 80, (255, 70, 120), 0.9)
    if mode == "box":
        f = 1.0
    else:
        f = math.cos(ease_in_out(clamp01(mode_t / 1.4)) * math.pi * 0.46)
    draw_box_back(dy)
    if mode == "open":
        hov = piece_at(mp)
        # Rozetler ov katmaninda ve kapaklarin ustunde ciziliyor; kapaklar
        # yeterince acilmadan rakamlari gostermek kapakla cirismelerine yol acar.
        labels_on = mode_t >= 1.25
        for i in range(3):
            dx, pdy, p = piece_off(i)
            if p <= 0:
                continue
            srf = piece_done[i] if i in opened else piece_surf[i]
            if hov == i:
                srf = piece_hover[i]
            srf.set_alpha(int(255 * clamp01(p * 3)))
            canvas.blit(srf, (dx, pdy))
            srf.set_alpha(255)
            if labels_on:
                lx_, ly_ = LABEL_POS[i][0] + dx, LABEL_POS[i][1] + pdy
                draw_seal(ov, lx_, ly_, i + 1, PIECE_COL[i], hov == i, i in opened)
    draw_lids(f, dy)
    if f > 0.8:
        draw_bow(dy)


# ======================================================== kare
def frame(dt, mp, events):
    global T, mode, mode_t, scene_t, trans, fade
    T += dt
    mode_t += dt
    canvas.fill((0, 0, 0))
    ov.fill((0, 0, 0, 0))

    for e in events:
        if e.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE:
            if mode == "scene":
                start_trans(None)
            else:
                pygame.quit()
                sys.exit()
        if e.type == pygame.MOUSEBUTTONDOWN and trans is None:
            if mode == "scene":
                if e.button == 3:
                    start_trans(None)
            elif e.button == 1:
                if mode == "box" and inside_box(mp):
                    mode, mode_t = "open", 0.0
                elif mode == "open":
                    i = piece_at(mp)
                    if i is not None:
                        burst(mp[0], mp[1], 30, 60, 10, [PIECE_COL[i], RIBBON, (255, 255, 255)])
                        start_trans(i)

    if trans:
        trans["t"] += dt
        if trans["phase"] == "out":
            fade = clamp01(trans["t"] / 0.3)
            if trans["t"] >= 0.3:
                apply_trans(trans["to"])
                trans["phase"], trans["t"] = "in", 0.0
        else:
            fade = 1 - clamp01(trans["t"] / 0.3)
            if trans["t"] >= 0.3:
                trans, fade = None, 0.0

    draw_background(T, dt)
    if mode == "scene":
        scene_t += dt
        r = draw_frame_bg(scene_t)
        if r.h > 8:
            clip = FR_IN.clip(r.inflate(-8, -8))
            canvas.set_clip(clip)
            ov.set_clip(clip)
            SCENES[scene_id](scene_t, dt)
            canvas.set_clip(None)
            ov.set_clip(None)
        draw_frame_border(r)
        draw_pedestal(PIECE_COL[scene_id])
    else:
        draw_box_screen(mp)
    update_particles(dt)


# ======================================================== ASCII ONIZLEME
CW, CH = 6, 8
COLS, ROWS = (W * SCALE) // CW, (H * SCALE) // CH
small = pygame.Surface((COLS, ROWS))
GLYPHS = [
    None,
    ["......", "......", "......", "......", "......", "..##..", "..##..", "......"],   # .
    ["......", "......", "..##..", "..##..", "......", "..##..", "..##..", "......"],   # :
    ["......", "......", "......", "#####.", "#####.", "......", "......", "......"],   # -
    ["......", "......", "#####.", "#####.", "......", "#####.", "#####.", "......"],   # =
    ["......", "..##..", "..##..", "######", "######", "..##..", "..##..", "......"],   # +
    ["......", ".####.", "##..##", "##..##", "##..##", "##..##", ".####.", "......"],   # o
    ["......", "##.##.", "##.##.", ".##.##", ".##.##", "##.##.", "##.##.", "......"],   # %
    ["......", ".####.", "######", "######", "######", "######", ".####.", "......"],   # @
]
_glyph_cache = {}


def get_glyph(idx, col):
    key = (idx, col)
    g = _glyph_cache.get(key)
    if g is None:
        g = pygame.Surface((CW, CH), pygame.SRCALPHA)
        for y, row in enumerate(GLYPHS[idx]):
            for x, ch in enumerate(row):
                if ch == "#":
                    g.set_at((x, y), col)
        _glyph_cache[key] = g
    return g


# İçerik sadece bu aralıkta oluşuyor; geri kalan ASCII hücrelerini taramak boşa vakit.
SCAN_X0, SCAN_X1 = 24, 136
SCAN_Y0, SCAN_Y1 = 2, 101


def render_ascii():
    pygame.transform.smoothscale(canvas, (COLS, ROWS), small)
    buf = pygame.image.tostring(small, "RGB")
    screen.fill((0, 0, 0))
    blits = []
    for r in range(SCAN_Y0, SCAN_Y1):
        y = r * CH
        for c in range(SCAN_X0, SCAN_X1):
            i = (r * COLS + c) * 3
            R, G, B = buf[i], buf[i + 1], buf[i + 2]
            if not (R | G | B):
                continue
            m = max(R, G, B)
            if m < 26:
                continue
            idx = min(8, int(m / 255 * 8.99) + 1)
            k = (140 + 115 * m / 255) / m
            col = (min(255, int(R * k)) >> 4 << 4 | 8, min(255, int(G * k)) >> 4 << 4 | 8,
                   min(255, int(B * k)) >> 4 << 4 | 8)
            blits.append((get_glyph(idx, col), (c * CW, y)))
    if blits:
        screen.blits(blits, doreturn=False)


_fade_surface = None


def present():
    global _fade_surface
    render_ascii()
    screen.blit(pygame.transform.scale(ov, (W * SCALE, H * SCALE)), (0, 0))
    if mode == "scene" and scene_id == 0:                # keskin cok dilli kalp yazisi
        a = clamp01((scene_t - 1.1) / 1.0)
        if a > 0:
            LOVE_CLOUD.set_alpha(int(255 * a))
            screen.blit(LOVE_CLOUD, (LC_X, LC_Y))
    if fade > 0:
        size = screen.get_size()
        if _fade_surface is None or _fade_surface.get_size() != size:
            _fade_surface = pygame.Surface(size)
            _fade_surface.fill((0, 0, 0))
        _fade_surface.set_alpha(int(fade * 255))
        screen.blit(_fade_surface, (0, 0))


def main():
    while True:
        dt = min(clock.tick(FPS) / 1000, 0.05)
        mx, my = pygame.mouse.get_pos()
        frame(dt, (mx // SCALE, my // SCALE), pygame.event.get())
        present()
        pygame.display.flip()


if __name__ == "__main__":
    main()
