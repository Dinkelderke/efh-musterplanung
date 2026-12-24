"""Rechenbuch: erzeugt XLSX mit echten Formeln, lässt LibreOffice rechnen, vergleicht mit den Python-Werten
und setzt aus denselben Zellen den PDF-Bericht (Formel → Werte → Ergebnis)."""
import re, os, subprocess, shutil, tempfile, math
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as gl
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from .basis import *
FD = "/usr/share/fonts/truetype/liberation/LiberationSans-"
try: pdfmetrics.getFont("LS")
except KeyError:
    for n, d in (("LS", "Regular"), ("LSB", "Bold"), ("LSI", "Italic")): pdfmetrics.registerFont(TTFont(n, FD+d+".ttf"))
    pdfmetrics.registerFontFamily("LS", normal="LS", bold="LSB", italic="LSI", boldItalic="LSB")
ST_ = dict(n=ParagraphStyle("n", fontName="LS", fontSize=9, leading=12, spaceAfter=3), z=ParagraphStyle("z", fontName="LS", fontSize=7.6, leading=9.4), zb=ParagraphStyle("zb", fontName="LSB", fontSize=7.6, leading=9.4), zr=ParagraphStyle("zr", fontName="LS", fontSize=7.6, leading=9.4, alignment=2),
           h1=ParagraphStyle("h1", fontName="LSB", fontSize=15, leading=19, spaceAfter=6), h2=ParagraphStyle("h2", fontName="LSB", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=3, keepWithNext=1), h3=ParagraphStyle("h3", fontName="LSB", fontSize=9.5, leading=12, spaceBefore=5, spaceAfter=2, keepWithNext=1), kl=ParagraphStyle("kl", fontName="LSI", fontSize=7.6, leading=9.5, textColor=colors.Color(.3, .3, .3)))
_HO = str.maketrans("⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "−0123456789")
esc = lambda t: re.sub(r"⁻[⁰¹²³⁴⁵⁶⁷⁸⁹]+|[⁰⁴⁵⁶⁷⁸⁹]+", lambda m: f"<super>{m.group(0).translate(_HO)}</super>", str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
def P(t, s="n", roh=False): return Paragraph(t if roh else esc(t), ST_[s])
def pdf(datei, nr, titel, story, quer=False, untertitel="LPH 5 Ausführungsplanung"):
    gr = landscape(A4) if quer else A4; tmp = datei+".tmp"
    def kopf(c, d):
        c.saveState(); c.setFont("LS", 7.5); w, h = gr; c.setFillGray(.25); c.drawString(18*mm, h-11*mm, f"{PROJEKT['name']}  ·  {PROJEKT['ort']}"); c.drawRightString(w-15*mm, h-11*mm, f"{nr}  {titel}"); c.setLineWidth(.4); c.line(18*mm, h-12.5*mm, w-15*mm, h-12.5*mm); c.line(18*mm, 13*mm, w-15*mm, 13*mm)
        c.drawString(18*mm, 9*mm, f"Index {PROJEKT['index']} · {PROJEKT['datum']} · Musterplanung, vor Ausführung durch Berechtigte zu prüfen und freizugeben"); c.drawRightString(w-15*mm, 9*mm, f"Seite {d.page}"); c.restoreState()
    d = BaseDocTemplate(tmp, pagesize=gr, title=f"{nr} {titel}", author=PROJEKT["planer"], leftMargin=18*mm, rightMargin=15*mm, topMargin=17*mm, bottomMargin=17*mm, invariant=1); d.addPageTemplates(PageTemplate(id="a", frames=[Frame(d.leftMargin, d.bottomMargin, d.width, d.height, 0, 0, 0, 0)], onPage=kopf)); d.build(story); os.replace(tmp, datei); return datei
def tab(rows, w, ges, rechts=(), klein=False, fett_letzte=False):
    """rows: Texte; w: relative Breiten; ges: Gesamtbreite in mm"""
    su = sum(w); T = Table([[Paragraph(esc(c), ST_["zb" if i == 0 or (fett_letzte and i == len(rows)-1) else "zr" if j in rechts else "z"]) for j, c in enumerate(r)] for i, r in enumerate(rows)], colWidths=[x/su*ges*mm for x in w], repeatRows=1)
    T.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), .3, colors.Color(.6, .6, .6)), ("BACKGROUND", (0, 0), (-1, 0), colors.Color(.88, .90, .93)), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("TOPPADDING", (0, 0), (-1, -1), 1.4), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.8), ("LEFTPADDING", (0, 0), (-1, -1), 2.5), ("RIGHTPADDING", (0, 0), (-1, -1), 2.5)])); return T
def zahl(v, nk=2):
    if v is None or v == "": return ""
    if isinstance(v, bool): return "ja" if v else "nein"
    if isinstance(v, str): return v
    v = float(v)
    if v and abs(v) < .5*10**-nk and nk < 9:
        e = math.floor(math.log10(abs(v))); return f"{f(v/10**e, 2)}·10^{e}"
    return f(v, nk).replace("-", "−")
def schoen(t):
    """Excel-Formel lesbar machen"""
    t = re.sub(r"(?<=\d)\.(?=\d)", ",", t); t = t.replace("SQRT", "√").replace("PI()", "π").replace("*", " · ").replace("LOG10", "lg").replace("SUMPRODUCT", "Σ").replace("SUM", "Σ").replace("<=", "≤").replace(">=", "≥").replace("-", " − ").replace("+", " + "); return t.lstrip("= ").strip()
FILL_E, FILL_H, FILL_R = PatternFill("solid", fgColor="FFF7DD"), PatternFill("solid", fgColor="E0E5EC"), PatternFill("solid", fgColor="E6F2E6"); RD = Border(*[Side(style="thin", color="AAAAAA")]*4)
class Buch:
    def __init__(s, nr, titel, datei, normen=(), text=(), quer=True):
        s.nr, s.titel, s.datei, s.quer = nr, titel, datei, quer; s.wb = Workbook(); s.wb.remove(s.wb.active); s.k = {}; s.it = []; s.soll = []; s.rng = {}; s.normen, s.text = normen, text
        ws = s.wb.create_sheet("Deckblatt"); ws.column_dimensions["A"].width = 28; ws.column_dimensions["B"].width = 110
        L = [("Projekt", PROJEKT["name"]), ("Bericht", f"{nr} {titel}"), ("Ort", PROJEKT["ort"]), ("Index / Datum", f"{PROJEKT['index']} / {PROJEKT['datum']}"), ("Status", "Musterplanung, vor Ausführung durch Berechtigte zu prüfen"), ("Farben", "gelb = Eingabe/Annahme, weiß = Formel, grün = Ergebnis")]+[("Regelwerk", n) for n in normen]+[("Hinweis", t) for t in text]
        for i, (a, b) in enumerate(L, 1): ws.cell(i, 1, a).font = Font(bold=True); c = ws.cell(i, 2, b); c.alignment = Alignment(wrap_text=True, vertical="top")
    def blatt(s, name):
        s.ws = s.wb.create_sheet(name); s.z = 1; s.it.append(("h2", name)); s.ws.cell(1, 1, f"{s.nr} – {name}").font = Font(bold=True, size=13); s.z = 3
        for i, b in enumerate((16, 46, 34, 14, 12, 40)): s.ws.column_dimensions[gl(i+1)].width = b
        s.kopf = False; return s
    def h(s, t): s.z += 1; s.ws.cell(s.z, 1, t).font = Font(bold=True, size=11); s.z += 1; s.it.append(("h3", t)); s.kopf = False
    def t(s, t): s.ws.cell(s.z, 1, t).font = Font(italic=True, color="555555"); s.z += 1; s.it.append(("n", t))
    def bild(s, pfad_, b=150, u=""): s.it.append(("bild", pfad_, b, u))
    def _kopf(s):
        if not s.kopf:
            for i, x in enumerate(("Größe", "Beschreibung", "Formel", "Wert", "Einheit", "Quelle / Bemerkung")): c = s.ws.cell(s.z, i+1, x); c.font = Font(bold=True); c.fill = FILL_H; c.border = RD
            s.z += 1; s.kopf = True
    def _nr(s, nk): return "0" if nk == 0 else "0."+"0"*nk if nk < 6 else "0.00E+00"
    def p(s, key, bes, wert, ein="", nk=2, q=""):
        s._kopf(); w = s.ws; w.cell(s.z, 1, key); w.cell(s.z, 2, bes); w.cell(s.z, 3, "Eingabe"); c = w.cell(s.z, 4, float(wert) if hasattr(wert, "dtype") else wert); c.fill = FILL_E; c.number_format = s._nr(nk); w.cell(s.z, 5, ein); w.cell(s.z, 6, q); s.k[key] = (w.title, f"$D${s.z}", nk); s.it.append(("p", key, bes, None, w.title, f"D{s.z}", ein, nk, q)); s.z += 1
    def _ref(s, m, hier):
        k = m.group(1); b, a, _ = s.k[k]; return a if b == hier else f"'{b}'!{a}"
    def ers(s, fo): return re.sub(r"\{([^}]+)\}", lambda m: s._ref(m, s.ws.title), fo)
    def f(s, key, bes, fo, ein="", nk=2, soll=None, erg=False, q="", tol=2e-3):
        s._kopf(); w = s.ws; w.cell(s.z, 1, key); w.cell(s.z, 2, bes); w.cell(s.z, 3, schoen(re.sub(r"[{}]", "", fo)))
        c = w.cell(s.z, 4, "="+s.ers(fo)); c.number_format = s._nr(nk); w.cell(s.z, 5, ein); w.cell(s.z, 6, q)
        if erg: c.fill = FILL_R; c.font = Font(bold=True)
        s.k[key] = (w.title, f"$D${s.z}", nk); s.it.append(("f", key, bes, fo, w.title, f"D{s.z}", ein, nk, q, erg))
        if soll is not None: s.soll.append((w.title, f"D{s.z}", key, soll, tol))
        s.z += 1
    def tab(s, name, spalten, zeilen, summe=(), soll={}, pdfsp=None, pdfz=None, br=None, tol=2e-3, bem=None):
        """spalten: [(key, Überschrift, Einheit, nk)]; Zeilen: dict key → Wert oder '=Formel' mit [spalte] und {parameter}; soll: {spalte: [werte]}"""
        s.z += 1; w = s.ws; r0 = s.z; ks = [x[0] for x in spalten]
        for j, (k, u, e, nk) in enumerate(spalten): c = w.cell(r0, j+1, u+(f" [{e}]" if e else "")); c.font = Font(bold=True); c.fill = FILL_H; c.border = RD; c.alignment = Alignment(wrap_text=True, vertical="top"); w.column_dimensions[gl(j+1)].width = max(w.column_dimensions[gl(j+1)].width or 0, 13)
        for i, z in enumerate(zeilen):
            r = r0+1+i
            for j, (k, u, e, nk) in enumerate(spalten):
                v = z.get(k); c = w.cell(r, j+1); c.border = RD
                if isinstance(v, str) and v.startswith("="):
                    v = re.sub(r"\[([^\]\[]+)\]", lambda m: f"{gl(ks.index(m.group(1).rstrip('↑'))+1)}{r-(1 if m.group(1).endswith('↑') else 0)}", v); v = s.ers(v)
                elif isinstance(v, (int, float)) and not isinstance(v, bool): v = float(v); c.fill = FILL_E
                elif hasattr(v, "dtype"): v = float(v); c.fill = FILL_E
                c.value = v; c.number_format = s._nr(nk) if nk is not None else "General"
        n = len(zeilen); s.z = r0+n+1
        for j, k in enumerate(ks): s.rng[(name, k)] = f"'{w.title}'!${gl(j+1)}${r0+1}:${gl(j+1)}${r0+n}"
        if summe:
            w.cell(s.z, 1, "Summe").font = Font(bold=True)
            for k in summe: j = ks.index(k); c = w.cell(s.z, j+1, f"=SUM({gl(j+1)}{r0+1}:{gl(j+1)}{r0+n})"); c.font = Font(bold=True); c.fill = FILL_R; c.number_format = s._nr(spalten[j][3]); s.k[f"Σ{name}.{k}"] = (w.title, f"${gl(j+1)}${s.z}", spalten[j][3])
            s.z += 1
        for k, L in soll.items():
            for i, v in enumerate(L):
                if v is not None: s.soll.append((w.title, f"{gl(ks.index(k)+1)}{r0+1+i}", f"{name}.{k}[{i+1}]", v, tol))
        s.it.append(("tab", w.title, r0, n, spalten, bool(summe), pdfsp, pdfz, br, bem)); s.z += 1; s.kopf = False
    def r(s, name, k): return s.rng[(name, k)]
    # ---- Neuberechnung, Vergleich, Bericht
    def fertig(s, ergebnis=()):
        ziel = pfad("berechnungen", s.datei+".xlsx"); d = tempfile.mkdtemp()
        for w in s.wb:
            w.sheet_view.showGridLines = False; w.page_setup.orientation = "landscape"; w.page_setup.paperSize = 9; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
        roh = os.path.join(d, s.datei+".xlsx"); s.wb.save(roh); aus = os.path.join(d, "o"); subprocess.run(["soffice", "--headless", "--norestore", f"-env:UserInstallation=file://{d}/lo", "--convert-to", "xlsx:Calc MS Excel 2007 XML", "--outdir", aus, roh], check=True, capture_output=True, timeout=300)
        shutil.copy(os.path.join(aus, s.datei+".xlsx"), ziel); wv = load_workbook(ziel, data_only=True); s.wv = wv; fehler = []; nf = 0
        for w in wv:
            for row in w.iter_rows():
                for c in row:
                    if isinstance(c.value, str) and c.value.startswith("#"): fehler.append(f"{w.title}!{c.coordinate} {c.value}")
        for w in s.wb:
            for row in w.iter_rows():
                nf += sum(1 for c in row if isinstance(c.value, str) and c.value.startswith("="))
        abw = []
        for b, a, k, v, tol in s.soll:
            x = wv[b][a].value
            if x is None or isinstance(x, str) or abs(float(x)-float(v)) > max(tol*abs(float(v)), 1e-6): abw.append((k, x, float(v)))
        shutil.rmtree(d); s._pdf(ergebnis); s.res = dict(nr=s.nr, datei=s.datei, formeln=nf, fehler=fehler, vergleich=len(s.soll), abw=abw, erg={i[1]: s.wert(i[1]) for i in s.it if i[0] == "f"})
        print(s.nr, "Formeln", nf, "Vergleiche", len(s.soll), "Abweichungen", len(abw), abw[:6], "Fehler", fehler[:4]); return s.res
    def wert(s, key): b, a, _ = s.k[key]; return s.wv[b][a.replace("$", "")].value
    def _pdf(s, ergebnis):
        ges = 297-33 if s.quer else 210-33; S = [P(f"{s.nr}  {s.titel}", "h1")]
        if s.normen: S += [P("Regelwerke: "+"; ".join(s.normen), "n")]
        S += [P(t) for t in s.text]
        if ergebnis: S += [P("Ergebnis", "h2")]+[P("• "+(e(s) if callable(e) else e)) for e in ergebnis]
        S += [P("Rechenweg", "h2"), P(f"Alle Zahlen stammen aus der Rechendatei berechnungen/{s.datei}.xlsx (Formeln dort einsehbar). Spalte Werte: eingesetzte Zahlen, Dezimalkomma, SI-Einheiten.", "kl")]
        zl = []
        def flush():
            nonlocal zl
            if zl: S.append(tab([["Größe", "Beschreibung", "Formel", "Werte", "Ergebnis", "Quelle / Bemerkung"]]+zl, (11, 32, 27, 32, 15, 24), ges)); S.append(Spacer(1, 4)); zl = []
        for i in s.it:
            if i[0] == "p":
                _, k, bes, _, b, a, ein, nk, q = i; zl.append([k, bes, "Eingabe", "", (zahl(s.wv[b][a].value, nk)+" "+ein).strip(), q])
            elif i[0] == "f":
                _, k, bes, fo, b, a, ein, nk, q, erg = i
                def w(m): bb, aa, nn = s.k[m.group(1)]; v = s.wv[bb][aa.replace("$", "")].value; return zahl(v, max(nn, 2)).replace(".", "") if isinstance(v, (int, float)) else str(v)
                ein_ = re.sub(r"\{([^}]+)\}", w, fo); lang = "'!" in fo or "$" in fo or len(fo) > 170
                zl.append([k, bes, "siehe Tabelle/Excel" if lang else schoen(re.sub(r"[{}]", "", fo)), "" if lang else schoen(ein_), (zahl(s.wv[b][a].value, nk)+" "+ein).strip(), q])
            else:
                flush()
                if i[0] in ("h2", "h3"): S.append(P(i[1], i[0]))
                elif i[0] == "n": S.append(P(i[1]))
                elif i[0] == "bild":
                    if os.path.exists(i[1]): im = Image(i[1]); k_ = i[2]*mm/im.drawWidth; im.drawWidth *= k_; im.drawHeight *= k_; S += [im]+([P(i[3], "kl")] if i[3] else [])
                elif i[0] == "tab":
                    _, b, r0, n, sp, su, psp, pz, br, bem = i; ix = [j for j, x in enumerate(sp) if psp is None or x[0] in psp]; zz = [q for q in range(n) if pz is None or pz(q)]; w_ = s.wv[b]
                    T = [[sp[j][1]+(f" [{sp[j][2]}]" if sp[j][2] else "") for j in ix]]+[[zahl(w_.cell(r0+1+q, j+1).value, sp[j][3] if sp[j][3] is not None else 2) for j in ix] for q in zz]
                    if su: T.append([zahl(w_.cell(r0+1+n, j+1).value, sp[j][3] if sp[j][3] is not None else 2) for j in ix])
                    if T[1:]: S.append(tab(T, [br[j] if br else 10 for j in ix], ges, [q for q, j in enumerate(ix) if sp[j][3] is not None], fett_letzte=su)); S.append(P(bem, "kl") if bem else Spacer(1, 4)); S.append(Spacer(1, 4))
        flush(); pdf(pfad("berechnungen", s.datei+".pdf"), s.nr, s.titel, S, s.quer)
