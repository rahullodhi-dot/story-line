"""Reconstruct coastlines at many times (Muller 2019 model, EarthByte) -> JSON polygons with plate ids.
India plate id 501 (Greater India 501/5xx), Africa 701, Antarctica 802, Australia 801, Madagascar 702, Eurasia 301."""
import json, os, sys
import gplately, pygplates

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "paleo")
os.makedirs(OUT, exist_ok=True)
ds = gplately.download.DataServer("Muller2019", data_dir=os.path.join(HERE, "gplates_cache"))
rot, topo, static = ds.get_plate_reconstruction_files()
coast, conts, cob = ds.get_topology_geometries()
model = gplately.PlateReconstruction(rot, topo, static)

times = [int(t) for t in sys.argv[1:]] or [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 110, 120, 130, 140, 150, 160, 170, 180, 200, 230]
for layer_name, layer in (("coast", coast), ("cont", conts)):
    for t in times:
        recon = []
        pygplates.reconstruct(layer, rot, recon, float(t))
        polys = []
        for r in recon:
            g = r.get_reconstructed_geometry()
            pid = r.get_feature().get_reconstruction_plate_id()
            pts = [(round(lon, 3), round(lat, 3)) for lat, lon in g.to_lat_lon_list()]
            if len(pts) >= 3:
                polys.append({"pid": int(pid), "pts": pts})
        with open(os.path.join(OUT, f"{layer_name}_{t:03d}.json"), "w") as f:
            json.dump(polys, f)
        print(layer_name, t, len(polys))
