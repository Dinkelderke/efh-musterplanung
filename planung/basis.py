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
AUFBAU = {"EG": .16, "KG": .23}        # Fußbodenaufbau; KG mit 120 mm Installationsebene für Abwasser DN 50/70
OKRD = {"EG": -0.16, "KG": -3.205}     # Oberkante Rohdecke / Bodenplatte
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
KF_BODEN = 2e-4    # m/s Bemessungswert, Annahme (Kiessand, Baugrundgutachten nötig)

# ---- Sollwerte (einzige Quelle; Schema, Listen, Protokolle und Datenpunkte lesen von hier)
SOLL = dict(p14a="Steuerbare Verbrauchseinrichtungen nach § 14a EnWG: Wärmepumpe mit E-Heizung, Batteriespeicher (nur bei Laden aus dem Netz) und vorgerüstete Wallbox, soweit über 4,2 kW Netzanschlussleistung.", tww_ein=50, tww_aus=55, tww_des=60, zapf_min=50, p_dm=3.5, p0_refix=3.3, p_hzg_alarm=1.0, p_hzg_aus=0.5, stab_frei=-7, stab_kw=2,
            tww="Ein 50 °C / Aus 55 °C", aufheiz="1 x wöchentlich auf 60 °C (Wärmepumpe/Heizstab, nachts)",
            desinf="thermische Desinfektion nur bei Befund durch Fachbetrieb: ≥ 70 °C, je Entnahmestelle ≥ 3 min, Verbrühschutz organisieren",
            verbrueh="Dusche und Wanne: Thermostat mit Sperre 38 °C; übrige Entnahmestellen Einhebelmischer mit begrenztem Warmanschlag",
            zirk="Zeitprogramm mindestens alle 8 h ein voller Umlauf (≥ 10 min), dazu Taster; zusammen höchstens 3 h/d", kuehl="Tagesmittel außen > 22 °C und Raum E01 > 24,5 °C")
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
