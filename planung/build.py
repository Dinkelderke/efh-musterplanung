"""Gesamtlauf: erzeugt alle Lieferteile aus der Datenbasis. Aufruf: python3 -m planung.build [plaene|modell|rechnen|listen|montage|text]"""
import sys, json, glob, os, time
from .basis import pfad, ROOT
def plaene():
    from . import plaene_arch, plaene_detail, plaene_tga, plaene_koord, plaene_schema
    R = []
    for m in (plaene_arch, plaene_detail, plaene_tga, plaene_koord, plaene_schema): R += [r for r in m.alle() if r]
    ok = {r["datei"] for r in R}
    for e in ("pdf", "dxf"):
        for f in glob.glob(pfad("plaene", e, "*."+e)):
            if os.path.basename(f)[:-4] not in ok: os.remove(f); print("veralteter Plan entfernt", f)
    json.dump(R, open(pfad("pruefung", "planindex.json"), "w"), ensure_ascii=False, indent=0, default=str); s = [r["nr"] for r in R if r["koll"] or r["ausser"]]; print("Pläne", len(R), "mit Textüberlagerung oder Text außerhalb:", s); return R
def modell():
    from . import ifc, bild3d
    o = {}
    for n, fn in (("architektur", ifc.architektur), ("tga", ifc.tga)):
        e, k, leer, ne, _ = ifc.pruefe(fn()[0]); o[n] = dict(schemafehler=len(e), geometrien=k, leer=len(leer), elemente=ne)
    json.dump(o, open(pfad("pruefung", "ifcpruefung.json"), "w"), indent=0); print(o); bild3d.alle()
def rechnen():
    from . import buch_var as b
    R = [x() for x in (b.b01, b.b02, b.b03, b.b04, b.b05, b.b06, b.b07, b.b08, b.b09, b.b10, b.b11, b.b12, b.b13)]; json.dump(R, open(pfad("pruefung", "rechenabgleich.json"), "w"), ensure_ascii=False, indent=0, default=str)
def listen():
    from . import listen as l; json.dump(l.alle(), open(pfad("pruefung", "kosten.json"), "w"))
def montage():
    from . import montage as m; m.alle()
def text():
    from . import texte; texte.alle()
if __name__ == "__main__":
    t = sys.argv[1:] or ["plaene", "modell", "rechnen", "listen", "montage", "text"]
    for x in t: a = time.time(); globals()[x](); print("==", x, round(time.time()-a), "s", flush=True)
