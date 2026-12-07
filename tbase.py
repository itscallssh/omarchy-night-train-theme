# Keeper motion: loops and intros made from the 4K plates.
# Coordinates are given in source-plate pixels (1376x768) and mapped to 4K.
# Every moving part is periodic in the loop phase t in [0,1), so loops are seamless.
import os, numpy as np, cv2

W, H = 3840, 2160
SX, OX = 3840 / (1376 - 2 * 5.25) , 5.25
TAU = 2 * np.pi
rng = np.random.default_rng(7)


def P(x, y):
    return (x - OX) * SX, y * SX


def L(v):
    return v * SX


def base(name):
    p = f"base4k-{name}.png"
    if not os.path.exists(p):
        p = f"src/{name}.png"
    im = cv2.imread(p).astype(np.float32) / 255.0
    if im.shape[1] != W:
        h, w = im.shape[:2]
        cw = int(round(h * 16 / 9)); x0 = (w - cw) // 2
        im = cv2.resize(im[:, x0:x0 + cw], (W, H), interpolation=cv2.INTER_CUBIC)
    return im


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)


def gauss(cx, cy, r, sy=None):
    x, y = P(cx, cy); r = L(r); sy = L(sy) if sy else r
    return np.exp(-(((XX - x) / r) ** 2 + ((YY - y) / sy) ** 2))[..., None]


def disc(cx, cy, r, soft=6):
    x, y = P(cx, cy); r = L(r)
    d = np.sqrt((XX - x) ** 2 + (YY - y) ** 2)
    return np.clip((r - d) / L(soft), 0, 1)[..., None]


def box(x0, y0, x1, y1, soft=8):
    a, b = P(x0, y0); c, d = P(x1, y1); s = L(soft)
    m = np.clip((XX - a) / s, 0, 1) * np.clip((c - XX) / s, 0, 1) * np.clip((YY - b) / s, 0, 1) * np.clip((d - YY) / s, 0, 1)
    return m[..., None]


def flick(t, seed, depth=1.0, ks=(5, 9, 14, 23, 31)):
    r = np.random.default_rng(seed)
    v = 0.0
    for k in ks:
        v += np.sin(TAU * (k * t + r.random())) / (1 + 0.15 * k)
    return v * depth / len(ks) * 2


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


class Rain:
    """Streaks on a tall tile that scrolls by whole tiles over the loop."""
    def __init__(self, count, length, width, angle, speed_tiles, alpha, seed=1, scale=1.0, colour=(0.85, 0.9, 0.95)):
        r = np.random.default_rng(seed)
        th = H
        self.tile = np.zeros((th, W), np.float32)
        ln = L(length) * scale
        for _ in range(count):
            x, y = r.random() * W, r.random() * th
            l = ln * (0.6 + 0.8 * r.random()); a = alpha * (0.4 + 0.6 * r.random())
            dx = np.tan(np.radians(angle)) * l
            for oy in (-th, 0, th):
                cv2.line(self.tile, (int(x), int(y + oy)), (int(x + dx), int(y + oy + l)), a, max(1, int(width)), cv2.LINE_AA)
        self.tile = cv2.GaussianBlur(self.tile, (0, 0), 1.4)
        self.speed = speed_tiles
        self.colour = np.array(colour, np.float32)

    def layer(self, t):
        off = int(round(t * self.speed * H)) % H
        return np.roll(self.tile, off, axis=0)[..., None] * self.colour


class Drops:
    """Beads of water on glass that slowly slide; cycle once per loop."""
    def __init__(self, count, seed=3, rmin=1.5, rmax=5.0):
        r = np.random.default_rng(seed)
        self.d = [(r.random() * W, r.random() * H, L(rmin + (rmax - rmin) * r.random() ** 3), r.random(), r.random()) for _ in range(count)]

    def layer(self, t, img):
        hl = np.zeros((H, W), np.float32); dk = np.zeros((H, W), np.float32)
        for x, y, rad, ph, sp in self.d:
            slide = ((t + ph) % 1.0)
            yy = y + (slide ** 3) * L(60) * sp * 3
            cx, cy = int(x), int(yy % H)
            cv2.circle(dk, (cx, cy), int(rad), 0.25, -1, cv2.LINE_AA)
            cv2.circle(hl, (int(cx - rad * 0.3), int(cy - rad * 0.35)), max(1, int(rad * 0.35)), 0.7, -1, cv2.LINE_AA)
        dk = cv2.GaussianBlur(dk, (0, 0), 1.2); hl = cv2.GaussianBlur(hl, (0, 0), 1.0)
        return dk[..., None], hl[..., None]


class Steam:
    """Wisps rising from a point: tileable noise scrolled upward, shaped into a plume."""
    def __init__(self, x, y, height, width, alpha, seed=5, sway=1.0):
        r = np.random.default_rng(seed)
        self.x, self.y = P(x, y); self.h, self.w = L(height), L(width); self.alpha = alpha; self.sway = sway
        n = 256
        base = r.random((n, n)).astype(np.float32)
        acc = np.zeros((n, n), np.float32)
        for s, a in ((32, 1.0), (16, 0.5), (8, 0.25)):
            k = cv2.resize(cv2.resize(base, (n // s, n // s), interpolation=cv2.INTER_AREA), (n, n), interpolation=cv2.INTER_CUBIC)
            acc += a * k
        acc = (acc - acc.min()) / (acc.max() - acc.min())
        self.noise = np.tile(acc, (2, 2))
        self.box = (int(self.x - self.w * 2), int(self.y - self.h), int(self.x + self.w * 2), int(self.y))

    def layer(self, t):
        x0, y0, x1, y1 = self.box
        bw, bh = x1 - x0, y1 - y0
        out = np.zeros((H, W, 1), np.float32)
        u = np.linspace(0, 1, bw, dtype=np.float32)[None, :]
        v = np.linspace(0, 1, bh, dtype=np.float32)[:, None]   # 0 top, 1 bottom (source)
        rise = 1 - v
        sway = self.sway * 0.12 * np.sin(TAU * (t + rise * 0.8)) * rise
        cx = 0.5 + sway
        spread = 0.08 + 0.22 * rise
        shape = np.exp(-((u - cx) / spread) ** 2) * np.clip(v * 6, 0, 1) * (1 - rise) ** 0.6
        n = self.noise.shape[0] // 2
        sy = (v * n * 0.9 + t * n) % n
        sx = (u * n * 0.5 + 0.0) % n
        tex = self.noise[(sy.astype(int) % n) + 0 * sx.astype(int), (sx.astype(int) % n)]
        a = np.clip((tex - 0.45) * 2.5, 0, 1) * shape * self.alpha
        a = cv2.GaussianBlur(a.astype(np.float32), (0, 0), L(2))
        ys, xs = max(0, y0), max(0, x0)
        out[ys:y1, xs:x1, 0] = a[ys - y0:, xs - x0:][: H - ys, : W - xs]
        return out


def screen(img, layer, colour):
    return 1 - (1 - img) * (1 - layer * np.asarray(colour, np.float32)[::-1])


def grade_intro(img, p, light):
    """Darkness lifts with the lamp: light is a per-pixel weight of where light reaches first."""
    k = smooth(p)
    lift = np.clip(k * 1.6 - (1 - light) * 0.8, 0, 1)
    dark = img * (0.04 + 0.96 * lift)
    return dark


