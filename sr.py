import cv2, numpy as np, sys, time
sr = cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('/tmp/EDSR_x4.pb'); sr.setModel('edsr', 4)
for name in sys.argv[1:]:
    im = cv2.imread(f'src/{name}.png')
    H, W = im.shape[:2]
    T, O = 160, 16
    out = np.zeros((H*4, W*4, 3), np.float32); wsum = np.zeros((H*4, W*4, 1), np.float32)
    t0 = time.time()
    for y in range(0, H, T):
        for x in range(0, W, T):
            y0, x0 = max(0, y-O), max(0, x-O); y1, x1 = min(H, y+T+O), min(W, x+T+O)
            o = sr.upsample(im[y0:y1, x0:x1]).astype(np.float32)
            h, w = o.shape[:2]
            wy = np.minimum(np.arange(h)+1, h-np.arange(h)).clip(max=O*4).astype(np.float32)
            wx = np.minimum(np.arange(w)+1, w-np.arange(w)).clip(max=O*4).astype(np.float32)
            m = (wy[:, None]*wx[None, :])[..., None]
            out[y0*4:y1*4, x0*4:x1*4] += o*m; wsum[y0*4:y1*4, x0*4:x1*4] += m
    out /= wsum
    cv2.imwrite(f'sr-{name}.png', np.clip(out, 0, 255).astype(np.uint8))
    print(name, out.shape, round(time.time()-t0), flush=True)
