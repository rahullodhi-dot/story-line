import sys, os, glob, subprocess, cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "engine"))
d = sys.argv[1]; tiles = []
for f in sorted(glob.glob(os.path.join(d, "*.mp4"))):
    cap = cv2.VideoCapture(f); n = cap.get(cv2.CAP_PROP_FRAME_COUNT); fps = cap.get(cv2.CAP_PROP_FPS)
    row = []
    for k in (0.2, 0.5, 0.8):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(n * k)); ok, fr = cap.read()
        fr = cv2.resize(fr, (240, int(240 * fr.shape[0] / fr.shape[1])))
        fr = cv2.resize(fr, (240, 240)) if True else fr
        row.append(fr)
    t = np.hstack(row); t = cv2.copyMakeBorder(t, 28, 0, 0, 0, cv2.BORDER_CONSTANT)
    cv2.putText(t, f"{os.path.basename(f)[:-4]}  {n/fps:.0f}s {int(cap.get(3))}x{int(cap.get(4))}", (5, 20), 0, 0.55, (255,255,255), 1)
    tiles.append(t)
cols = 2; 
while len(tiles) % cols: tiles.append(np.zeros_like(tiles[0]))
g = np.vstack([np.hstack(tiles[i:i+cols]) for i in range(0, len(tiles), cols)])
cv2.imwrite(sys.argv[2], g)
