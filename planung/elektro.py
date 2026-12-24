"""Elektro: Leistungsbilanz, Stromkreise, Leitungen, PV, MSR-Datenpunkte."""
import math
from .hydraulik import *
RHO_CU = 1/56.
# Nr, Bezeichnung, P kW, Phasen, LS, FI, Leitung, Länge m, gz, Gewerk
def sk(nr, bez, p, ph, ls, rcd, ltg, l, gz, gw="H"): return dict(nr=nr, bez=bez, p=p, ph=ph, ls=ls, rcd=rcd, ltg=ltg, l=l, gz=gz, gw=gw)
SK = [
 sk("F1", "Wärmepumpe Außeneinheit VWL 35/8.1 A", 3.3, 1, "C 25", "RCBO 30 mA Typ B", "NYY-J 3x6", 14, 1, "TGA"),
 sk("F2", "Hydraulikstation E-Heizung MEH 97/6", 8.6, 3, "B 16", "RCD 30 mA Typ A", "NYM-J 5x2,5", 12, 1, "TGA"),
 sk("F3", "Regelung Heizung (MSR-Verteiler), Pumpen HK1/HK2/Zirkulation, Stellantriebe", .3, 1, "B 10", "RCD 30 mA Typ A", "NYM-J 3x1,5", 14, 1, "TGA"),
 sk("F4", "Lüftungsgerät ComfoAir Q350 mit Vorheizregister", 1.85, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 18, .5, "TGA"),
 sk("F5", "Hebeanlage compli 300 E", 1.37, 1, "C 16", "RCBO 30 mA Typ A (eigener Kreis)", "NYM-J 3x2,5", 10, .3, "TGA"),
 sk("F6", "Alarmschaltgerät Hebeanlage, Leckagemelder", .05, 1, "B 10", "RCBO 30 mA Typ A", "NYM-J 3x1,5", 10, 1, "TGA"),
 sk("F7", "Handtuchheizkörper Bad EG 600 W", .6, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x1,5", 16, .7, "TGA"),
 sk("F8", "Handtuchheizkörper Duschbad KG 600 W", .6, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x1,5", 12, .7, "TGA"),
 sk("F9", "Heizband Dachabläufe/Notabläufe, Reserve", .2, 1, "B 10", "RCD 30 mA Typ A", "NYM-J 3x1,5", 25, 1, "TGA"),
 sk("F10", "Kochfeld", 7.4, 3, "B 16", "RCD 30 mA Typ A", "NYM-J 5x2,5", 22, .6, "Haus"),
 sk("F11", "Backofen", 3.6, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 22, .4, "Haus"),
 sk("F12", "Geschirrspüler", 2.2, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 22, .3, "Haus"),
 sk("F13", "Kühlgerät, Dunstabzug (Umluft)", .5, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 22, .5, "Haus"),
 sk("F14", "Steckdosen Küche Arbeitsfläche", 3.0, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 24, .2, "Haus"),
 sk("F15", "Waschmaschine", 2.2, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 12, .3, "Haus"),
 sk("F16", "Wäschetrockner", 1.0, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 12, .3, "Haus"),
 sk("F17", "Steckdosen Wohnen/Essen", 2.0, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 26, .2, "Haus"),
 sk("F18", "Licht Wohnen/Küche/Flur EG", .4, 1, "B 10", "RCD 30 mA Typ A", "NYM-J 3x1,5", 26, .6, "Haus"),
 sk("F19", "Steckdosen Schlafen, Kind 1", 1.5, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 18, .2, "Haus"),
 sk("F20", "Steckdosen Kind 2, Flur, Diele", 1.5, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 16, .2, "Haus"),
 sk("F21", "Licht Schlafen, Kinder, Bad", .4, 1, "B 10", "RCD 30 mA Typ A", "NYM-J 3x1,5", 18, .6, "Haus"),
 sk("F22", "Steckdosen Bad, WC", 2.0, 1, "B 16", "RCBO 30 mA Typ A", "NYM-J 3x2,5", 16, .2, "Haus"),
 sk("F23", "Licht Keller", .3, 1, "B 10", "RCD 30 mA Typ A", "NYM-J 3x1,5", 24, .6, "Haus"),
 sk("F24", "Raffstores, Außensteckdosen", 1.5, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 28, .2, "Haus"),
 sk("F25", "Rauchwarnmelder-Vernetzung/Kommunikation", .1, 1, "B 10", "RCD 30 mA Typ A", "NYM-J 3x1,5", 20, 1, "Haus"),
 sk("F26", "Wallbox (Vorrüstung, Leerrohr und Reserveplatz)", 11.0, 3, "C 20", "RCBO 30 mA Typ A + 6 mA DC", "NYY-J 5x6", 22, 0, "Haus"),
 sk("F27", "PV-Wechselrichter GEN24 10.0 (Einspeisung)", 10.0, 3, "C 20", "RCD 300 mA Typ A/B nach Hersteller", "NYM-J 5x4", 6, 0, "PV"),
 sk("F28", "Steckdosen Keller", 2.0, 1, "B 16", "RCD 30 mA Typ A", "NYM-J 3x2,5", 24, .3, "Haus")]
# Aufteilung auf vier RCD 63/0,03 A Typ A (Nennstrom ≥ Vorsicherung SLS 50 A); Heizung und Lüftung bleiben bei einem Fehler im Haushalt in Betrieb
_n = [x for x in SK if x["rcd"] == "RCD 30 mA Typ A"]; _t = [x for x in _n if x["gw"] == "TGA"]; _h = [x for x in _n if x["gw"] != "TGA"]
RCDG = [("Q1", "Heizung, Lüftung, TGA", _t), ("Q2", "Küche", [x for x in _h if x["nr"] in ("F10", "F11", "F12", "F13", "F14")]), ("Q3", "Wohnen, Flur, Licht Keller", [x for x in _h if x["nr"] in ("F17", "F18", "F20", "F23", "F25")]), ("Q4", "Schlafen, Bad, Waschen, Keller", [x for x in _h if x["nr"] in ("F15", "F16", "F19", "F21", "F24", "F28")])]
assert sum(len(g[2]) for g in RCDG) == len(_n)
for _q, _, _l in RCDG:
    for x in _l: x["rcd"] = f"{_q}: RCD 63/0,03 A Typ A"
def q_mm(x): return float(x["ltg"].split("x")[1].replace(",", "."))
for x in SK:
    x["i"] = x["p"]*1000/(230 if x["ph"] == 1 else math.sqrt(3)*400)/.98
    x["du"] = (2 if x["ph"] == 1 else math.sqrt(3))*x["l"]*x["i"]*RHO_CU/q_mm(x)*.98/(230 if x["ph"] == 1 else 400)*100
P_GES = sum(x["p"] for x in SK if x["gz"]); P_GL = sum(x["p"]*x["gz"] for x in SK)
I_GL = P_GL*1000/math.sqrt(3)/400/.95
# --- PV
PV = dict(n=26, pm=445, voc=52.6, vmp=44.3, imp=10.05, isc=10.71, b=1.762, h=1.134, tkvoc=-.24, tkp=-.29, strings=[13, 13])
PV["kwp"] = PV["n"]*PV["pm"]/1000; PV["a"] = PV["n"]*PV["b"]*PV["h"]
PV["voc10"] = 13*PV["voc"]*(1+PV["tkvoc"]/100*(-10-25)); PV["vmp70"] = 13*PV["vmp"]*(1+PV["tkp"]/100*(70-25))
def pv_ertrag():
    """Näherung: PVGIS nicht erreichbar → spezifischer Ertrag Ost/West 10° angenommen"""
    return 850.*PV["kwp"]
def pv_module():
    """Modulpositionen Dachaufsicht: Ost/West aufgeständert 10°, Modul längs in y-Richtung (1,762 m)"""
    o = []; x = 1.10; bx = 1.12; ly = 1.782
    for p in range(5):
        for s in range(2):
            for j in range(3 if p < 5 else 0): o.append((x+s*bx, .95+j*ly, bx, 1.762, "O" if s else "W"))
        x += 2*bx+.45
    # sechste Doppelreihe nicht erforderlich: 26 Module
    return o[:24]+[o[24], o[27]]                  # 13 x West, 13 x Ost = zwei gleich ausgerichtete Strings
PVM = pv_module()
# --- Datenpunktliste
DP = [("M01", "Außentemperatur", "AI", "NTC, Nordwand 2,30 m über Gelände, x = 12,30 m", "Systemregler sensoCOMFORT mit Funktionsmodul für 2 Pumpenkreise (Typ mit Hersteller abstimmen)"), ("M02", "Systemtemperatur Puffer oben", "AI", "Tauchfühler PUF", "Vorlauf-Istwert Trennspeicher"), ("M03", "Speichertemperatur TWW", "AI", "Tauchfühler SPW", SOLL["tww"]),
 ("M04", "Vorlauftemperatur HK1 EG", "AI", "Anlegefühler H1V", "Heizkurve/Kühl-Sollwert"), ("M05", "Vorlauftemperatur HK2 KG", "AI", "Anlegefühler H2V", "Heizkurve"), ("M06", "Raumtemperatur/-feuchte Wohnen", "AI", "Raumgerät E01", "Taupunktberechnung"),
 ("M07", "Raumtemperatur/-feuchte Schlafen", "AI", "Raumgerät E08", "Taupunktberechnung"), ("M08", "Taupunktwächter Verteiler EG", "DI", "Vorlaufbalken HKV-EG", "Kühlsperre hardwareseitig"), ("M09", "Temperaturwächter FBH HK1", "DI", "Anlegethermostat 50 °C", "Pumpe HK1 aus"), ("M10", "Temperaturwächter FBH HK2", "DI", "Anlegethermostat 50 °C", "Pumpe HK2 aus"),
 ("M11", "Pumpe HK1", "DO", "230 V Relais", "Ein/Aus"), ("M12", "Pumpe HK2", "DO", "230 V Relais", "Ein/Aus, im Kühlbetrieb gesperrt"), ("M13", "Zirkulationspumpe", "DO", "230 V Relais", "Zeitprogramm alle 8 h + Taster, max. 3 h/d"), ("M14", "Umschaltventil Heizen/TWW", "DO", "in MEH 97/6", "TWW-Vorrang"),
 ("M15", "Elektro-Heizstab Stufen", "DO", "in MEH 97/6", "unter −7 °C außen, wöchentliche Aufheizung 60 °C"), ("M16", "Wärmepumpe Kommunikation", "BUS", "eBUS", "Betriebsart, Modulation, Störung"), ("M17", "Steuerbox § 14a EnWG", "DI/BUS", "EEBUS/Relais Zählerschrank", "Leistungsbegrenzung auf ≥ 4,2 kW"), ("M18", "Anlagendruck Heizung", "AI/lokal", "Manometer + Sensor MEH", "Meldung < 1,0 bar, Aus < 0,5 bar"),
 ("M19", "Raumregler EG (7 Zonen)", "AI/DO", "Raumthermostate, Stellantriebe HKV-EG", "Umschaltung Heizen/Kühlen; Bad, WC und Diele (HK11, HK01, HK02) im Kühlen zu"), ("M20", "Raumregler KG (4 Zonen)", "AI/DO", "Raumthermostate, Stellantriebe HKV-KG", "nur Heizen"), ("M21", "Lüftungsgerät", "BUS", "ComfoControl/0–10 V", "Stufen FL/RL/NL/IL"), ("M22", "Hebeanlage Sammelstörung", "DI", "potentialfreier Kontakt", "Alarm optisch/akustisch Diele"),
 ("M23", "Leckagemelder Technik/HAR", "DI", "Bodensensor", "Alarm"), ("M24", "Wärmemenge/Strom WP", "BUS", "intern WP + Zähler", "Effizienzanzeige"), ("M25", "Raffstores Süd/West", "DO", "Rohrmotoren über Zentrale", "Schließen ab 150 W/m² oder 24 °C Raumtemperatur")]
if __name__ == "__main__":
    for x in SK: print(x["nr"], x["bez"][:30], round(x["i"], 1), "A dU %.2f %%" % x["du"])
    print(P_GES, P_GL, I_GL, PV, len(PVM))
