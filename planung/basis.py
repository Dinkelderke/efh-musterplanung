"""Zentrale Projektparameter (SI, m). Einzige Quelle für Höhen, Klima, Standort."""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def pfad(*a):
    p = os.path.join(ROOT, *a); os.makedirs(os.path.dirname(p), exist_ok=True); return p

PROJEKT = dict(
    name="Neubau Einfamilienhaus mit Keller", kurz="EFH Kiessandzug",
    ort="48167 Münster (Westf.), fiktives Grundstück", bauherr="Musterbauherrschaft (fiktiv)",
    planer="Claude (KI) – Musterplanung, nicht bauvorlageberechtigt", datum="24.12.2026",
    bauantrag="01.03.2027 (Annahme)", index="A", indextext="A  Ersterstellung (24.12.2026), unabhängige Prüfung ausstehend", personen=4)

# ---- Höhen bezogen auf OKFF EG = ±0,00 = 57,15 m ü. NHN
NN = 57.15
OKFF = {"EG": 0.0, "KG": -2.975}
AUFBAU = 0.16                          # Fußbodenaufbau beide Geschosse
OKRD = {"EG": -0.16, "KG": -3.135}     # Oberkante Rohdecke / Bodenplatte
UKD = {"EG": 2.60, "KG": -0.38}        # Unterkante Rohdecke über dem Geschoss
D_KG = 0.22                            # Decke über KG
D_EG = 0.20                            # Dachdecke
BP = 0.25; XPS_BP = 0.12; SAUB = 0.05
UK_BP = OKRD["KG"] - BP
UK_AUSH = UK_BP - XPS_BP - SAUB
OK_DD = UKD["EG"] + D_EG               # OK Rohdecke Dach +2,80
OK_ATT = 3.35                          # OK Attikaabdeckung
GOK = -0.30                            # Gelände am Haus
STRASSE = -0.65                        # OK Straße = Rückstauebene
RSE = STRASSE
HGW = -4.65                            # Bemessungsgrundwasserstand (52,50 m NHN)
STUFEN = 17; STEIG = (OKFF["EG"] - OKFF["KG"]) / STUFEN; AUFTR = 0.28

# ---- Klima (Quellen siehe quellen.md)
TE = -9.3          # Norm-Außentemperatur PLZ 48167 [K1]
TME = 11.3         # Jahresmittel [K2]
TE_KUEHL = 32.0    # Auslegung Kühlfall, Annahme
R55 = 370.0; R5100 = 696.7   # l/(s·ha) Münster KOSTRA-DWD-2020 [K3]
H100_60 = 45.0; H100_1440 = 101.0  # mm, T=100 a [K4]
KF_BODEN = 1e-4    # m/s Bemessungswert, Annahme (Kiessand, Baugrundgutachten nötig)

# ---- Grundstück (lokales System: Haus-Ursprung = SW-Ecke Rohbau-Außenwand)
GRUND = dict(x0=-5.50, y0=-15.20, x1=21.50, y1=16.50)   # 27,00 x 31,70 m = 855,9 m²

def f(x, n=2):
    """deutsche Zahl"""
    s = f"{x:,.{n}f}"; return s.replace(",", "§").replace(".", ",").replace("§", ".")
def kote(z, n=2):
    if abs(z) < 0.0005: return "±" + f(0, n)
    return ("+" if z > 0 else "−") + f(abs(z), 3 if abs(round(z*1000) % 10) > 0 else n)
def cm(x):
    """Bemaßung in m bzw. cm mit hochgestellten mm nach DIN 1356-1"""
    mm = int(round(x * 1000)); r = mm % 10; hoch = {0: "", 5: "⁵"}.get(r, "^" + str(r))
    sup = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹"); hoch = str(r).translate(sup) if r else ""
    if mm >= 1000: return f"{mm//1000},{(mm%1000)//10:02d}{hoch}"
    return f"{mm//10}{hoch}"
