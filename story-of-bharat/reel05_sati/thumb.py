import sys, cv2
ims = [cv2.resize(cv2.imread(p), (270, 484)) for p in sys.argv[2:]]
cv2.imwrite(sys.argv[1], cv2.hconcat(ims))
