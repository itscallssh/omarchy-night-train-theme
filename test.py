import sys, cv2, numpy as np, time
from tm import SCENES
name=sys.argv[1]; ts=[float(x) for x in sys.argv[2].split(',')]; p=float(sys.argv[3]) if len(sys.argv)>3 else 1.0
s=SCENES[name](); t0=time.time()
for t in ts:
    f=s.frame(t,p); cv2.imwrite(f'/tmp/kt-{name}-{t}-{p}.jpg',(f*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
print(round((time.time()-t0)/len(ts),2),'s/frame')
