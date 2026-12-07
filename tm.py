# Night Train motion. Coordinates are source-plate pixels (1376x768) mapped to 4K.
# Every moving part is periodic in the loop phase t in [0,1), so loops are seamless.
from tbase import *

def pnoise(h, w, scale, seed):
    """Tileable smooth noise in [0,1] (FFT-filtered white noise)."""
    r = np.random.default_rng(seed)
    n = r.standard_normal((h, w)).astype(np.float32)
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.fftfreq(w)[None, :]
    f = np.exp(-(fx ** 2 + fy ** 2) * (scale ** 2) * 40)
    m = np.real(np.fft.ifft2(np.fft.fft2(n) * f)).astype(np.float32)
    return (m - m.min()) / (m.max() - m.min())

def lumi(img):
    return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

def warmmask(img, k=4.0, thr=0.35, blur=2):
    b, g, r = cv2.split(img)
    m = np.clip((r - b) * k, 0, 1) * np.clip((lumi(img) - thr) * 4, 0, 1)
    return cv2.GaussianBlur(m, (0, 0), L(blur))[..., None]

def starmask(img, region, thr=0.05):
    l = lumi(img)
    th = l - cv2.GaussianBlur(l, (0, 0), 6)
    return (np.clip((th - thr) * 8, 0, 1) * region[..., 0])[..., None]

def sway(img, t, amp=1.6, roll=0.0):
    """Gentle carriage motion: slight bob and rattle, periodic in t; scale 1.006 hides edges."""
    dy = L(amp) * (0.7 * np.sin(TAU * 4 * t) + 0.3 * np.sin(TAU * 11 * t + 1.3))
    dx = L(amp) * 0.25 * np.sin(TAU * 3 * t + 0.4)
    a = roll * np.sin(TAU * 2 * t)
    M = cv2.getRotationMatrix2D((W / 2, H / 2), a, 1.006)
    M[0, 2] += dx; M[1, 2] += dy
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

class Drift:
    """Tileable noise that drifts by whole tiles over the loop."""
    def __init__(self, scale=6, seed=1, tiles=(1, 0), lo=4):
        self.h, self.w = H // lo, W // lo
        self.n = pnoise(self.h, self.w, scale, seed)
        self.tx, self.ty = tiles
    def at(self, t):
        M = np.float32([[1, 0, t * self.tx * self.w], [0, 1, t * self.ty * self.h]])
        m = cv2.warpAffine(self.n, M, (self.w, self.h), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
        return cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC)[..., None]

class Twinkle:
    def __init__(self, seed=3, k=3):
        self.ph = cv2.resize(pnoise(H // 8, W // 8, 1.2, seed), (W, H), interpolation=cv2.INTER_NEAREST)[..., None]
        self.k = k
    def at(self, t, depth=0.5):
        return 1 + depth * np.sin(TAU * (self.k * t + 6 * self.ph))

class Ripple:
    """Horizontal water ripple inside a source-space box (remap on the crop only)."""
    def __init__(self, x0, y0, x1, y1, amp=1.5, wave=6.0, k=2, soft=20, vertical=False):
        a, b = P(x0, y0); c, d = P(x1, y1)
        self.b = (max(0, int(a)), max(0, int(b)), min(W, int(c)), min(H, int(d))); self.amp, self.wave, self.k, self.v = L(amp), L(wave), k, vertical
        h, w = self.b[3] - self.b[1], self.b[2] - self.b[0]
        self.yy, self.xx = np.mgrid[0:h, 0:w].astype(np.float32)
        s = L(soft)
        self.m = (np.clip(self.yy / s, 0, 1) * np.clip((h - self.yy) / s, 0, 1) * np.clip(self.xx / s, 0, 1) * np.clip((w - self.xx) / s, 0, 1))
        self.depth = 0.4 + 0.6 * (self.yy / h)  # bigger ripples nearer the viewer
    def apply(self, img, t):
        x0, y0, x1, y1 = self.b
        crop = img[y0:y1, x0:x1]
        ph = TAU * (self.k * t)
        if self.v:
            dy = self.amp * self.m * (np.sin(self.xx / self.wave * 1.0 + ph) * 0.7 + 0.3 * np.sin(self.xx / (self.wave * 0.37) - 2 * ph))
            out = cv2.remap(crop, self.xx, np.clip(self.yy + dy, 0, crop.shape[0] - 1), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        else:
            dx = self.amp * self.m * self.depth * (np.sin(self.yy / self.wave + ph) * 0.65 + 0.35 * np.sin(self.yy / (self.wave * 0.43) + self.xx / (self.wave * 9) - 3 * ph))
            out = cv2.remap(crop, np.clip(self.xx + dx, 0, crop.shape[1] - 1), self.yy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        img = img.copy(); img[y0:y1, x0:x1] = out
        return img

class Sparkle:
    """Fine glints on water: thresholded fine noise drifting by whole tiles (seamless)."""
    def __init__(self, seed, k=(0, 1), lo=2, scale=0.35, thr=0.62):
        self.d = Drift(scale, seed, k, lo); self.thr = thr
    def at(self, t):
        n = self.d.at(t)
        return np.clip((n - self.thr) * 6, 0, 1)

class Snow:
    def __init__(self, count, rmin, rmax, alpha, fall, seed, blur=1.0, sway=6):
        r = np.random.default_rng(seed)
        self.p = [(r.random() * W, r.random() * H, L(rmin + (rmax - rmin) * r.random()), r.random(), alpha * (0.5 + 0.5 * r.random()), int(r.integers(1, 3))) for _ in range(count)]
        self.fall, self.blur, self.sw = fall, blur, L(sway)
    def layer(self, t):
        m = np.zeros((H, W), np.float32)
        for x, y, rad, ph, a, s in self.p:
            yy = (y + t * self.fall * H) % H
            xx = (x + self.sw * np.sin(TAU * (s * t + ph))) % W
            cv2.circle(m, (int(xx), int(yy)), max(1, int(rad)), a, -1, cv2.LINE_AA)
        return cv2.GaussianBlur(m, (0, 0), self.blur)[..., None]

class Passing:
    """Warm lights sliding past a window, right to left, n per loop."""
    def __init__(self, x0, y0, x1, y1, n=3, ys=(0.55,), r=40, colour=(1.0, 0.78, 0.5), soft=10, seed=2):
        self.win = box(x0, y0, x1, y1, soft); self.x0, self.x1 = x0, x1; self.n = n
        rr = np.random.default_rng(seed)
        self.items = [(rr.random(), y0 + (y1 - y0) * ys[i % len(ys)], r * (0.6 + 0.8 * rr.random())) for i in range(n)]
        self.c = colour
    def layer(self, t):
        acc = np.zeros((H, W, 1), np.float32)
        span = (self.x1 - self.x0) * 1.6
        for ph, y, r in self.items:
            u = (t + ph) % 1.0
            x = self.x1 + span * 0.3 - u * span
            gx, gy = P(x, y)
            # motion-blurred streak
            acc += np.exp(-(((XX - gx) / L(r * 2.6)) ** 2 + ((YY - gy) / L(r * 0.55)) ** 2))[..., None]
        return acc * self.win

def lightson(img, p, warm, order, width=0.18, floor=0.12):
    """Intro: warm lights come on in the given order map (0..1)."""
    on = smooth((p * (1 + width) - order) / width)
    l = lumi(np.float32(img))[..., None]
    off = l * np.array([0.62, 0.5, 0.42], np.float32) * (0.35 + floor * 3)   # cool and dim: the light is not on yet
    k = warm * (1 - on)
    return img * (1 - k) + off * k, on

# ---------------- scenes ----------------

class Platform:
    name = "t1-platform"
    def __init__(self):
        self.img = base(self.name)
        self.warm = warmmask(self.img, 4, 0.3) * np.clip(box(815, 225, 1376, 768, 20) + box(325, 365, 380, 425, 6), 0, 1)
        self.lamps = [gauss(1077, 285, 70), gauss(1066, 360, 55), gauss(1062, 395, 45), gauss(352, 392, 50)]
        self.steam = Steam(622, 366, 260, 40, 0.32, seed=21, sway=1.6)
        self.low = Steam(515, 640, 140, 55, 0.28, seed=22, sway=2.2)
        self.low2 = Steam(790, 600, 90, 40, 0.18, seed=23, sway=2.0)
        self.cloud = Drift(9, 5, (1, 0))
        self.sky = box(0, 150, 620, 370, 60)
        self.order = np.clip(1 - (XX / W), 0, 1)[..., None] * 0.6 + 0.2

    def frame(self, t, p=1.0):
        im = self.img.copy()
        c = self.cloud.at(t)
        im = im * (1 + self.sky * (c - 0.5) * 0.16 * np.clip(lumi(self.img)[..., None] * 2 - 0.4, 0, 1))
        f = sum(l * flick(t, 30 + i, 0.08) for i, l in enumerate(self.lamps))
        im = im * (1 + f * self.warm)
        im = screen(im, self.steam.layer(t), (0.92, 0.85, 0.82))
        im = screen(im, self.low.layer(t), (0.9, 0.9, 0.92))
        im = screen(im, self.low2.layer(t), (0.9, 0.88, 0.86))
        if p < 1.0:
            dusk = smooth(p / 0.5)
            im = im * (0.55 + 0.45 * dusk)
            im, on = lightson(im, (p - 0.25) / 0.7, self.warm, self.order)
            pop = sum(l for l in self.lamps) * np.clip(on * (1 - on) * 4, 0, 1)
            im = screen(im, pop * 0.4, (1.0, 0.8, 0.5))
        return np.clip(im, 0, 1)

class Compartment:
    name = "t2-compartment"
    def __init__(self):
        self.img = base(self.name)
        self.glow = gauss(925, 440, 230, 200)
        self.shade = gauss(925, 430, 60, 45)
        self.steam = Steam(990, 584, 170, 22, 0.30, seed=31, sway=1.2)
        self.pass_ = Passing(690, 205, 1335, 590, n=3, ys=(0.48, 0.62, 0.42), r=26, seed=4)
        self.vill = starmask(self.img, box(700, 335, 1300, 405, 10), 0.03)
        self.tw = Twinkle(7, 5)
        self.win = box(690, 205, 1335, 590, 12)
        self.bands = Drift(4, 8, (2, 0))

    def frame(self, t, p=1.0):
        im = self.img.copy()
        f = flick(t, 3, 0.05)
        im = im * (1 + self.glow * f)
        im = screen(im, self.shade * (0.05 + f), (1.0, 0.8, 0.5))
        im = im * (1 + self.vill * (self.tw.at(t, 0.6) - 1))
        # moving landscape tone across the glass: soft bands sliding left
        im = im * (1 + self.win * (self.bands.at(t) - 0.5) * 0.10)
        im = screen(im, self.pass_.layer(t) * 0.55, (1.0, 0.8, 0.55))
        im = screen(im, self.steam.layer(t), (0.95, 0.9, 0.85))
        im = sway(im, t, 1.2)
        return np.clip(im, 0, 1)

class Viaduct:
    name = "t3-viaduct"
    def __init__(self):
        self.img = base(self.name)
        l = lumi(self.img)
        self.fog = (box(60, 410, 820, 720, 60) + box(1150, 460, 1376, 580, 40)) * np.clip((l[..., None] - 0.18) * 3, 0, 1)
        self.smoke = box(820, 350, 1240, 490, 30) * np.clip((l[..., None] - 0.15) * 3, 0, 1)
        self.d1 = Drift(5, 11, (1, 0)); self.d2 = Drift(3, 12, (2, 0))
        self.stars = starmask(self.img, box(0, 0, 1376, 300, 20), 0.03)
        self.tw = Twinkle(9, 4)
        self.warm = warmmask(self.img, 4, 0.3) * box(730, 440, 1280, 580, 6)
        self.head = gauss(1252, 556, 26)
        self.order = np.clip((XX - P(740, 0)[0]) / (P(1260, 0)[0] - P(740, 0)[0]), 0, 1)[..., None]

    def frame(self, t, p=1.0):
        im = self.img.copy()
        im = im * (1 + self.fog * ((self.d1.at(t) - 0.5) * 0.35 + (self.d2.at(t) - 0.5) * 0.15))
        im = im * (1 + self.smoke * (self.d2.at(t) - 0.5) * 0.3)
        im = im * (1 + self.stars * (self.tw.at(t, 0.7) - 1))
        im = im * (1 + self.warm * flick(t, 5, 0.06))
        im = screen(im, self.head * (0.25 + flick(t, 6, 0.08)), (1.0, 0.85, 0.6))
        if p < 1.0:
            im = im * (0.6 + 0.4 * smooth(p / 0.6))
            im, on = lightson(im, (p - 0.2) / 0.75, self.warm, 1 - self.order, 0.25, 0.05)
        return np.clip(im, 0, 1)

class Dining:
    name = "t4-dining"
    def __init__(self):
        self.img = base(self.name)
        self.warm = warmmask(self.img, 3, 0.45)
        self.ph = Drift(1.5, 13, (0, 0))
        self.pl = Passing(0, 0, 355, 560, n=3, ys=(0.3, 0.55, 0.42), r=34, seed=6)
        self.pr = Passing(1125, 160, 1245, 420, n=3, ys=(0.5, 0.35, 0.6), r=16, seed=7)
        l = lumi(self.img)
        self.glint = starmask(self.img, box(360, 460, 1376, 660, 10), 0.06)
        self.tw = Twinkle(15, 6)
        self.n0 = self.ph.at(0)

    def frame(self, t, p=1.0):
        im = self.img.copy()
        f = 0.05 * np.sin(TAU * (7 * t + 5 * self.n0)) + 0.03 * np.sin(TAU * (13 * t + 9 * self.n0))
        im = im * (1 + self.warm * f)
        im = im * (1 + self.glint * (self.tw.at(t, 0.8) - 1))
        im = screen(im, self.pl.layer(t) * 0.45, (1.0, 0.82, 0.6))
        im = screen(im, self.pr.layer(t) * 0.45, (1.0, 0.82, 0.6))
        im = sway(im, t, 1.0)
        return np.clip(im, 0, 1)

class SnowHalt:
    name = "t5-snow-halt"
    def __init__(self):
        self.img = base(self.name)
        self.warm = warmmask(self.img, 4, 0.3)
        self.lamp = gauss(955, 258, 22); self.halo = gauss(955, 262, 170, 150)
        self.warm = np.maximum(self.warm, warmmask(self.img, 3, 0.08, 4) * gauss(955, 262, 110))
        self.chim = Steam(458, 262, 240, 34, 0.30, seed=51, sway=1.5)
        self.loco = Steam(788, 430, 200, 36, 0.28, seed=52, sway=1.8)
        self.s1 = Snow(900, 0.9, 1.6, 0.55, 1, 53, 1.2, 5)
        self.s2 = Snow(260, 2.0, 3.2, 0.5, 2, 54, 2.2, 9)
        self.s3 = Snow(60, 4.5, 6.5, 0.35, 3, 55, 5.0, 14)
        self.order = np.clip(XX / W, 0, 1)[..., None]

    def frame(self, t, p=1.0):
        im = self.img.copy()
        f = flick(t, 8, 0.06)
        im = im * (1 + self.warm * f)
        im = screen(im, self.chim.layer(t), (0.9, 0.9, 0.95))
        im = screen(im, self.loco.layer(t), (0.92, 0.92, 0.95))
        if p < 1.0:
            im = im * (0.5 + 0.5 * smooth(p / 0.55))
            im, on = lightson(im, (p - 0.15) / 0.75, self.warm, self.order, 0.3, 0.06)
        snow = self.s1.layer(t) + self.s2.layer(t) + self.s3.layer(t)
        lit = 1 + self.halo * 1.5
        im = screen(im, np.clip(snow * lit, 0, 1), (0.92, 0.94, 1.0))
        return np.clip(im, 0, 1)

class Berth:
    name = "t6-berth"
    def __init__(self):
        self.img = base(self.name)
        l = lumi(self.img)
        self.lake = Ripple(678, 352, 1050, 445, amp=1.2, wave=3.5, k=2, soft=8)
        self.glit = (box(760, 352, 1010, 432, 8) * np.clip((l[..., None] - 0.45) * 3, 0, 1))
        self.sp = Sparkle(21, (1, 0))
        self.lamp = gauss(372, 258, 120, 90)
        self.warm = warmmask(self.img, 3, 0.25) * box(0, 0, 680, 768, 40)

    def frame(self, t, p=1.0):
        im = self.lake.apply(self.img, t)
        im = screen(im, self.glit * self.sp.at(t) * 0.5, (0.9, 0.95, 1.0))
        f = flick(t, 9, 0.04)
        im = im * (1 + self.warm * f)
        im = sway(im, t, 0.9)
        return np.clip(im, 0, 1)

class Lake:
    name = "t7-lake"
    def __init__(self):
        self.img = base(self.name)
        l = lumi(self.img)
        self.water = Ripple(640, 462, 1290, 692, amp=2.2, wave=2.6, k=2, soft=14)
        self.refl = Ripple(300, 462, 745, 600, amp=1.8, wave=2.2, k=2, soft=10)
        self.moonpath = box(735, 545, 880, 720, 15) * np.clip((l[..., None] - 0.35) * 3, 0, 1)
        self.sp = Sparkle(31, (0, 1))
        self.stars = starmask(self.img, box(0, 0, 1376, 260, 20), 0.03)
        self.tw2 = Twinkle(32, 3)
        self.mist = box(740, 395, 1376, 470, 25) * np.clip((l[..., None] - 0.2) * 3, 0, 1)
        self.d = Drift(4, 33, (1, 0))
        self.smoke = Steam(300, 430, 120, 40, 0.18, seed=34, sway=2.5)
        self.warm = warmmask(self.img, 4, 0.3) * box(200, 410, 740, 470, 8)

    def frame(self, t, p=1.0):
        im = self.refl.apply(self.water.apply(self.img, t), t)
        im = screen(im, self.moonpath * self.sp.at(t) * 0.5, (0.9, 0.95, 1.0))
        im = im * (1 + self.stars * (self.tw2.at(t, 0.7) - 1))
        im = im * (1 + self.mist * (self.d.at(t) - 0.5) * 0.4)
        im = im * (1 + self.warm * flick(t, 10, 0.05))
        im = screen(im, self.smoke.layer(t), (0.75, 0.8, 0.9))
        return np.clip(im, 0, 1)

class Arrival:
    name = "t8-arrival"
    def __init__(self):
        self.img = base(self.name)
        l = lumi(self.img)
        self.sea = Ripple(500, 300, 905, 495, amp=1.6, wave=2.4, k=2, soft=16)
        self.sea2 = Ripple(180, 296, 500, 368, amp=1.4, wave=2.4, k=2, soft=12)
        self.glit = box(190, 295, 900, 520, 20) * np.clip((l[..., None] - 0.72) * 4, 0, 1)
        self.sp = Sparkle(41, (1, 0))
        self.sky = box(0, 0, 1376, 290, 30)
        self.d = Drift(8, 42, (1, 0))
        self.s1 = Steam(402, 470, 210, 40, 0.30, seed=43, sway=2.0)
        self.s2 = Steam(512, 492, 150, 30, 0.22, seed=44, sway=2.0)

    def frame(self, t, p=1.0):
        im = self.sea2.apply(self.sea.apply(self.img, t), t)
        im = screen(im, self.glit * self.sp.at(t) * 0.45, (1.0, 0.95, 0.85))
        im = im * (1 + self.sky * (self.d.at(t) - 0.5) * 0.08)
        im = screen(im, self.s1.layer(t), (1.0, 0.93, 0.88))
        im = screen(im, self.s2.layer(t), (1.0, 0.93, 0.88))
        return np.clip(im, 0, 1)

SCENES = {c.name: c for c in (Platform, Compartment, Viaduct, Dining, SnowHalt, Berth, Lake, Arrival)}
