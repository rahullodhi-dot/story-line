"""Map helpers: paleo coastlines (Muller 2019 via GPlately) -> flat regional maps (vector) and orthographic globes (raster)."""
import json, math, os
from functools import lru_cache
import numpy as np
from PIL import Image, ImageDraw
from core import W, H, mk

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PALEO = os.path.join(ROOT, "maps", "paleo")

def group(pid):
    if pid == 501: return 1                      # India
    if pid // 100 in (2, 7, 8): return 2         # S.America, Africa(+Madagascar), Antarctica/Australia (Gondwana)
    return 3

@lru_cache(None)
def polys(t, layer="coast"):
    return json.load(open(os.path.join(PALEO, f"{layer}_{int(t):03d}.json")))

def unwrap(pts):
    out = [list(pts[0])]
    for lon, lat in pts[1:]:
        pl = out[-1][0]
        while lon - pl > 180: lon -= 360
        while lon - pl < -180: lon += 360
        out.append([lon, lat])
    return out

# ---------------------------------------------------------------- live reconstruction at any (fractional) time
class Recon:
    _inst = None
    def __init__(self):
        import gplately, pygplates
        self.pg = pygplates
        ds = gplately.download.DataServer("Muller2019", data_dir=os.path.join(ROOT, "maps", "gplates_cache"))
        rot, topo, static = ds.get_plate_reconstruction_files()
        coast, conts, cob = ds.get_topology_geometries()
        self.rot, self.coast = rot, coast
    @classmethod
    def get(cls):
        if cls._inst is None: cls._inst = Recon()
        return cls._inst
    def polys(self, t):
        recon = []; self.pg.reconstruct(self.coast, self.rot, recon, float(t)); out = []
        for r in recon:
            pts = [(lon, lat) for lat, lon in r.get_reconstructed_geometry().to_lat_lon_list()]
            if len(pts) >= 3: out.append({"pid": int(r.get_feature().get_reconstruction_plate_id()), "pts": pts})
        return out
    def point(self, lat, lon, pid, t):
        """reconstruct a present-day point on plate pid to time t"""
        rot = self.pg.RotationModel(self.rot).get_rotation(float(t), pid)
        p = rot * self.pg.PointOnSphere(lat, lon)
        la, lo = p.to_lat_lon(); return la, lo

@lru_cache(maxsize=64)
def raster_live(tq, w=2048, h=1024):
    """tq = time quantised (Myr*4 int)"""
    return _raster_from(Recon.get().polys(tq / 4.0), w, h)

@lru_cache(maxsize=64)
def polys_live(tq):
    return Recon.get().polys(tq / 4.0)

# ---------------------------------------------------------------- equirect class raster
@lru_cache(None)
def raster(t, w=2048, h=1024, layer="coast"):
    return _raster_from(polys(t, layer), w, h)

def _raster_from(plist, w, h):
    im = Image.new("L", (w, h), 0); d = ImageDraw.Draw(im)
    P = lambda lon, lat: ((lon + 180) / 360 * w, (90 - lat) / 180 * h)
    items = sorted(plist, key=lambda p: -group(p["pid"]))  # others first, India last
    for p in items:
        g = group(p["pid"]); u = unwrap(p["pts"])
        span = u[-1][0] - u[0][0]
        if abs(span) > 300:  # encloses a pole
            pole = -90 if np.mean([q[1] for q in u]) < 0 else 90
            u = u + [[u[-1][0], pole], [u[0][0], pole]]
        for sh in (-360, 0, 360):
            d.polygon([P(lon + sh, lat) for lon, lat in u], fill=g)
    return np.asarray(im)

class Globe:
    """Orthographic globe of radius R centred at (cx,cy) on screen, view centre (lat0, lon0)."""
    def __init__(self, R, cx=W // 2, cy=H // 2):
        self.R, self.cx, self.cy = R, cx, cy
        y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32)
        self.u, self.v = x / R, -y / R
        rho2 = self.u ** 2 + self.v ** 2
        self.inside = rho2 <= 1
        self.z = np.sqrt(np.clip(1 - rho2, 0, 1))
        edge = np.clip((1 - np.sqrt(rho2)) * R / 1.5, 0, 1)
        self.alpha = edge.astype(np.float32)
        L = np.array([-0.45, 0.55, 0.70]); L /= np.linalg.norm(L)
        self.shade = np.clip(0.30 + 0.85 * (self.u * L[0] + self.v * L[1] + self.z * L[2]), 0.18, 1.12).astype(np.float32)
        self._view = None

    def view(self, lat0, lon0):
        key = (round(lat0, 3), round(lon0, 3))
        if self._view and self._view[0] == key: return self._view[1]
        p0 = math.radians(lat0)
        lat = np.degrees(np.arcsin(np.clip(self.z * math.sin(p0) + self.v * math.cos(p0), -1, 1)))
        lon = lon0 + np.degrees(np.arctan2(self.u, self.z * math.cos(p0) - self.v * math.sin(p0)))
        lon = (lon + 180) % 360 - 180
        self._view = (key, (lat, lon)); return lat, lon

    def sample(self, img, lat, lon):
        h, w = img.shape[:2]
        xi = np.clip(((lon + 180) / 360 * w).astype(np.int32), 0, w - 1)
        yi = np.clip(((90 - lat) / 180 * h).astype(np.int32), 0, h - 1)
        return img[yi, xi]

    def project(self, lat, lon, lat0, lon0):
        """screen xy of a lat/lon (None if on far side)"""
        p, l, p0 = math.radians(lat), math.radians(lon - lon0), math.radians(lat0)
        cosc = math.sin(p0) * math.sin(p) + math.cos(p0) * math.cos(p) * math.cos(l)
        if cosc < 0: return None
        x = math.cos(p) * math.sin(l)
        y = math.cos(p0) * math.sin(p) - math.sin(p0) * math.cos(p) * math.cos(l)
        return (self.cx + x * self.R, self.cy - y * self.R)

    def render(self, cv, rgb):
        """rgb float (2R+1,2R+1,3) already coloured; applies shading + edge alpha"""
        from core import comp_rgb
        col = rgb * self.shade[..., None]
        comp_rgb(cv, col, self.alpha, self.cx - self.R, self.cy - self.R)

def colorize(cls, palette):
    """cls uint8 array -> float rgb using palette dict {class: (r,g,b)}"""
    out = np.zeros(cls.shape + (3,), np.float32)
    for k, c in palette.items(): out[cls == k] = c
    return out

def centroid(t, pid, plist=None):
    best = None
    for p in (plist if plist is not None else polys(t)):
        if p["pid"] != pid: continue
        u = unwrap(p["pts"])
        if best is None or len(u) > len(best): best = u
    if not best: return None
    lon = float(np.mean([q[0] for q in best])); lat = float(np.mean([q[1] for q in best]))
    return lat, (lon + 180) % 360 - 180

# ---------------------------------------------------------------- flat regional map (vector, sharp)
class Flat:
    def __init__(self, lon_c, lat_c, s):
        self.lon_c, self.lat_c, self.s = lon_c, lat_c, s
        self.k = math.cos(math.radians(lat_c))
    def P(self, lon, lat):
        return (W / 2 + (lon - self.lon_c) * self.s * self.k, H / 2 - (lat - self.lat_c) * self.s)
    def land(self, t=0, pid_filter=None, width=0):
        def f(d):
            for p in polys(t):
                if pid_filter and not pid_filter(p["pid"]): continue
                u = unwrap(p["pts"])
                xy = [self.P(lon, lat) for lon, lat in u]
                xs = [q[0] for q in xy]; ys = [q[1] for q in xy]
                if max(xs) < -50 or min(xs) > W + 50 or max(ys) < -50 or min(ys) > H + 50: continue
                if width: d.line(xy + [xy[0]], fill=255, width=width, joint="curve")
                else: d.polygon(xy, fill=255)
        return mk(f)
    def line(self, lonlats, width):
        return mk(lambda d: d.line([self.P(lo, la) for la, lo in lonlats], fill=255, width=width, joint="curve"))
