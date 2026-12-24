"""IFC4-Modelle Architektur und TGA aus derselben Datenbasis wie die Pläne."""
import math, uuid, hashlib, ifcopenshell, ifcopenshell.guid
import ifcopenshell.util.element as ue
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from .haus import *
from .basis import *
from .netz import *
from .koordination import DB
from .armaturen import ARM
from .ausstattung import SAN, EI
from .abwasser import ERDLTG, SW_SCHACHT, RIG, TA, RW
from .fbh import KR
from .elektro import PVM, PV
ST = {"KG": OKFF["KG"], "EG": 0.0, "DA": OK_DD}
class M:
    def __init__(s, name, titel):
        s.f = f = ifcopenshell.file(schema="IFC4"); s.name = name; s.n = 0; s.rel = {}; s.mat = {}; s.ps = {}; s.sty = {}
        f.header.file_name.name = name; f.header.file_name.author = [PROJEKT["planer"]]; f.header.file_description.description = ["ViewDefinition [ReferenceView_V1.2]"]; f.header.file_name.originating_system = "planung/ifc.py (IfcOpenShell)"
        p = f.createIfcPerson(FamilyName="Musterplanung"); o = f.createIfcOrganization(Name="Musterplanung (KI-erstellt)"); po = f.createIfcPersonAndOrganization(p, o); ap = f.createIfcApplication(o, "1.0", "planung/ifc.py", "efh-planung"); s.oh = f.createIfcOwnerHistory(po, ap, None, "ADDED", None, None, None, 1798070400)
        U = lambda t, n, pr=None: f.createIfcSIUnit(None, t, pr, n)
        un = f.createIfcUnitAssignment([U("LENGTHUNIT", "METRE"), U("AREAUNIT", "SQUARE_METRE"), U("VOLUMEUNIT", "CUBIC_METRE"), U("PLANEANGLEUNIT", "RADIAN"), U("MASSUNIT", "GRAM", "KILO"), U("TIMEUNIT", "SECOND"), U("THERMODYNAMICTEMPERATUREUNIT", "DEGREE_CELSIUS"), U("POWERUNIT", "WATT"), U("PRESSUREUNIT", "PASCAL")])
        s.o0 = f.createIfcCartesianPoint((0., 0., 0.)); s.z = f.createIfcDirection((0., 0., 1.)); s.x = f.createIfcDirection((1., 0., 0.)); s.ax0 = f.createIfcAxis2Placement3D(s.o0, s.z, s.x)
        ctx = f.createIfcGeometricRepresentationContext(None, "Model", 3, 1e-5, s.ax0, f.createIfcDirection((0., 1., 0.)))
        s.body = f.createIfcGeometricRepresentationSubContext("Body", "Model", None, None, None, None, ctx, None, "MODEL_VIEW", None)
        s.prj = f.createIfcProject(s.g("PRJ"), s.oh, PROJEKT["name"], titel, None, None, "LPH 5", [ctx], un)
        s.site = f.createIfcSite(s.g("SITE"), s.oh, "Grundstück (fiktiv)", None, None, s.pl(None, 0), None, None, "ELEMENT", None, None, NN+GOK)
        s.bldg = f.createIfcBuilding(s.g("BLD"), s.oh, "EFH", None, None, s.pl(s.site.ObjectPlacement, 0), None, None, "ELEMENT", NN, NN+GOK)
        s.st = {k: f.createIfcBuildingStorey(s.g("ST"+k), s.oh, {"KG": "Kellergeschoss", "EG": "Erdgeschoss", "DA": "Dach"}[k], None, None, s.pl(s.bldg.ObjectPlacement, z), None, None, "ELEMENT", z) for k, z in ST.items()}
        for a, b in ((s.prj, [s.site]), (s.site, [s.bldg]), (s.bldg, list(s.st.values()))): f.createIfcRelAggregates(s.g("AG"+a.GlobalId), s.oh, None, None, a, b)
    def g(s, key):
        return ifcopenshell.guid.compress(uuid.uuid5(uuid.NAMESPACE_URL, s.name+str(key)).hex)
    def pt(s, p): return s.f.createIfcCartesianPoint(tuple(float(round(q, 6)) for q in p))
    def di(s, p): return s.f.createIfcDirection(tuple(float(q) for q in p))
    def pl(s, rel, z): return s.f.createIfcLocalPlacement(rel, s.f.createIfcAxis2Placement3D(s.pt((0, 0, z)), None, None))
    # ---- Geometrie (absolute Koordinaten; dz = Geschosshöhe wird abgezogen)
    def prisma(s, P, z0, h, dz):
        out = []
        for p in ([P] if isinstance(P, Polygon) else P.geoms):
            p = orient(p); kv = lambda r: s.f.createIfcPolyline([s.pt(q) for q in list(r.coords)[:-1]]+[s.pt(r.coords[0])]); hs = [kv(r) for r in p.interiors]
            pr = s.f.createIfcArbitraryProfileDefWithVoids("AREA", None, kv(p.exterior), hs) if hs else s.f.createIfcArbitraryClosedProfileDef("AREA", None, kv(p.exterior))
            out.append(s.f.createIfcExtrudedAreaSolid(pr, s.f.createIfcAxis2Placement3D(s.pt((0, 0, z0-dz)), None, None), s.z, float(h)))
        return out
    def zyl(s, a, b, r, dz, ri=None, ov=None):
        v = [q-p for p, q in zip(a, b)]; l = math.dist(a, b); v = [q/l for q in v]; x = (1, 0, 0) if abs(v[2]) > .9 else (0, 0, 1)
        pr = s.f.createIfcCircleHollowProfileDef("AREA", None, None, float(r), float(r-ri)) if ri else s.f.createIfcCircleProfileDef("AREA", None, None, float(r))
        if ov: pr = s.f.createIfcRectangleProfileDef("AREA", None, None, *ov)
        return s.f.createIfcExtrudedAreaSolid(pr, s.f.createIfcAxis2Placement3D(s.pt((a[0], a[1], a[2]-dz)), s.di(v), s.di(x)), s.z, float(l))
    def disk(s, P, r, dz): return s.f.createIfcSweptDiskSolid(s.f.createIfcPolyline([s.pt((x, y, z-dz)) for x, y, z in P]), float(r), None, None, None)
    def farbe(s, it, rgb, t=0.):
        k = (rgb, t)
        if k not in s.sty: s.sty[k] = s.f.createIfcSurfaceStyle(None, "BOTH", [s.f.createIfcSurfaceStyleRendering(s.f.createIfcColourRgb(None, *[c/255 for c in rgb]), float(t), None, None, None, None, None, None, "NOTDEFINED")])
        for i in it: s.f.createIfcStyledItem(i, [s.sty[k]], None)
    def el(s, cls, name, geo, st, desc=None, tag=None, typ=None, rgb=None, trans=0., mat=None, ps=None, objt=None, art="SweptSolid", key=None, **kw):
        s.n += 1; f = s.f
        if rgb: s.farbe(geo, rgb, trans)
        rep = f.createIfcProductDefinitionShape(None, None, [f.createIfcShapeRepresentation(s.body, "Body", art, geo)]) if geo else None
        e = f.create_entity(cls, GlobalId=s.g(key or (cls, name, tag, s.n)), OwnerHistory=s.oh, Name=name, Description=desc, ObjectType=objt, ObjectPlacement=s.pl(s.st[st].ObjectPlacement, 0) if st else s.pl(s.site.ObjectPlacement, 0), Representation=rep)
        if hasattr(e, "Tag"): e.Tag = tag
        if typ: e.PredefinedType = typ
        for k, v in kw.items(): setattr(e, k, v)
        if cls not in ("IfcOpeningElement", "IfcSpace"): s.rel.setdefault(st or "SITE", []).append(e)
        if mat: s.mat.setdefault(mat, []).append(e)
        if ps:
            for n, d in ps.items(): s.pset(e, n, d)
        return e
    def pset(s, e, n, d):
        P = []
        for k, v in d.items():
            if v is None: continue
            t = "IfcBoolean" if isinstance(v, bool) else "IfcReal" if isinstance(v, (int, float)) or hasattr(v, "dtype") else "IfcText"
            P.append(s.f.createIfcPropertySingleValue(k, None, s.f.create_entity(t, float(v) if t == "IfcReal" else v), None))
        s.f.createIfcRelDefinesByProperties(s.g(("PS", e.GlobalId, n)), s.oh, None, None, [e], s.f.createIfcPropertySet(s.g(("P", e.GlobalId, n)), s.oh, n, None, P))
    def menge(s, e, n, d):
        Q = [s.f.create_entity("IfcQuantity"+t, Name=k, **{t+"Value": float(v)}) for k, (t, v) in d.items()]
        s.f.createIfcRelDefinesByProperties(s.g(("QR", e.GlobalId, n)), s.oh, None, None, [e], s.f.createIfcElementQuantity(s.g(("Q", e.GlobalId, n)), s.oh, n, None, None, Q))
    def void(s, e, o): s.f.createIfcRelVoidsElement(s.g(("V", o.GlobalId)), s.oh, None, None, e, o)
    def fill(s, o, e): s.f.createIfcRelFillsElement(s.g(("F", o.GlobalId)), s.oh, None, None, o, e)
    def ende(s):
        f = s.f
        for k, L in s.rel.items(): f.createIfcRelContainedInSpatialStructure(s.g(("C", k)), s.oh, None, None, L, s.site if k == "SITE" else s.st[k])
        for m, L in s.mat.items(): f.createIfcRelAssociatesMaterial(s.g(("M", m)), s.oh, None, None, L, f.createIfcMaterial(m))
        p = pfad("modell", s.name); f.write(p); return p
def architektur():
    m = M("EFH_Architektur.ifc", "Architekturmodell EG + KG"); GR = (200, 200, 200)
    W_ = {}
    for w in WAENDE:
        dz = ST[w.g]
        W_[w.id] = e = m.el("IfcWall", w.id, m.prisma(w.poly, w.z0, w.z1-w.z0, dz), w.g, typ="SOLIDWALL", rgb=GR if w.mat == B else (230, 225, 210), mat=w.mat, tag=w.id, ps={"Pset_WallCommon": {"IsExternal": w.typ == "AW", "LoadBearing": w.typ != "NT", "Reference": w.id}})
        m.menge(e, "Qto_WallBaseQuantities", {"Width": ("Length", w.d), "Height": ("Length", w.z1-w.z0), "Length": ("Length", max(w.x1-w.x0, w.y1-w.y0))})
    for o in OEFFNUNGEN:
        w = o.w; dz = ST[w.g]; r = box(*o.rect); bx = box(o.rect[0]-(.02 if w.richtung == "y" else 0), o.rect[1]-(.02 if w.richtung == "x" else 0), o.rect[2]+(.02 if w.richtung == "y" else 0), o.rect[3]+(.02 if w.richtung == "x" else 0)); z0 = OKRD[w.g] if o.br == 0 else o.z0
        v = m.el("IfcOpeningElement", "Öffnung "+o.id, m.prisma(bx, z0, o.z1-z0, dz), w.g, typ="OPENING", tag=o.id); m.void(W_[w.id], v)
        if o.art == "DG": continue
        c = r.centroid; t = r.intersection(box(-1, c.y-.04, 99, c.y+.04) if w.richtung == "x" else box(c.x-.04, -1, c.x+.04, 99)); tuer = o.art in ("HT", "IT")
        ps = {"Pset_DoorCommon" if tuer else "Pset_WindowCommon": {"Reference": o.id, "IsExternal": w.typ == "AW", "ThermalTransmittance": o.uw if w.typ == "AW" else None, "FireRating": "T30-RS (Empfehlung)" if o.id == "T26" else None}, "EFH_Oeffnung": {"Bezeichnung": o.bez, "Rohbaubreite_m": o.b, "Rohbauhoehe_m": o.hoehe, "Bruestung_m": o.br, "Anschlag": o.anschlag}}
        e = m.el("IfcDoor" if tuer else "IfcWindow", o.id, m.prisma(t, o.z0, o.hoehe, dz), w.g, desc=o.bez, typ="DOOR" if tuer else "WINDOW", rgb=(150, 110, 70) if tuer else (150, 200, 230), trans=0. if tuer else .5, tag=o.id, ps=ps, OverallHeight=float(o.hoehe), OverallWidth=float(o.b)); m.fill(v, e)
    # Decken, Bodenplatte, Dach
    a0 = box(0, 0, W, D); gr = box(GRUBE["x0"], GRUBE["y0"], GRUBE["x1"], GRUBE["y1"])
    bp = m.el("IfcSlab", "Bodenplatte", m.prisma(a0.difference(gr), UK_BP, BP, ST["KG"])+m.prisma(gr, UK_BP-GRUBE["t"], BP, ST["KG"])+m.prisma(gr.buffer(.25, join_style=2).difference(gr), UK_BP-GRUBE["t"], GRUBE["t"], ST["KG"]), "KG", typ="BASESLAB", rgb=GR, mat="Stahlbeton C25/30", ps={"Pset_SlabCommon": {"LoadBearing": True, "IsExternal": True}})
    dk = m.el("IfcSlab", "Decke über KG", m.prisma(a0.difference(DECKENLOCH), UKD["KG"], D_KG, ST["KG"]), "KG", typ="FLOOR", rgb=GR, mat="Stahlbeton C25/30", ps={"Pset_SlabCommon": {"LoadBearing": True, "IsExternal": False}}, tag="DK")
    da = m.el("IfcSlab", "Dachdecke", m.prisma(a0, UKD["EG"], D_EG, 0), "EG", typ="ROOF", rgb=GR, mat="Stahlbeton C25/30", ps={"Pset_SlabCommon": {"LoadBearing": True, "IsExternal": True}}, tag="DA")
    m.el("IfcSlab", "Sauberkeitsschicht", m.prisma(a0.buffer(.30, join_style=2).difference(gr.buffer(.25, join_style=2)), UK_AUSH, SAUB, ST["KG"])+m.prisma(gr.buffer(.25, join_style=2), UK_AUSH-GRUBE["t"], SAUB, ST["KG"]), "KG", typ="USERDEFINED", objt="Sauberkeitsschicht", rgb=(180, 170, 160), mat="Beton C8/10")
    at = a0.difference(box(.175, .175, W-.175, D-.175)); at_ = m.el("IfcWall", "Attika", m.prisma(at, OK_DD, OK_ATT-OK_DD-.03, OK_DD), "DA", typ="PARAPET", rgb=GR, mat="Stahlbeton C25/30")
    for n, s_, a_, b_, h_, uk, zw in ATT_OEFF:
        r = box(a_-b_/2, -.02, a_+b_/2, .195) if s_ == "S" else box(-.02, a_-b_/2, .195, a_+b_/2) if s_ == "W" else box(W-.195, a_-b_/2, W+.02, a_+b_/2); m.void(at_, m.el("IfcOpeningElement", "Aussparung "+n, m.prisma(r, uk, h_, OK_DD), "DA", desc=zw, typ="OPENING", tag=n))
    q = PODEST_W; m.el("IfcSlab", "Austrittspodest F05", m.prisma(box(q["x0"], q["y0"], q["x1"], q["y1"]), GOK, q["ok"]-GOK, 0)+m.prisma(box(q["x0"]-q["stufe"], q["y0"], q["x0"], q["y1"]), GOK, .14, 0), "EG", typ="USERDEFINED", objt="Podest", rgb=(190, 185, 175), mat="Betonwerkstein")
    CV = lambda n, P, z0, h, st, typ, mt, c: m.el("IfcCovering", n, m.prisma(P, z0, h, ST[st]), st, typ=typ, rgb=c, mat=mt)
    oe = lambda g, ein=0: unary_union([box(o.rect[0]-.5, o.rect[1]-.5, o.rect[2]+.5, o.rect[3]+.5).intersection(box(-9, o.rect[1], 99, o.rect[3]) if o.w.richtung == "y" else box(o.rect[0], -9, o.rect[2], 99)) for o in oeff(g) if o.w.typ == "AW"])
    zz = sorted({0., OK_ATT-.03}|{z for o in oeff("EG") if o.w.typ == "AW" for z in (max(o.z0, 0.), o.z1)})
    for i, (u, v) in enumerate(zip(zz, zz[1:])):
        P = aussen("EG").difference(a0)
        for o in oeff("EG"):
            if o.w.typ == "AW" and o.z0 <= u+1e-6 and o.z1 >= v-1e-6: q = o.rect; P = P.difference(box(q[0]-(.5 if o.w.richtung == "y" else 0), q[1]-(.5 if o.w.richtung == "x" else 0), q[2]+(.5 if o.w.richtung == "y" else 0), q[3]+(.5 if o.w.richtung == "x" else 0)))
        CV(f"WDVS Zone {i+1}", P, u, v-u, "EG", "INSULATION", "Mineralwolle WLS 035, 18 cm, mit Putz", (240, 235, 215))
    ls = [o for o in oeff("KG") if o.w.typ == "AW"]; P0 = aussen("KG").difference(a0); zz = sorted({UK_BP, 0.}|{z for o in ls for z in (o.z0, o.z1)})
    for i, (u, v) in enumerate(zip(zz, zz[1:])):
        P = P0
        for o in ls:
            if o.z0 <= u+1e-6 and o.z1 >= v-1e-6: q = o.rect; y = o.w.richtung == "y"; P = P.difference(box(q[0]-(.5 if y else 0), q[1]-(0 if y else .5), q[2]+(.5 if y else 0), q[3]+(0 if y else .5)))
        CV(f"Perimeterdämmung Wand Zone {i+1}", P, u, v-u, "KG", "INSULATION", "XPS 036, 12 cm", (150, 190, 220))
    CV("Perimeterdämmung Bodenplatte", a0.buffer(.13, join_style=2).difference(gr.buffer(.25, join_style=2)), UK_BP-XPS_BP, XPS_BP, "KG", "INSULATION", "XPS 300 036, 12 cm", (150, 190, 220))
    CV("Perimeterdämmung unter Vertiefung Hebeanlage", gr.buffer(.25, join_style=2), UK_BP-GRUBE["t"]-XPS_BP, XPS_BP, "KG", "INSULATION", "XPS 300 036, 12 cm", (150, 190, 220))
    CV("Gefälledämmung Dach (i. M.)", box(.175, .175, W-.175, D-.175), OK_DD, .235, "DA", "INSULATION", "PIR 023, i. M. 23,5 cm", (245, 225, 160)); CV("Dachabdichtung", box(.175, .175, W-.175, D-.175), OK_DD+.235, .01, "DA", "MEMBRANE", "Bitumenbahnen 2-lagig", (60, 60, 60))
    for r in RAEUME:
        P = r.fertig.difference(DECKENLOCH) if r.nr == "E03" else r.fertig
        for n, z, h, mt in (("Dämmung", 0, AUFBAU[r.g]-.08, "EPS DEO/DES 035"), ("Estrich", AUFBAU[r.g]-.08, .066, "Zementestrich CT-F4"), ("Belag", AUFBAU[r.g]-.014, .014, r.belag)): CV(f"{n} {r.nr}", P, OKRD[r.g]+z, h, r.g, "FLOORING", mt, (210, 200, 190))
        e = m.el("IfcSpace", r.nr, m.prisma(r.fertig, OKFF[r.g], r.lh, ST[r.g]), r.g, typ="INTERNAL", LongName=r.name, rgb=(200, 220, 255), trans=.8, ps={"Pset_SpaceCommon": {"Reference": r.nr, "IsExternal": False}, "EFH_Raum": {"DIN277": r.nutz, "Norm_Innentemperatur_C": r.ti, "Belag": r.belag, "Zuluft_m3h": r.zul, "Abluft_m3h": r.abl}})
        m.menge(e, "Qto_SpaceBaseQuantities", {"NetFloorArea": ("Area", r.nrf), "NetVolume": ("Volume", r.vol), "Height": ("Length", r.lh)}); m.f.createIfcRelAggregates(m.g(("SP", r.nr)), m.oh, None, None, m.st[r.g], [e])
    CV("Schutz- und Auflastplatte Grube Hebeanlage", gr.buffer(-.01, join_style=2), OKRD["KG"]-GRUBE["t"]+.01, GRUBE["est"]-.01, "KG", "FLOORING", "Beton C25/30 bewehrt, 8 cm", (190, 190, 185))
    # Treppe
    t = TREPPE; g = []
    for i in range(1, t["n1"]): y = t["y0"]+(i-1)*AUFTR; g += m.prisma(box(t["x0"]+t["fuge"], y, t["x0"]+t["fuge"]+t["lauf_b"], y+AUFTR), OKFF["KG"]+max(0, i*STEIG-.35), min(i*STEIG, .35), ST["KG"])
    g += m.prisma(box(t["x0"]+t["fuge"], t["y0"], t["x0"]+t["fuge"]+t["lauf_b"], t["y0"]+.25), OKRD["KG"]+.02, OKFF["KG"]-OKRD["KG"]-.02, ST["KG"])
    g += m.prisma(box(t["x0"], t["podest_y"], t["x1"], D-.25), OKFF["KG"]+9*STEIG-.20, .20, ST["KG"])
    for i in range(1, t["n2"]): y = t["podest_y"]-i*AUFTR; g += m.prisma(box(t["x1"]-t["fuge"]-t["lauf_b"], y, t["x1"]-t["fuge"], y+AUFTR), OKFF["KG"]+(9+i)*STEIG-.35, .35, ST["KG"])
    m.el("IfcStair", "Treppe KG–EG", g, "KG", typ="HALF_TURN_STAIR", rgb=(190, 190, 185), mat="Stahlbeton-Fertigteil", ps={"Pset_StairCommon": {"NumberOfRiser": STUFEN, "NumberOfTreads": STUFEN-2, "RiserHeight": STEIG, "TreadLength": AUFTR}})
    for v in VORWAND: m.el("IfcWall", "Vorwand "+v[6], m.prisma(box(*v[1:5]), OKRD[v[0]], v[5]-OKRD[v[0]]+OKFF[v[0]], ST[v[0]]), v[0], typ="PLUMBINGWALL", rgb=(210, 225, 210), mat="Trockenbau-Vorwand")
    # Durchbrüche
    for d in DB:
        z = d.get("z")
        if d["wo"] == "W":
            w = WAND[d["bt"]]; h, b_ = d["h"]/2, d["b"]/2
            if d["art"] == "Kernbohrung": geo = [m.zyl((d["x"], w.y0-.02, z), (d["x"], w.y1+.02, z), b_, ST[w.g]) if w.richtung == "x" else m.zyl((w.x0-.02, d["y"], z), (w.x1+.02, d["y"], z), b_, ST[w.g])]
            else: geo = m.prisma(box(d["x"]-b_, w.y0-.02, d["x"]+b_, w.y1+.02) if w.richtung == "x" else box(w.x0-.02, d["y"]-b_, w.x1+.02, d["y"]+b_), z-h, d["h"], ST[w.g])
            tr, st = W_[d["bt"]], w.g
        else:
            z0, z1, tr, st = (UKD["KG"], OKRD["EG"], dk, "KG") if d["bt"] == "DK" else (UKD["EG"], OK_DD, da, "EG"); 
            geo = [m.zyl((d["x"], d["y"], z0-.02), (d["x"], d["y"], z1+.02), d["b"]/2, ST[st])] if d["art"] == "Kernbohrung" else m.prisma(box(d["x"]-d["b"]/2, d["y"]-d["h"]/2, d["x"]+d["b"]/2, d["y"]+d["h"]/2), z0-.02, z1-z0+.04, ST[st])
        v = m.el("IfcOpeningElement", d["nr"], geo, st, typ="OPENING", tag=d["nr"], ps={"Pset_OpeningElementCommon": {"Purpose": "Durchbruch TGA"}, "EFH_Durchbruch": {"Nr": d["nr"], "Art": d["art"], "Breite_m": d["b"], "Hoehe_m": d["h"], "Gewerk": d["gw"], "Leitungen": ", ".join(d["ltg"]), "Freigabe_TWP": "ausstehend"}}); m.void(tr, v)
    return m.ende(), m
GK = {"KWL": ("IfcUnitaryEquipment", "AIRHANDLER"), "SD-ZUL": ("IfcDuctSilencer", "RECTANGULAR"), "SD-ABL": ("IfcDuctSilencer", "RECTANGULAR"), "VT-ZUL": ("IfcDuctFitting", "JUNCTION"), "VT-ABL": ("IfcDuctFitting", "JUNCTION"), "SPW": ("IfcTank", "STORAGE"), "PUF": ("IfcTank", "STORAGE"), "VB": ("IfcPipeFitting", "JUNCTION"), "PG1": ("IfcPump", "CIRCULATOR"), "PG2": ("IfcPump", "CIRCULATOR"), "ZP": ("IfcPump", "CIRCULATOR"),
      "MEH": ("IfcSpaceHeater", "USERDEFINED"), "MAG": ("IfcTank", "EXPANSION"), "REF": ("IfcTank", "PRESSUREVESSEL"), "HWS": ("IfcInterceptor", "USERDEFINED"), "WZ": ("IfcFlowMeter", "WATERMETER"), "HEB": ("IfcPump", "USERDEFINED"), "HKV-EG": ("IfcPipeFitting", "JUNCTION"), "HKV-KG": ("IfcPipeFitting", "JUNCTION"), "ZS": ("IfcElectricDistributionBoard", "CONSUMERUNIT"), "WR": ("IfcTransformer", "INVERTER"), "BAT": ("IfcElectricFlowStorageDevice", "BATTERY")}
SG = {"HV": "HEATING", "HR": "HEATING", "PWC": "DOMESTICCOLDWATER", "PWH": "DOMESTICHOTWATER", "PWH-C": "DOMESTICHOTWATER", "SW": "SEWAGE", "SWD": "SEWAGE", "KON": "DRAINAGE", "ENT": "VENT", "ZUL": "VENTILATION", "ABL": "VENTILATION", "AUL": "VENTILATION", "FOL": "VENTILATION", "ELT": "ELECTRICAL", "RW": "RAINWATER"}
def _kurz(P, r):
    """Segmente zwischen Bögen: Bogenpunkte 1,5·da vor/nach der Ecke"""
    S, F = [], []; P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i-1]) > 1e-4]; k = [0.]*len(P)
    for i in range(1, len(P)-1): k[i] = min(1.5*2*r, math.dist(P[i-1], P[i])*.45, math.dist(P[i], P[i+1])*.45)
    at = lambda a, b, d: tuple(a[j]+(b[j]-a[j])*d/math.dist(a, b) for j in range(3))
    for i in range(len(P)-1): S.append((at(P[i], P[i+1], k[i]), at(P[i+1], P[i], k[i+1])))
    for i in range(1, len(P)-1): F.append((at(P[i], P[i-1], k[i]), P[i], at(P[i], P[i+1], k[i])))
    return S, F
def tga():
    m = M("EFH_TGA.ifc", "TGA-Modell Heizung, Kälte, Trinkwasser, Entwässerung, Lüftung, Elektro"); sysm = {}
    for l in LEITUNGEN:
        gw, nm, c = SYS[l.sys]; luft = gw == "L"; el = gw == "E"; st0 = lambda z: "KG" if z < -.2 else "EG" if z < 2.8 else "DA"; S, F = _kurz(l.pts, l.da/2)
        cl = ("IfcCableCarrierSegment", "CONDUITSEGMENT", "IfcCableCarrierFitting", "BEND") if el else ("IfcDuctSegment", "RIGIDSEGMENT", "IfcDuctFitting", "BEND") if luft else ("IfcPipeSegment", "RIGIDSEGMENT", "IfcPipeFitting", "BEND")
        ps = {"EFH_Leitung": {"Nr": l.id, "System": nm, "Dimension": DIM[l.dim][2], "Material": DIM[l.dim][3], "Aussendurchmesser_m": l.da, "Innendurchmesser_m": l.di, "Daemmung_m": l.iso, "Volumenstrom": l.v or None, "Laenge_gesamt_m": l.L, "von": l.von, "nach": l.nach}}
        for i, (a, b) in enumerate(S):
            st = st0(min(a[2], b[2])); dz = ST[st]; lh = math.dist(a[:2], b[:2]); J = abs(a[2]-b[2])/lh if lh > .05 else None
            e = m.el(cl[0], f"{l.id}.{i+1}", [m.zyl(a, b, l.da/2, dz)], st, desc=nm, typ=cl[1], rgb=c, mat=DIM[l.dim][3], tag=l.id, ps={**ps, "EFH_Lage": {"RA_Anfang_m": a[2], "RA_Ende_m": b[2], "UK_m": min(a[2], b[2])-l.r, "Gefaelle_Prozent": J*100 if J is not None and J < .2 else None}}); m.menge(e, "Qto_PipeSegmentBaseQuantities" if cl[0] == "IfcPipeSegment" else "Qto_Segment", {"Length": ("Length", math.dist(l.pts[i], l.pts[i+1]) if len(S) == len(l.pts)-1 else math.dist(a, b))}); sysm.setdefault(l.sys, []).append(e)
            if l.iso > 0: sysm[l.sys].append(m.el("IfcCovering", f"Dämmung {l.id}.{i+1}", [m.zyl(a, b, l.r, dz, ri=l.da/2)], st, typ="INSULATION", rgb=c, trans=.75, tag=l.id, ps={"EFH_Daemmung": {"Dicke_m": l.iso}}))
        for i, p in enumerate(F):
            st = st0(p[1][2]); sysm.setdefault(l.sys, []).append(m.el(cl[2], f"{l.id} Bogen {i+1}", [m.disk(p, l.da/2, ST[st])], st, typ=cl[3], rgb=c, tag=l.id, mat=DIM[l.dim][3], art="AdvancedSweptSolid"))
    for g_ in GERAETE:
        x0, y0, z0, x1, y1, z1 = g_.box; st = "KG" if z0 < -.2 else "EG"; cl, ty = GK[g_.id]
        geo = [m.zyl(((x0+x1)/2, (y0+y1)/2, z0), ((x0+x1)/2, (y0+y1)/2, z1), (x1-x0)/2, ST[st])] if g_.rund else m.prisma(box(x0, y0, x1, y1), z0, z1-z0, ST[st])
        e = m.el(cl, f"{g_.pos} {g_.name}", geo, st, desc=g_.typ, typ=ty, objt=g_.name, rgb=(170, 180, 190), tag=g_.pos, ps={"Pset_ManufacturerTypeInformation": {"ModelLabel": g_.typ}, "EFH_Geraet": {"Position": g_.pos, "UK_ueber_OKFF_m": z0-OKFF[st], "Bemerkung": g_.bem or None}}); sysm.setdefault({"H": "HV", "T": "PWC", "A": "SW", "L": "ZUL", "E": "ELT"}[g_.gw], []).append(e)
    q = WPA; sysm["HV"].append(m.el("IfcUnitaryEquipment", "H01 Wärmepumpe Außeneinheit", m.prisma(box(q["x0"], q["y0"], q["x0"]+q["b"], q["y0"]+q["t"]), q["z0"], q["h"], 0), "EG", desc="Vaillant aroTHERM plus VWL 35/8.1 A 230 V", typ="USERDEFINED", objt="Luft/Wasser-Wärmepumpe R290", rgb=(120, 130, 140), tag="H01"))
    for a in ARM:
        p = a["p"]; st = "KG" if p[2] < -.2 else "EG"; l = LTG[a["l"]]; r = max(l.da*.8, .02); cl, ty = {"RV": ("IfcValve", "CHECK"), "TF": ("IfcSensor", "TEMPERATURESENSOR"), "TW": ("IfcSensor", "TEMPERATURESENSOR"), "SF": ("IfcFilter", "STRAINER"), "SGR": ("IfcValve", "SAFETYCUTOFF"), "ENT": ("IfcValve", "AIRRELEASE"), "KFE": ("IfcValve", "DRAWOFFCOCK"), "REI": ("IfcPipeFitting", "USERDEFINED")}.get(a["art"], ("IfcValve", "ISOLATING"))
        sysm[l.sys].append(m.el(cl, f"{a['pos']} {a['name']}", m.prisma(box(p[0]-r, p[1]-r, p[0]+r, p[1]+r), p[2]-r, 2*r, ST[st]), st, desc=a["bem"], typ=ty, objt=a["name"], rgb=(230, 180, 0), tag=a["pos"], ps={"EFH_Armatur": {"Position": a["pos"], "Nennweite": a["dn"], "Leitung": a["l"]}}))
    for s_ in SAN:
        st = "EG" if s_["raum"][0] == "E" else "KG"; h = max(s_["ok"], .02); ty = {"WC": "WCSEAT", "WT": "WASHHANDBASIN", "Dusche": "SHOWER", "Wanne": "BATH"}.get(s_["art"], "SINK"); z0 = OKFF[st] if ty in ("BATH", "SHOWER", "SINK") else OKFF[st]+max(0, h-.36 if ty == "WCSEAT" else h-.14)
        m.el("IfcSanitaryTerminal", f"{s_['id']} {s_['name']}", m.prisma(box(*s_["r"]), z0, OKFF[st]+h-z0, ST[st]), st, typ=ty, rgb=(245, 245, 245), tag=s_["id"], ps={"EFH_Sanitaer": {"PWC": s_["kw"], "PWH": s_["ww"], "Abwasser": s_["sw"], "Montage": s_["el"]}})
    for k in KR:
        z = OKFF[k["g"]]-.080+.008; e = m.el("IfcPipeSegment", f"FBH {k['id']}", [m.disk([(x, y, z) for x, y in k["geo"]], .008, ST[k["g"]])], k["g"], typ="FLEXIBLESEGMENT", rgb=(255, 90, 60), art="AdvancedSweptSolid", tag=k["id"], mat="PE-Xa 16 x 2,0 (Uponor Klett)", ps={"EFH_Heizkreis": {"Kreis": k["id"], "Raum": k["r"].nr, "Verlegeabstand_m": k["T"], "Laenge_m": k["L"], "Volumenstrom_l_h": k["V"]*1000, "Einstellwert_l_min": k["lmin"], "Druckverlust_Pa": k["dpk"]}}); sysm["HV"].append(e)
    for n, sy, P, t in ERDLTG:
        r = {"DN 150": .08, "DN 100": .055, "DN 125": .0625, "DN 80 ": .045}[t[:6]]; sysm.setdefault(sy, []).append(m.el("IfcPipeSegment", n, [m.zyl(a, b, r, 0) for a, b in zip(P, P[1:])], None, desc=t, typ="RIGIDSEGMENT", rgb=(120, 70, 20) if sy != "RW" else (0, 90, 160), tag=n, mat=t[6:].strip()))
    s_ = SW_SCHACHT; m.el("IfcDistributionChamberElement", "Kontrollschacht DN 800", [m.zyl((s_["x"], s_["y"], s_["sohle"]-.15), (s_["x"], s_["y"], s_["ds"]), .4, 0)], None, typ="INSPECTIONCHAMBER", rgb=(180, 180, 180)); R_ = RIG; m.el("IfcTank", "Rigole", m.prisma(box(R_["x0"], R_["y0"], R_["x0"]+R_["l"], R_["y0"]+R_["b"]), R_["ok"]-R_["h"], R_["h"], 0), None, typ="USERDEFINED", objt="Kunststoffkörperrigole", rgb=(0, 120, 180), trans=.5)
    for i, p in enumerate(PVM): m.el("IfcSolarDevice", f"PV-Modul {i+1}", m.prisma(box(p[0], p[1], p[0]+p[2], p[1]+p[3]), 3.30, .15, OK_DD), "DA", desc="Trina TSM-NEG9R.28 445 W, 10° "+p[4], typ="SOLARPANEL", rgb=(30, 50, 110), tag=f"PV{i+1:02d}")
    for i, (rm, art, x, y, h, sk) in enumerate(EI):
        g0 = rm[0] == "E" and rm[1:3].isdigit(); st = "EG" if g0 else "KG"
        if rm not in RAUM: continue
        z = UKD[st]-.03 if h == 0 else OKFF[st]+h; cl, ty = ("IfcLightFixture", "POINTSOURCE") if art == "L" else ("IfcSensor", "SMOKESENSOR") if art == "RWM" else ("IfcSwitchingDevice", "TOGGLESWITCH") if art in ("W", "RF") else ("IfcSensor", "TEMPERATURESENSOR") if art == "TH" else ("IfcOutlet", "POWEROUTLET")
        m.el(cl, f"{rm} {art} {i+1}", m.prisma(box(x-.04, y-.04, x+.04, y+.04), z-.03, .06, ST[st]), st, typ=ty, rgb=(90, 90, 90), ps={"EFH_Elektro": {"Raum": rm, "Art": art, "Stromkreis": sk}})
    for k, L in sysm.items():
        nm = SYS[k][1] if k in SYS else "Regenwasser"; y = m.f.createIfcDistributionSystem(m.g(("SYS", k)), m.oh, nm, None, None, k, SG[k]); m.f.createIfcRelAssignsToGroup(m.g(("SG", k)), m.oh, None, None, L, None, y); m.f.createIfcRelServicesInSpatialStructure if False else None
    return m.ende(), m
def pruefe(p):
    import ifcopenshell.validate, ifcopenshell.geom, multiprocessing
    f = ifcopenshell.open(p); lg = ifcopenshell.validate.json_logger(); ifcopenshell.validate.validate(f, lg)
    it = ifcopenshell.geom.iterator(ifcopenshell.geom.settings(), f, multiprocessing.cpu_count()); n = 0; leer = []
    if it.initialize():
        while True:
            s = it.get(); n += 1
            if not len(s.geometry.faces): leer.append(s.name)
            if not it.next(): break
    return lg.statements, n, leer, len(f.by_type("IfcElement")), f
if __name__ == "__main__":
    for fn in (architektur, tga):
        p, m = fn(); e, n, leer, ne, f = pruefe(p); print(p, "Elemente", ne, "Geometrien", n, "leer", leer[:5], "Schemafehler", len(e)); print([str(x)[:300] for x in e[:4]])
