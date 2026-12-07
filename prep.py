import cv2, numpy as np, sys
for name in sys.argv[1:]:
    im = cv2.imread(f"sr-{name}.png")
    h, w = im.shape[:2]
    cw = int(round(h * 16 / 9)); x0 = (w - cw) // 2
    im = im[:, x0:x0 + cw].astype(np.float32)
    for W, H, tag in [(5120, 2880, "5k"), (3840, 2160, "4k")]:
        out = cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
        bl = cv2.GaussianBlur(out, (0, 0), 1.2)
        out = out + 0.2 * (out - bl)
        cv2.imwrite(f"base{tag}-{name}.png", np.clip(out, 0, 255).astype(np.uint8))
    print(name, flush=True)
