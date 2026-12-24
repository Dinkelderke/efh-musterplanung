"""Trinkwasser nach DIN 1988-300 (differenziert) mit Zirkulation (DVGW W 553, Kurzverfahren)."""
import math
from .netz import *
RHO_W, NU_K, NU_W = 999.7, 1.31e-6, .51e-6
VR = {"Spüle": (.07, 1.0), "Geschirrspüler": (.07, .5), "Außenzapfstelle DN 15": (.30, .5), "Badewanne": (.15, 1.0), "Dusche EG": (.15, 1.0), "WC Bad": (.13, .5), "WC EG": (.13, .5),
      "Waschtisch EG Süd": (.07, 1.0), "Waschtisch EG Nord": (.07, 1.0), "Handwaschbecken": (.07, 1.0), "Dusche KG": (.15, 1.0), "Waschtisch KG": (.07, 1.0), "WC KG": (.13, .5), "Waschmaschine": (.15, .5), "Ausguss": (.15, .5)}
END = {"C6": ["Spüle", "Geschirrspüler"], "C7": ["Außenzapfstelle DN 15"], "C9": ["Badewanne"], "C15": ["Dusche EG", "WC Bad"], "C18": ["WC EG"], "C16": ["Handwaschbecken"], "C19": ["Waschtisch EG Süd"], "C20": ["Waschtisch EG Nord"],
       "C12": ["Dusche KG", "Waschtisch KG", "WC KG"], "C13": ["Waschmaschine"], "C17": ["Ausguss"], "W5": ["Spüle"], "W9": ["Badewanne"], "W15": ["Dusche EG"], "W16": ["Waschtisch EG Süd"], "W17": ["Waschtisch EG Nord"], "W12": ["Dusche KG", "Waschtisch KG"], "W13": ["Ausguss"]}
KIND = {"C1": ["C2", "C9"], "C2": ["C3", "C10"], "C3": ["C4", "C11"], "C4": ["C5", "C12"], "C5": ["C6", "C13"], "C6": ["C7"], "C11": ["C15", "C16"], "C15": ["C18"], "C16": ["C19", "C20"], "W16": ["W17"], "C13": ["C17"], "C10": ["W1"], "W1": ["W2", "W9"], "W2": ["W3", "W11"], "W3": ["W4", "W12"], "W4": ["W5", "W13"], "W11": ["W15", "W16"]}
VATER = {k: v for v, ks in KIND.items() for k in ks}
def entnahmen(i): return END.get(i, []) + [x for k in KIND.get(i, []) for x in entnahmen(k)]
def spitze(sv):
    return min(sv, 1.48*sv**.19-.94) if sv > .2 else sv
ZETA_T = {"Bogen": 1.0, "T Abzweig": 1.5, "T Durchgang": .6, "Absperrung": .5}      # Sammelwerte für Verbundrohr-Pressfittings, zu prüfen
from .hydraulik_basis import lam_col
def ts(i):
    l = LTG[i]; e = entnahmen(i); sv = sum(VR[x][0] for x in e)
    warm = i.startswith("W")
    # PWH-Entnahmen zählen am gemeinsamen Strang (C1/C2/C10) nicht doppelt: Mischarmaturen mit VR je Seite
    v = spitze(sv); w = v/1000/(math.pi*l.di**2/4); lam, Re = lam_col(w, l.di, 7e-6, NU_W if warm else NU_K)
    R = lam/l.di*RHO_W*w*w/2; z = l.boegen*1.0 + (1.5 if i in VATER else 0) + (.5 if i in ("C1", "C10", "W1", "C11", "C12", "C13", "W12", "W11", "C6", "W5") else 0)
    return dict(id=i, dim=DIM[l.dim][2], sv=sv, v=v, L=l.L, w=w, R=R, zeta=z, dpr=R*l.L, dpz=z*RHO_W*w*w/2, dp=R*l.L+z*RHO_W*w*w/2, e=e, vol=math.pi*l.di**2/4*l.L*1000, von=l.von, nach=l.nach, di=l.di, dz=l.pts[-1][2]-l.pts[0][2])
TT = {l.id: ts(l.id) for l in LEITUNGEN if l.sys in ("PWC", "PWH")}
for i, t in TT.items(): LTG[i].v = t["v"]
P_DM = SOLL["p_dm"]                                   # Ausgangsdruck Druckminderer bar
P_VERS = 4.0                                          # bar Versorgungsdruck am HA, Annahme
def fliessweg(i):
    w = [i]
    while w[0] in VATER: w.insert(0, VATER[w[0]])
    return w
Z_ENTN = {"Spüle": .90, "Geschirrspüler": .55, "Außenzapfstelle DN 15": .35, "Badewanne": .75, "Dusche EG": 2.10, "WC Bad": 1.0, "WC EG": 1.0, "Waschtisch EG Süd": .85, "Waschtisch EG Nord": .85, "Handwaschbecken": .85, "Dusche KG": -.87, "Waschtisch KG": -2.12, "WC KG": -2.0, "Waschmaschine": -1.95, "Ausguss": -1.80}
def nachweis():
    V = TT["C1"]["v"]; V3 = V*3.6
    dpwz = min(.65, .65*(V3/5.0)**2); hws = (V3/7.6)**2   # WZ max. 0,65 bar bei Q4 = 5 m³/h; Hauswasserstation kvs 7,6
    o = []
    for i in END:
        weg = fliessweg(i); dp = sum(TT[k]["dp"] for k in weg)/1e5
        for e in END[i]:
            geo = (Z_ENTN[e]-LTG["C1"].pts[0][2])*RHO_W*9.81/1e5; sp = .02 if i.startswith("W") else 0
            pf = min(P_VERS-dpwz-hws, P_DM)-geo-dp-sp
            o.append(dict(e=e, art="PWH" if i.startswith("W") else "PWC", weg=weg, geo=geo, rohr=dp, wz=dpwz, hws=hws, sp=sp, pf=pf, pmin=VR[e][1], res=pf-VR[e][1]))
    return sorted(o, key=lambda x: x["res"])
TN = nachweis()
# --- Zirkulation
def zirk():
    warm = ["W1", "W2", "W3", "W4", "W5"]; lw = sum(LTG[i].L for i in warm); lz = LTG["Z-C1"].L
    q = 11*lw; dT = 2.0; v = q/(RHO_W*4186*dT)*1000*1.0     # W 553: 11 W/m im Keller, 2 K auf dem Vorlaufweg
    l = LTG["Z-C1"]; w = v/1000/(math.pi*l.di**2/4); lam, Re = lam_col(w, l.di, 7e-6, NU_W); R = lam/l.di*RHO_W*w*w/2; z = l.boegen*1.0+3
    dpw = 0
    for i in warm:
        k = LTG[i]; ww = v/1000/(math.pi*k.di**2/4); la, _ = lam_col(ww, k.di, 7e-6, NU_W); dpw += la/k.di*RHO_W*ww*ww/2*k.L*1.3
    dp = R*l.L+z*RHO_W*w*w/2+dpw+3000                       # Rückflussverhinderer 30 mbar
    h_d = 3.0                                               # bedarfsgesteuert: h/d Laufzeit, Annahme
    l.v = v
    return dict(lw=lw, lz=lz, q=q, v=v, V=v*3.6, w=w, R=R, dpz=R*l.L+z*RHO_W*w*w/2, dpw=dpw, dp=dp, H=dp/RHO_W/9.81, qd=11*(lw+lz)*h_d/1000*1.0, hd=h_d, inhalt=sum(TT[i]["vol"] for i in warm))
ZIRK = zirk()
if __name__ == "__main__":
    for t in TT.values(): print(t["id"], t["dim"], "ΣVR %.2f VS %.2f L%.1f w%.2f dp%.0f mbar vol %.2f" % (t["sv"], t["v"], t["L"], t["w"], t["dp"]/100, t["vol"]), t["e"] if len(t["e"]) < 4 else len(t["e"]))
    for n in TN: print(n["e"], n["art"], "pfl %.2f min %.1f Reserve %.2f rohr %.2f" % (n["pf"], n["pmin"], n["res"], n["rohr"]))
    print(ZIRK)
