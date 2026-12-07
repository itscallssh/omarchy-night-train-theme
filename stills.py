import cv2, sys
M = {"t1-platform": "1-platform", "t2-compartment": "2-compartment", "t3-viaduct": "3-viaduct", "t4-dining": "4-dining-car",
     "t5-snow-halt": "5-snow-halt", "t6-berth": "6-berth", "t7-lake": "7-lake", "t8-arrival": "8-arrival"}
for k in sys.argv[1:]:
    im = cv2.imread(f"base5k-{k}.png")
    cv2.imwrite(f"theme/backgrounds/{M[k]}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 95, cv2.IMWRITE_JPEG_OPTIMIZE, 1])
    print(M[k], im.shape)
