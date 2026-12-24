"""V3: el millor de la v2 i del Far. Model 3D paramètric.

- De la v2: caixa de policarbonat cel·lular (aïlla), calefactor i extracció d'aire.
- Del Far: aigua a baix i electrònica a dalt, reg per inundació i molt poques peces.
- Nou: safata i dipòsit són la mateixa caixa estàndard d'IKEA, i l'aire calent es queda atrapat com en una campana.

Eixos en mm: X d'esquerra a dreta, davant = -Y, terra a z = 0.
Ús, des d'aquesta carpeta:  uv run --project ../v2 python estructura.py
"""
import csv
import math
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
from build123d import (Align, Box, Color, Compound, Cone, Cylinder, Plane, Pos, RectangleRounded, Rot, Sphere, export_step,
                       export_stl, extrude, loft)

SORTIDA = Path(__file__).parent / "sortida"
BAIX = (Align.CENTER, Align.CENTER, Align.MIN)
LLIT = (216.0, 216.0, 236.0)
DENSITAT_PETG = 1.27e-3

IX, IY = 228.0, 167.0            # mitja amplada i mitja fondària interiors
G = 4.0                          # policarbonat cel·lular
D_TUB = 16.0
TX, TY = IX - D_TUB / 2, IY - D_TUB / 2
Z_TUB = (9.0, 588.0)             # 579 mm: 4 tubs d'una barra de 2,4 m
Z_SOSTRE = 572.0                 # sota del sostre
Z_TAPA = 600.0
H_ESC = 25.0
CAIXA = (420.0, 300.0, 100.0)    # TROFAST, mides exteriors
CAIXA_BASE = (384.0, 264.0)      # SUPOSAT: cal mesurar-la
Z_TAPA_DIP = (100.0, 103.0)
Z_SAF = 127.0
NIVELL = 22.0
Z_VINIL = 222.0                  # per sota, els panells porten vinil blanc: amaga cables i evita algues


def cil(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=BAIX)


def con(r0, r1, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cone(r0, r1, z1 - z0, align=BAIX)


def caixa(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


@dataclass
class Peca:
    nom: str
    forma: object
    tipus: str          # impresa | policarbonat | pvc | suro | alumini | tub | referencia | aigua | planta
    stl: str = ""


PECES: list[Peca] = []


def afegeix(nom, forma, tipus, stl=""):
    PECES.append(Peca(nom, forma, tipus, stl or (nom if tipus == "impresa" else "")))


FORATS = {}                      # planxa -> (material, mides, [(u, v, diàmetre o costat, "rodó", "quadrat" o "octàgon")])


def planxa(nom, tipus, x, y, z, forats=(), quadrats=()):
    """Planxa rectangular amb forats passants. (u, v) són les coordenades reals en els dos eixos llargs."""
    lim = (x, y, z)
    prim = min(range(3), key=lambda k: lim[k][1] - lim[k][0])
    a, b = [k for k in range(3) if k != prim]
    f = caixa(*x, *y, *z)
    mig = sum(lim[prim]) / 2
    for u, v, d in forats:
        c = [0, 0, 0]
        c[a], c[b], c[prim] = u, v, mig
        f -= Pos(*c) * Rot(*((0, 90, 0), (90, 0, 0), (0, 0, 0))[prim]) * Cylinder(d / 2, 80)
    for u, v, d in quadrats:
        c, m = [0, 0, 0], [d, d, d]
        c[a], c[b], c[prim] = u, v, mig
        # el forat gros és un octàgon: talls rectes, i als racons queda material per als cargols del ventilador
        f -= Pos(*c) * (Box(*m) & Rot(0, 0, 45) * Box(*m) if d > 50 else Box(*m))
    o = (lim[a][0], lim[b][0])
    FORATS[nom] = (tipus, lim[a][1] - o[0], lim[b][1] - o[1],
                   [(u - o[0], v - o[1], d, "rodó") for u, v, d in forats] + [(u - o[0], v - o[1], d, "octàgon" if d > 50 else "quadrat") for u, v, d in quadrats])
    afegeix(nom, f, tipus)


RACONS = {"davant_esq": (-1, -1, 180), "davant_dre": (1, -1, 270), "darrere_dre": (1, 1, 0), "darrere_esq": (-1, 1, 90)}


def al_raco(forma, sx, sy, gir):
    """Porta una peça dibuixada al racó (+,+), amb el vèrtex interior a l'origen, al racó que toca."""
    return Pos(sx * IX, sy * IY, 0) * Rot(0, 0, gir) * forma


# ---------------------------------------------------------------- impreses: 4 peus i 8 escaires iguals
p = caixa(-60, 6.6, -2.4, 6.6, 0, 13) + caixa(-2.4, 6.6, -60, 6.6, 0, 13)
p -= caixa(-61, G + 0.3, -0.2, G + 0.3, 3, 14) + caixa(-0.2, G + 0.3, -61, G + 0.3, 3, 14)
p += (cil(10.9, 0, 30, -8, -8) & caixa(-30, -0.2, -30, -0.2, 0, 30))
p -= cil(D_TUB / 2 + 0.15, Z_TUB[0], 31, -8, -8) + cil(5, 3, 10, -8, -8)
p -= caixa(-12, -4, -30, 10, 3, 9) + caixa(-30, 10, -12, -4, 3, 9)      # pas de cables cap a dins i cap enrere
for n, r in RACONS.items():
    afegeix(f"peu_{n}", al_raco(p, *r), "impresa", "peu")

e = caixa(-56, 0, -8, 0, 0, H_ESC) + caixa(-8, 0, -56, 0, 0, H_ESC)
e += cil(10.9, 0, H_ESC, -8, -8) & caixa(-30, 0, -30, 0, 0, H_ESC)
e -= cil(D_TUB / 2 + 0.15, -1, H_ESC + 1, -8, -8)
e -= caixa(-8, 1, -8, 1, -1, H_ESC + 1)                                 # aquí el tub ja toca els dos panells
e -= Rot(0, 0, 45) * caixa(-28, -8, -4.5, 4.5, H_ESC - 10, H_ESC + 1)   # sortida del cable del tub
for gira in (0, 1):
    for x, r, prof in ((-46, 5.5, 5.4), (-25, 1.3, 20)):                # imant i cargol del panell
        f = Pos(x, 0.1, H_ESC / 2) * Rot(90, 0, 0) * Cylinder(r, prof, align=BAIX)
        e -= f if not gira else f.mirror(Plane(origin=(0, 0, 0), z_dir=(1, -1, 0)))
e -= cil(1.3, -1, H_ESC + 1, -35, -4) + cil(1.3, -1, H_ESC + 1, -4, -35)
for n, (sx, sy, gir) in RACONS.items():
    afegeix(f"escaire_dalt_{n}", Pos(0, 0, Z_TAPA - H_ESC) * al_raco(e, sx, sy, gir), "impresa", "escaire")
    cap_avall = Rot(0, 0, 90) * Rot(180, 0, 0) * e                      # la mateixa peça, cap per avall
    afegeix(f"escaire_baix_{n}", Pos(0, 0, Z_SOSTRE) * al_raco(cap_avall, sx, sy, gir), "impresa", "escaire")

# ---------------------------------------------------------------- planxes
M3 = 3.4
Z_DARRERE = 28.0                                                        # per sota entra l'aire
Z_PORTA = (3.0, 590.0)
Z_ESC = (Z_SOSTRE - H_ESC / 2, Z_TAPA - H_ESC / 2)                      # cargols dels escaires
F = 114.0                                                               # forat del ventilador, entre cares oposades
VENT = [(a, b, M3) for a in (-52.5, 52.5) for b in (-52.5, 52.5)]
Y_LLUM, X_LLUM = (-88, 88), (-160, 0, 160)
PCB = [(x, y) for x in (100, 190) for y in (-45, 25)]
for n, sg in (("esq", -1), ("dre", 1)):
    x = sorted((sg * IX, sg * (IX + G)))
    planxa(f"lateral_{n}", "policarbonat", x, (-IY - G, IY + G), (3, Z_TAPA), [(y, z, M3) for y in (-IY + 25, IY - 25) for z in Z_ESC])
planxa("darrere", "policarbonat", (-IX, IX), (IY, IY + G), (Z_DARRERE, Z_TAPA), [(x, z, M3) for x in (-IX + 25, IX - 25) for z in Z_ESC])
planxa("porta", "policarbonat", (-IX + 2, IX - 2), (-IY - G, -IY), Z_PORTA, [(0, 470, M3)])
planxa("suro_darrere", "suro", (-IX, IX), (IY + G + 0.1, IY + G + 20.1), (Z_DARRERE, Z_TAPA))
planxa("sostre", "pvc", (-IX + 0.5, IX - 0.5), (-IY + 0.5, IY - 0.5), (Z_SOSTRE, Z_SOSTRE + 3),
       VENT + [(x, y, M3) for x in X_LLUM for y in Y_LLUM] + [(x, y, M3) for x, y in PCB]
       + [(0, 148, 9), (-150, 140, 9), (150, 60, 9)],                   # sonda, sensor de terra i cables dels llums
       [(0, 0, F)] + [(sx * (IX - 9.25), sy * (IY - 9.25), 18.5) for sx in (-1, 1) for sy in (-1, 1)])
planxa("tapa", "pvc", (-IX - G, IX + G), (-IY - G - 1, IY + G), (Z_TAPA, Z_TAPA + 3),
       VENT + [(sx * a, sy * b, M3) for sx in (-1, 1) for sy in (-1, 1) for a, b in ((IX - 35, IY - 4), (IX - 4, IY - 35))], [(0, 0, F)])
planxa("biga_davant", "pvc", (-IX + 56.5, IX - 56.5), (-IY + 0.5, -IY + 3.5), (Z_SOSTRE + 3.05, Z_TAPA - 0.05))
for n, (sx, sy, _) in RACONS.items():
    afegeix(f"tub_{n}", cil(D_TUB / 2, *Z_TUB, sx * TX, sy * TY) - cil(D_TUB / 2 - 1.3, 0, 700, sx * TX, sy * TY), "tub")

# ---------------------------------------------------------------- aigua: dues caixes iguals i la seva tapa
def trofast(z, gruix=2.0):
    def tronc(d, z0, z1):
        return loft([Plane.XY.offset(z0) * RectangleRounded(CAIXA_BASE[0] - 2 * d, CAIXA_BASE[1] - 2 * d, 22 - d),
                     Plane.XY.offset(z1) * RectangleRounded(CAIXA[0] - 16 - 2 * d, CAIXA[1] - 16 - 2 * d, 22 - d)])
    vora = Plane.XY.offset(z + CAIXA[2] - 3) * RectangleRounded(CAIXA[0], CAIXA[1], 25)
    return tronc(0, z, z + CAIXA[2]) + extrude(vora, 3) - tronc(gruix, z + gruix, z + CAIXA[2] + 0.01), tronc


XF = 65.0                                                               # entrada i sobreeixidor, entre quatre tests
dip, tronc = trofast(0)
afegeix("ref_diposit", dip, "referencia")
saf = trofast(Z_SAF)[0] - cil(8, Z_SAF - 1, Z_SAF + 5, XF, 0) - cil(8, Z_SAF - 1, Z_SAF + 5, -XF, 0)
afegeix("ref_safata", saf, "referencia")
t = caixa(-205, 205, -145, 145, *Z_TAPA_DIP) - cil(12.5, 90, 110, XF, 0) - cil(12.5, 90, 110, -XF, 0) - cil(8, 90, 110, 107, 0)
afegeix("ref_tapa_diposit", t, "referencia")
for i, x in enumerate((-150, 0, 150)):                                     # columnes dins del dipòsit
    c = cil(15, 2.2, 99.9, x, 0) - cil(13.2, 0, 97.5, x, 0)
    for z in (2.2, 40, 75):
        c -= caixa(x - 20, x + 20, -5, 5, z - 0.5, z + 14)
    afegeix(f"columna_{i + 1}", c, "impresa", "columna")
sep = [(x, y) for x in (-170, 170) for y in (-125, 125)] + [(-150, 0), (0, 0), (150, 0)]
for i, (x, y) in enumerate(sep):
    afegeix(f"separador_{i + 1}", cil(9, 103.1, Z_SAF - 0.1, x, y) - cil(6.5, 105, 200, x, y), "impresa", "separador")

z = Z_SAF + 2
s = cil(7.8, Z_SAF - 45, z + NIVELL, -XF, 0) + cil(11.5, z + 0.1, z + 2.2, -XF, 0) - cil(6, 0, 300, -XF, 0)
afegeix("sobreeixidor", s, "impresa")
s = cil(7.8, Z_SAF - 6, z + 2.2, XF, 0) + cil(11.5, z + 0.1, z + 2.2, XF, 0) + cil(5.2, Z_SAF - 20, Z_SAF - 5, XF, 0)
s -= cil(3.2, 0, z + 0.9, XF, 0)
for k in range(6):
    s -= Pos(XF, 0, z + 0.6) * Rot(0, 0, 60 * k) * caixa(0, 13, -0.9, 0.9, 0, 3)
afegeix("entrada_aigua", s, "impresa")
afegeix("ref_bomba", caixa(XF - 20, XF + 20, -34, 10, 3, 40), "referencia")
afegeix("ref_tub_aigua", cil(6.8, 40.1, Z_SAF - 6.2, XF, 0) - cil(5.4, 30, 200, XF, 0), "referencia")

for i, (x, y) in enumerate((x, y) for x in (-131, 0, 131) for y in (-66, 66)):
    afegeix(f"ref_test_{i + 1}", con(46, 64.5, z + 0.1, z + 110, x, y), "referencia")
    planta = Pos(x, y, z + 128) * Sphere(30)
    for j in range(5):
        a = math.radians(72 * j + 25 * i)
        planta += Pos(x + 26 * math.cos(a), y + 26 * math.sin(a), z + 138 + 9 * (j % 3)) * Sphere(21)
    afegeix(f"planta_{i + 1}", planta & cil(400, z + 110.2, 500), "planta")

# ---------------------------------------------------------------- calefactor: dues plaques i sis resistències de 27 ohms
X_NILO = (-190, -62, 62, 190)
for i, y in enumerate((-78, 78)):
    planxa(f"placa_calor_{i + 1}", "alumini", (-200, 200), (y - 34.5, y + 34.5), (111, 111.5), [(x, y, M3) for x in X_NILO])
    for j, x in enumerate((-125, 0, 125)):
        afegeix(f"ref_resistencia_{i + 1}{j + 1}", caixa(x - 14, x + 14, y - 14, y + 14, 111.6, 122), "referencia")
    for j, x in enumerate(X_NILO):                                      # separadors de niló: el PETG s'estovaria
        afegeix(f"ref_nilo_{i}{j}", cil(3, 103.1, 110.9, x, y) - cil(1.3, 90, 120, x, y), "referencia")
    afegeix(f"ref_termic_{i + 1}", caixa(86, 98, y - 10, y + 10, 111.6, 116), "referencia")
afegeix("ref_ntc", caixa(-98, -90, -82, -74, 111.6, 115), "referencia")
# Suport del flotador: penja de la tapa del dipòsit i avisa quan queda poca aigua.
s = cil(7.6, 45, 103.2, 107, 0) + cil(11, 103.1, 106, 107, 0) + cil(9, 45, 51, 107, 0) - cil(5.8, 51, 120, 107, 0) - cil(4.1, 40, 60, 107, 0)
afegeix("suport_nivell", s, "impresa")
afegeix("ref_flotador", cil(4, 20, 58, 107, 0) + cil(9, 18, 40, 107, 0), "referencia")

aigua = tronc(2.6, 2.1, 100) & caixa(-300, 300, -300, 300, 0, 80)
for q in PECES:
    if q.nom.startswith(("columna", "ref_bomba", "ref_tub_a", "suport_nivell", "ref_flotador")):
        aigua -= q.forma
afegeix("aigua", max(aigua.solids(), key=lambda x: x.volume), "aigua")

# ---------------------------------------------------------------- sostre: llums, ventilador, vàlvula, placa i sonda
LLARG_LED = 0
for i, y in enumerate(Y_LLUM):
    planxa(f"barra_llum_{i + 1}", "alumini", (-200, 200), (y - 27.5, y + 27.5), (557, 557.5), [(x, y, M3) for x in X_LLUM])
    for j, dy in enumerate((-15, 15)):
        afegeix(f"ref_led_{i}{j}", caixa(-180, 180, y + dy - 5, y + dy + 5, 554.5, 556.95), "referencia")
        LLARG_LED += 360
    for k, x in enumerate(X_LLUM):
        afegeix(f"suport_llum_{i}{k}", cil(5, 557.6, Z_SOSTRE - 0.1, x, y) - cil(1.3, 500, 600, x, y), "impresa", "suport_llum")
for k, (x, y) in enumerate(PCB):
    afegeix(f"pota_placa_{k + 1}", cil(3.5, Z_SOSTRE + 3.1, 580.9, x, y) - cil(1.7, 500, 600, x, y), "impresa", "pota_placa")
afegeix("ref_ventilador", caixa(-60, 60, -60, 60, Z_SOSTRE + 3, Z_TAPA) - cil(57, 500, 700), "referencia")
v = caixa(-64, 64, -64, 64, 603, 606) - cil(57, 600, 610)
for g in (0, 45, 90, 135):
    v += Rot(0, 0, g) * caixa(-58, 58, -1.2, 1.2, 603, 606)
v += cil(20, 603, 606) - cil(17.5, 600, 610) + cil(39, 603, 606) - cil(36.5, 600, 610)
for sx in (-1, 1):
    for sy in (-1, 1):
        v -= cil(1.7, 600, 610, sx * 52.5, sy * 52.5)
for k in range(4):                                                      # pues que guien el disc
    v += Rot(0, 0, 90 * k) * cil(1.5, 605.9, 627, 62.3, 0)
afegeix("reixa_valvula", v, "impresa")
afegeix("ref_disc", cil(60, 606.1, 606.5), "referencia")
b = cil(79, 630, 632)
for x, y, _ in VENT:
    b += cil(4.2, 606.1, 631, x, y)
    b -= cil(1.3, 600, 621, x, y)
afegeix("barret", b, "impresa")
afegeix("ref_placa", caixa(95, 195, -50, 30, 581, 594) - sum([cil(1.6, 500, 600, x, y) for x, y in PCB], start=cil(0.5, 0, 1)), "referencia")
for n, c in (("esq", (-218, -65, -62, 62)), ("davant", (-165, 165, -160, -64)), ("darrere", (-165, 165, 64, 160))):
    afegeix(f"suro_sostre_{n}", caixa(*c, 575.1, 595), "suro")

s = cil(6, 455, 571.9, 0, 148) + cil(10, 569.5, 571.9, 0, 148) + con(15, 6, 447, 460, 0, 148) + cil(15, 410, 447.1, 0, 148)
s -= cil(4.2, 400, 600, 0, 148) + cil(13.2, 400, 446, 0, 148)
for k in range(6):
    for g in (45, 135):
        s -= Pos(0, 148, 414 + 5.4 * k) * Rot(0, 0, g) * caixa(-20, 20, -8, 8, 0, 2.4)
afegeix("sonda", s, "impresa")
pom = Pos(0, -IY - G - 0.1, 470) * Rot(90, 0, 0) * (con(8, 11, 0, 18) - cil(1.3, -1, 14))
afegeix("pom", pom, "impresa")
for k, x in enumerate((-IX + 46, IX - 46)):                             # imants de 10 mm: 3 mm al suport i 2 mm a la porta
    afegeix(f"ref_imant_fix_{k + 1}", Pos(x, -IY + 5.2, Z_ESC[0]) * Rot(90, 0, 0) * Cylinder(5, 3, align=BAIX), "referencia")
    afegeix(f"ref_imant_porta_{k + 1}", Pos(x, -IY + 2.05, Z_ESC[0]) * Rot(90, 0, 0) * Cylinder(5, 2, align=BAIX), "referencia")
# Clip per al cable del sensor de terra: s'agafa al tub sense tocar els panells.
c = cil(9.9, 0, 10) - cil(8.05, -1, 11) - Pos(-6.2, 6.2, 0) * Rot(0, 0, 45) * Box(30, 13.2, 40)
c += cil(4, 0, 10, 9.0, -9.0) - cil(2.3, -1, 11, 9.0, -9.0) - cil(8.05, -1, 11) - Pos(12, -12, 0) * Rot(0, 0, 45) * Box(3, 6, 40)
c &= caixa(-7.8, 30, -30, 7.8, -1, 11)
for k, z in enumerate((300, 460)):
    afegeix(f"clip_cable_{k + 1}", Pos(-TX, TY, z) * c, "impresa", "clip_cable")

# ---------------------------------------------------------------- comprovacions
def volum_comu(a, b):
    c = a & b
    return 0.0 if not c else c.volume if hasattr(c, "volume") else sum(x.volume for x in c)


def es_toquen(A, B):
    return not (A.max.X <= B.min.X or B.max.X <= A.min.X or A.max.Y <= B.min.Y or B.max.Y <= A.min.Y
                or A.max.Z <= B.min.Z or B.max.Z <= A.min.Z)


def solapaments():
    caixes = [p.forma.bounding_box() for p in PECES]
    for (i, a), (j, b) in combinations(enumerate(PECES), 2):
        if es_toquen(caixes[i], caixes[j]) and (v := volum_comu(a.forma, b.forma)) > 1:
            yield f"XOC    {a.nom} / {b.nom}: {v:.0f} mm3"


def cap_al_llit(forma):
    vs = [(v.X, v.Y, v.Z) for v in forma.vertices()]
    for e in forma.edges():
        vs += [(p.X, p.Y, p.Z) for p in (e.position_at(t) for t in (0.2, 0.4, 0.6, 0.8))]
    v = np.array(vs)
    millor = None
    for eix in (2, 1, 0):
        a, b = [k for k in range(3) if k != eix]
        for g in range(0, 91, 3):
            c, s_ = math.cos(math.radians(g)), math.sin(math.radians(g))
            m = (np.ptp(v[:, a] * c - v[:, b] * s_), np.ptp(v[:, a] * s_ + v[:, b] * c), np.ptp(v[:, eix]))
            r = max(m[i] / LLIT[i] for i in range(3))
            if millor is None or r < millor[0] - 1e-9:
                millor = (r, m, g)
        if millor[0] <= 1:                                        # plana si hi cap; si no, es posa dreta
            break
    return millor


def massa(forma, h=0.6):
    """Grams amb parets d'1,2 mm i un 15 % de farciment, comptats amb vòxels."""
    v, t = forma.tessellate(0.1, 0.3)
    tri = np.array([(p.X, p.Y, p.Z) for p in v])[np.array(t)]
    mi = tri.min((0, 1)) - 3 * h + np.array([0.0137, 0.0071, 0.0193])
    g = np.zeros((np.ceil((tri.max((0, 1)) - mi) / h) + 3).astype(int), bool)
    for a, b, c in (tri - mi) / h:
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9:
            continue
        lo = np.floor(np.min((a, b, c), 0)[:2]).astype(int)
        hi = np.ceil(np.max((a, b, c), 0)[:2]).astype(int) + 1
        X, Y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]), indexing="ij")
        u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        w = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        m = (u >= 0) & (w >= 0) & (u + w < 1)
        z = np.ceil(u * a[2] + w * b[2] + (1 - u - w) * c[2]).astype(int)
        np.logical_xor.at(g, (X[m], Y[m], z[m]), True)
    g = np.logical_xor.accumulate(g, axis=2)
    nucli = g
    for _ in range(2):
        n = nucli.copy()
        for eix in range(3):
            n &= np.roll(nucli, 1, eix) & np.roll(nucli, -1, eix)
        nucli = n
    if abs(g.sum() * h ** 3 / forma.volume - 1) > 0.25:
        raise ValueError("els vòxels no quadren amb el volum")
    return forma.volume * (1 - 0.85 * nucli.sum() / g.sum()) * DENSITAT_PETG


def moviments():
    """La porta s'inclina, puja 10 mm i surt; amb la porta fora, la safata s'aixeca i surt per davant."""
    porta = [p for p in PECES if p.nom.startswith(("porta", "pom", "ref_imant_porta"))]
    safata = [p for p in PECES if p.nom in ("ref_safata", "sobreeixidor", "entrada_aigua", "ref_tub_aigua", "ref_bomba")]
    pots = [p for p in PECES if p.nom.startswith(("ref_test", "planta"))]
    fixes = [p for p in PECES if p not in porta]
    sense = [p for p in fixes if p not in safata + pots and p.nom != "aigua"]
    # La bomba penja de la safata: primer amunt (la tapa del dipòsit puja amb la bomba) i després endavant.
    tapa = [p for p in sense if p.nom.startswith(("ref_tapa_dip", "separador", "placa_calor", "ref_resist", "ref_nilo", "ref_termic", "ref_ntc",
                                                      "suport_nivell", "ref_flotador"))]
    sense = [p for p in sense if p not in tapa]
    diposit = [p for p in sense if p.nom.startswith(("ref_diposit", "columna"))]
    resta = [p for p in sense if p not in diposit]
    casos = [("porta", porta, fixes, [(0, 0, 0, 0.5), (0, 0, 5, 0.5), (0, 0, 10.5, 0.5), (0, -60, 10.5, 0.5)]),
             ("safata", safata + tapa, sense, [(0, 0, 40), (0, 0, 110), (0, -100, 110), (0, -250, 110)]),
             ("diposit", diposit, resta, [(0, 0, 16), (0, -100, 16), (0, -250, 16)])]
    for nom, mobils, quiets, passos in casos:
        for pas in passos:
            for m in mobils:
                gir = pas[3] if len(pas) > 3 else 0                     # la porta s'inclina abans de pujar
                eix = Pos(0, -IY - G, 3)
                f = Pos(*pas[:3]) * eix * Rot(gir, 0, 0) * Pos(0, IY + G, -3) * m.forma
                for q in quiets:
                    if es_toquen(f.bounding_box(), q.forma.bounding_box()) and volum_comu(f, q.forma) > 1:
                        yield f"MOU    {nom} {pas}: {m.nom} topa amb {q.nom}"



def cargols():
    """Cada forat de cargol M3 ha de tenir material tot al voltant: el cap necessita 6 mm."""
    for nom, (_, w, h, fs) in FORATS.items():
        for k, (u, v, d, forma) in enumerate(fs, 1):
            if d != M3:
                continue
            if min(u, v, w - u, h - v) < 4:
                yield f"FORAT  {nom}, {k}: massa a prop de la vora"
            for u2, v2, d2, f2 in fs:
                a, b = abs(u - u2), abs(v - v2)
                dist = {"rodó": math.hypot(a, b), "quadrat": max(a, b), "octàgon": max(a, b, (a + b) / math.sqrt(2))}[f2] - d2 / 2
                if (u, v) != (u2, v2) and dist < 3.2:
                    yield f"FORAT  {nom}, {k}: el cap no recolza bé ({dist:.1f} mm)"


COLORS = {"impresa": Color(0.18, 0.42, 0.36), "policarbonat": Color(0.75, 0.9, 0.95, 0.3), "pvc": Color(0.96, 0.95, 0.92),
          "suro": Color(0.93, 0.93, 0.96), "alumini": Color(0.78, 0.8, 0.83), "tub": Color(0.6, 0.63, 0.66),
          "referencia": Color(0.55, 0.58, 0.62), "aigua": Color(0.3, 0.6, 0.85, 0.5), "planta": Color(0.35, 0.6, 0.3)}


def main():
    errors = 0
    for p in PECES:
        if len(p.forma.solids()) != 1 or not p.forma.is_valid:
            print(f"  FALLA  {p.nom}: {len(p.forma.solids())} sòlids, vàlida={p.forma.is_valid}")
            errors += 1
    for e in [*solapaments(), *moviments(), *cargols()]:
        print("  " + e)
        errors += 1

    (SORTIDA / "stl").mkdir(parents=True, exist_ok=True)
    for vell in (SORTIDA / "stl").glob("*.stl"):
        vell.unlink()
    models = {}
    for p in PECES:
        if p.tipus == "impresa":
            models.setdefault(p.stl, []).append(p)
    total = 0.0
    with open(SORTIDA / "peces_impreses.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Fitxer STL", "Quantitat", "X al llit", "Y al llit", "Alçada", "Gir (graus)", "Grams cadascuna"])
        for nom, ps in models.items():
            r, m, g = cap_al_llit(ps[0].forma)
            if r > 1:
                print(f"  NO HI CAP  {nom}: {m[0]:.0f} x {m[1]:.0f} x {m[2]:.0f}")
                errors += 1
            pes = massa(ps[0].forma)
            total += pes * len(ps)
            w.writerow([nom + ".stl", len(ps), *(round(x) for x in m), g, round(pes, 1)])
            print(f"  {len(ps)} x {nom}: {m[0]:.0f} x {m[1]:.0f} x {m[2]:.0f}, {pes:.1f} g")
            export_stl(ps[0].forma, str(SORTIDA / "stl" / f"{nom}.stl"), tolerance=0.05, angular_tolerance=0.2)
    fills = []
    for p in PECES:
        p.forma.label, p.forma.color = p.nom, COLORS[p.tipus]
        fills.append(p.forma)
    export_step(Compound(label="v3", children=fills), str(SORTIDA / "v3.step"))

    bb = Compound([p.forma for p in PECES]).bounding_box().size
    print(f"Mida: {bb.X:.0f} x {bb.Y:.0f} x {bb.Z:.0f} mm")
    print(f"Peces impreses: {sum(len(x) for x in models.values())}, de {len(models)} models, {total / 1000:.2f} kg")
    with open(SORTIDA / "forats.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Peça", "Des de l'esquerra (mm)", "Des de baix (mm)", "Mida (mm)", "Forma"])
        for nom, (_, _, _, forats) in FORATS.items():
            w.writerows([nom, *(str(round(q, 1)).replace(".", ",") for q in (u, v, d)), forma] for u, v, d, forma in forats)
    suro = sum(p.forma.volume for p in PECES if p.nom.startswith("suro_sostre")) / 19.9
    print(f"Suro al sostre: {suro / (4 * IX * IY) * 100:.0f} % de la superfície")
    print(f"Tires LED: {LLARG_LED / 1000:.2f} m")
    print(f"Entrada d'aire per darrere: {((2 * IX - 120) * Z_DARRERE + 120 * (Z_DARRERE - 13)) / 100:.0f} cm2; "
          f"vàlvula de dalt: {2 * math.pi * 60 * 23 / 100:.0f} cm2")
    v = next(p for p in PECES if p.nom == "aigua").forma.volume / 1e6
    area = CAIXA_BASE[0] * CAIXA_BASE[1] - 6 * math.pi * 47 ** 2
    print(f"Dipòsit: {v:.1f} L; inundar la safata: {area * NIVELL / 1e6:.1f} L")
    print(f"De la terra als llums: {554 - 239} mm")
    print("ERRORS:", errors)
    return errors


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
