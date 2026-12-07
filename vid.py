# vid.py name loop|intro start end  -> /tmp/tseg/name-kind-start.mp4
import sys, subprocess, time, os, numpy as np
from tm import SCENES, W, H
FPS = 30; NL, NI = 360, 180
name, kind, a, b = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
n = NL if kind == "loop" else NI
b = min(b, n)
s = SCENES[name]()
os.makedirs("/tmp/tseg", exist_ok=True)
out = f"/tmp/tseg/{name}-{kind}-{a:04d}.mp4"
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
       "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-tune", "film",
       "-bf", "0", "-g", "60", "-keyint_min", "60", "-sc_threshold", "0",
       "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
       "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv", "-an", out]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE); t0 = time.time()
for i in range(a, b):
    if kind == "loop":
        f = s.frame(i / NL, 1.0)
    else:
        f = s.frame(((i - NI) / NL) % 1.0, min(1.0, i / (NI - 15)))
    p.stdin.write((f * 255 + 0.5).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
print("seg", out, round(time.time() - t0), flush=True)
