"""Vorbemessung der tragenden Bauteile (EC 0/1/2/6/7 – keine geprüfte Statik)."""
import math
from .haus import *
from .basis import f
H_KG_ = round(UKD["KG"]-OKRD["KG"], 3); GG, GQ = 1.35, 1.50; FCK, FYK = 25., 500.; FCD, FYD = .85*FCK/1.5, FYK/1.15
sk = max(.19+.91*((57+140)/760)**2, .65); SCHNEE = .8*sk
def biegung(m, d):
    """m in kNm/m, d in m → a_s cm²/m, x/d"""
    mu = m/1000/(FCD*d*d); om = 1-math.sqrt(1-2*mu); return om*d*FCD/FYD*1e4, om/.8
def platte(name, l, h, g, q, feld=1/11., stuetz=1/9.):
    """Zweifeldplatte einachsig, Momentenbeiwerte für annähernd gleiche Felder mit feldweiser Verkehrslast"""
    d = h-.03-.005; ed = GG*g+GQ*q; mf, ms = ed*l*l*feld, ed*l*l*stuetz; asf, _ = biegung(mf, d); ass, xd = biegung(ms, d)
    asmin = .26*2.6/FYK*1.0*d*1e4; ved = .6*ed*l; k = min(1+math.sqrt(.2/d), 2); rho = min(ass/1e4/d, .02)
    vrd = max(.15/1.5*k*(100*rho*FCK)**(1/3)*d*1000, .0525/1.5*k**1.5*math.sqrt(FCK)*d*1000)
    return dict(name=name, l=l, h=h, d=d, g=g, q=q, ed=ed, mf=mf, ms=ms, asf=max(asf, asmin), ass=max(ass, asmin), asmin=asmin, xd=xd, ved=ved, vrd=vrd, ld=l/d, ldzul=min(35*1.3, 1.3*150/l))
G_FB = .070*22+.08*.3+.02*22; NOTSTAU = ANSTAU*10; G_DACH = 1.5+.05+.235*.3+.15     # Gründach extensiv wassergesättigt 1,5 kN/m² (Annahme)
PL = [platte("Decke über KG, h = 22 cm, Süd (l = 4,87 m)", 4.873, .22, .22*25+G_FB+.23+.8, 1.5), platte("Decke über KG, h = 22 cm, Nord (l = 4,82 m)", 4.82, .22, .22*25+G_FB+.23+.8, 1.5), platte("Dachdecke, h = 20 cm (l = 4,87 m)", 4.873, .20, .20*25+G_DACH+.23+.25, SCHNEE+NOTSTAU)]
def wand():
    ew, eg = PL[2], PL[0]; o = []
    b = (4.873+4.82)/2
    n_dach = 1.25*(PL[2]["ed"])*b; n_eg = GG*.175*20*2.76; o.append(("IW1 EG (17,5 cm KS 20-2,0/DM)", n_dach+n_eg, .175, 2.76))
    n_kg = o[0][1]+1.25*PL[0]["ed"]*b+GG*.175*20*H_KG_; o.append(("IW1 KG (17,5 cm KS 20-2,0/DM)", n_kg, .175, H_KG_))
    n_aw = PL[2]["ed"]*.45*4.873+n_eg+GG*1.0; o.append(("Außenwand EG Süd (17,5 cm KS 20-2,0/DM)", n_aw, .175, 2.76))
    r = []
    for n, N, t, h in o:
        fk = 10.5; fd = .85*fk/1.5; hef = .75*h if t <= .175 else h; ph = min(.85*(1.14-.024*hef/t)/.85, .9); ph = .85-.0011*(hef/t)**2; ph = min(ph, 1.6-4.873/6)
        NR = ph*fd*t*1000; r.append(dict(name=n, N=N, t=t, fk=fk, fd=fd, hef=hef, phi=ph, NR=NR, eta=N/NR))
    return r
WD = wand()
def gruendung():
    gk = (PL[0]["g"]+PL[2]["g"]+.25*25+1.5+.3)*1.0; q = 1.5+SCHNEE+NOTSTAU
    fl = gk + (2*(W+D)*(.25*25*H_KG_+.175*20*2.76)+W*(.175*20*5.5))/(W*D)+q
    # Streifen unter IW1: Lastausbreitung 45° über Platte
    n = WD[1]["N"]/1.38; b = .175+2*.25+2*.12; return dict(flaechig=fl, n=n, b=b, sigma=n/b+.25*25, aushub=(GOK-UK_AUSH)*18, sigma_zul=220)
GR = gruendung()
def kellerwand():
    h = GOK-OKRD["KG"]; k0 = .5; g = 19; p = 5; e0 = k0*g*h; H = UKD["KG"]-OKRD["KG"]
    m = 1.35*(e0*H*H/15.6)+1.5*k0*p*H*H/8; d = .25-.035-.006; a, xd = biegung(m, d); return dict(h=h, H=H, e0=e0, m=m, d=d, as_=max(a, .26*2.6/500*d*1e4), xd=xd)
KW = kellerwand()
STURZ = []
for o in ("F01", "F02", "F05"):
    q = OEF[o]; ed = PL[2]["ed"]*(.45*4.873 if q.wand[-1] in "SN" else 1.0)+GG*3; l = q.b+.2; m = ed*l*l/8; a, _ = biegung(m/.175, .34-.045); STURZ.append(dict(id=o, l=l, ed=ed, m=m, as_=a*.175, h=UKD["EG"]-OEF[o].z1+D_EG))
def sturz_iw(n, l0, ed, h):
    l = l0+.2; m = ed*l*l/8; a, xd = biegung(m/.175, h-.045); STURZ.append(dict(id=n, l=l, ed=ed, m=m, as_=a*.175, h=h, xd=xd))
_b = (4.873+4.82)/2; _eg = 1.25*PL[2]["ed"]*_b+GG*.175*25*.34; _kg = WD[1]["N"]
sturz_iw("D01 (IW1 EG)", OEF["D01"].b, _eg, .34); sturz_iw("T02, T07, T08 (IW1 EG)", .885, _eg, .46); sturz_iw("T21, T23, T24 (IW1 KG, eigener Balken unter Durchbruch)", .885, _kg, .28); sturz_iw("T22 (IW1 KG)", .885, _kg, .46); sturz_iw("T25 (IW3 KG, eigener Balken unter Durchbruch)", .885, PL[0]["ed"]+GG*.175*20*2.76, .22)
AUFTRIEB = dict(frei=UK_AUSH-HGW)
if __name__ == "__main__":
    for x in PL+WD+[GR, KW]+STURZ+[AUFTRIEB, dict(sk=sk)]: print({k: round(v, 3) if isinstance(v, float) else v for k, v in x.items()})
