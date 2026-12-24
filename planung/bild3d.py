"""3D-Übersichtsbilder aus den IFC-Dateien (Kontrolle und Bericht)"""
import numpy as np, ifcopenshell, ifcopenshell.geom, multiprocessing
from PIL import Image, ImageDraw
from .basis import pfad
def dreiecke(p, ohne=("IfcSpace", "IfcOpeningElement")):
    f = ifcopenshell.open(p); s = ifcopenshell.geom.settings(); s.set("use-world-coords", True); it = ifcopenshell.geom.iterator(s, f, multiprocessing.cpu_count()); T = []
    it.initialize()
    while True:
        o = it.get()
        if o.type not in ohne:
            v = np.array(o.geometry.verts).reshape(-1, 3); fc = np.array(o.geometry.faces).reshape(-1, 3); mi = np.array(o.geometry.material_ids); ma = [(tuple(m.diffuse.components) if hasattr(m.diffuse, "components") else (m.diffuse.r(), m.diffuse.g(), m.diffuse.b()), m.transparency if m.has_transparency() else 0) for m in o.geometry.materials]
            for t, i in zip(fc, mi): T.append((v[t], ma[i] if 0 <= i < len(ma) else ((.7, .7, .7), 0), o.name, o.type))
        if not it.next(): break
    return T
def zeichne(T, datei, az=-60, el=32, br=2200, ho=1300, filt=None):
    a, e = np.radians(az), np.radians(el); d = np.array([np.cos(e)*np.cos(a), np.cos(e)*np.sin(a), np.sin(e)]); r = np.array([-np.sin(a), np.cos(a), 0]); u = np.cross(d, r)
    T = [t for t in T if t[1][1] < .5 and (not filt or filt(t))]; V = np.array([t[0] for t in T]); C = np.array([t[1][0] for t in T]); X, Y, Z = V@r, V@u, V@d
    k = min(br/(X.max()-X.min()), ho/(Y.max()-Y.min()))*.95; px = (X-(X.max()+X.min())/2)*k+br/2; py = ho/2-(Y-(Y.max()+Y.min())/2)*k
    n = np.cross(V[:, 1]-V[:, 0], V[:, 2]-V[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; li = .55+.45*np.abs(n@np.array([.3, -.5, .8])/np.linalg.norm([.3, -.5, .8]))
    zb = np.full((ho, br), -1e9); img = np.ones((ho, br, 3))
    for q, w, z, c, l in zip(px, py, Z, C, li):
        x0, x1, y0, y1 = max(int(q.min()), 0), min(int(q.max())+1, br-1), max(int(w.min()), 0), min(int(w.max())+1, ho-1)
        if x1 < x0 or y1 < y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1+1), np.arange(y0, y1+1)); D = (w[1]-w[2])*(q[0]-q[2])+(q[2]-q[1])*(w[0]-w[2])
        if abs(D) < 1e-9: continue
        A = ((w[1]-w[2])*(gx-q[2])+(q[2]-q[1])*(gy-w[2]))/D; B = ((w[2]-w[0])*(gx-q[2])+(q[0]-q[2])*(gy-w[2]))/D; G = 1-A-B; m = (A >= -1e-6) & (B >= -1e-6) & (G >= -1e-6); zz = A*z[0]+B*z[1]+G*z[2]; sub = zb[y0:y1+1, x0:x1+1]; m &= zz > sub; sub[m] = zz[m]; img[y0:y1+1, x0:x1+1][m] = c*l
    Image.fromarray((img*255).clip(0, 255).astype("uint8")).resize((br//2*1, ho//2*1) if False else (br, ho)).save(datei); return datei
def alle():
    A = dreiecke(pfad("modell", "EFH_Architektur.ifc")); G = dreiecke(pfad("modell", "EFH_TGA.ifc"))
    innen = lambda t: t[0][:, 0].min() > -1 and t[0][:, 0].max() < 17 and t[0][:, 1].min() > -1 and t[0][:, 1].max() < 11.5
    offen = lambda t: t[2] not in ("Dachdecke", "Attika", "Decke über KG", "Gefälledämmung Dach (i. M.)", "Dachabdichtung") and not t[2].startswith(("WDVS", "Perimeterdämmung Wand"))
    o = pfad("pruefung", "bilder", "x"); o = o[:-1]
    return [zeichne(A, o+"3d_aussen.png", -55, 28), zeichne(G, o+"3d_tga.png", -50, 38, filt=lambda t: innen(t) and "PV" not in t[2] and "Dachabd" not in t[2]), zeichne([t for t in A if offen(t) and t[0][:, 2].max() < -.3]+[t for t in G if innen(t) and t[0][:, 2].max() < -.2 and "FBH" not in t[2]], o+"3d_technik.png", -65, 48, filt=innen)]
if __name__ == "__main__": print(alle())
