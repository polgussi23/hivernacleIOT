"""Estructura de l'hivernacle v2 (500 x 400 x 600 mm), versió 0.5.

Regles del disseny:
- Tot el que es compra en planxa és un RECTANGLE sense forats: es demana tallat a mida.
- Tots els forats, reixes i encaixos són en peces impreses (Ender-3 V3 KE, 220 x 220 x 240).

Eixos en mm: X amplada (0 = esquerra), Y fondària (0 = davant), Z alçada.

Ús:  uv run python estructura.py
"""
from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
from build123d import (Align, Box, Color, Compound, Cone, Cylinder, Plane, Polyline, Pos, Rot, Sphere,
                       Vector, export_step, export_stl, extrude, make_face, mirror)

SORTIDA = Path(__file__).parent / "sortida"

# ---------------------------------------------------------------- mides generals
W, D, H = 500.0, 400.0, 600.0
TUB = 20.0            # tub quadrat d'alumini
TUB_LLARG = 498.0     # un tub d'1 m partit per la meitat
FORAT_TUB = 20.4
COL = 26.0            # costat exterior de la columna impresa
F0 = (COL - FORAT_TUB) / 2
CC = 31.5             # centre del conducte (aigua o cables), des de la cantonada
CO = 39.5             # fins on arriba el conducte
D_COND = 11.0         # conducte rodó de l'aigua, a la columna esquerra del darrere
# Conducte dels cables, a la columna dreta del darrere: ranura de 10,5 x 27 mm (x0, x1, y0, y1 des de la cantonada)
RC = (27.5, 38.0, 11.0, 38.0)
Z_FINESTRA = (440.0, 468.0)   # per on surten els cables del sostre

LLAVI = 2.4
PC = 4.0              # panells transparents
PL = 3.0              # planxa opaca (PVC espumat)
TG = 2 * PL           # terra i base del calaix: dues planxes encolades
RAN_PC = PC + 0.4
RAN_PL = PL + 0.4

Z_FONS = 7.0                      # cara inferior de la planxa de sota
Z_BASE = 10.4                     # damunt de la planxa de sota
Z_CARTELA, Z_MARC = 119.0, 125.0  # cartela de la cantonada i marc intermedi
Z_TERRA = 130.0                   # cara inferior del terra de la cambra
Z_GUIA = 145.0
Z_TAPA = 518.0                    # on es recolza el sostre
Z_JUNTA = (Z_GUIA + Z_TAPA) / 2
Z_SOSTRE = H - PL

LLIT = (216.0, 216.0, 236.0)      # volum útil amb marge
DENSITAT_PETG = 1.27e-3           # g/mm3


def bx(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def cz(x, y, d, z0, z1):
    return Pos(x, y, z0) * Cylinder(d / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def cy(x, z, d, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(d / 2, y1 - y0)


def cx(y, z, d, x0, x1):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(d / 2, x1 - x0)


def mx(s):
    return mirror(s, about=Plane.YZ.offset(W / 2))


def my(s):
    # Plane.XZ mira cap a -Y
    return mirror(s, about=Plane.XZ.offset(-D / 2))


# ---------------------------------------------------------------- registre de peces
@dataclass
class Peca:
    nom: str
    forma: object
    tipus: str      # impresa | planxa | pc | tub | referencia
    stl: str = ""   # nom del fitxer STL; les peces iguals el comparteixen


PECES: list[Peca] = []
ALTERNATIVES: list[tuple[Peca, tuple]] = []   # peces que en substitueixen d'altres segons la versió


def afegeix(nom, forma, tipus, stl=""):
    PECES.append(Peca(nom, forma, tipus, stl or (nom if tipus == "impresa" else "")))


# ---------------------------------------------------------------- cantonades
def bracos(ranura, z0, z1, davant, z_topall=None):
    """Guies per als panells. Al davant només hi ha un topall: la porta i els frontals s'obren."""
    e = LLAVI + ranura
    s = bx(0, LLAVI, COL - 1, 36, z0, z1) + bx(e, e + LLAVI, COL - 1, 36, z0, z1)
    if davant:
        return s + bx(COL - 1, 36, 9.0, 11.4, z_topall or z0, z1)
    return s + bx(COL - 1, 36, 0, LLAVI, z0, z1) + bx(COL - 1, 36, e, e + LLAVI, z0, z1)


def alleugeriment(z0, z1):
    """Rebaixos a les parets de la columna: el tub toca als cantons i la paret queda d'1,5 mm."""
    a, b, c = F0 - 1.3, COL - F0 + 1.3, 6.5
    return bx(a, b, COL / 2 - c, COL / 2 + c, z0, z1) + bx(COL / 2 - c, COL / 2 + c, a, b, z0, z1)


def buit_conducte(conducte, z0, z1):
    return cz(CC, CC, D_COND, z0, z1) if conducte == "aigua" else bx(*RC, z0, z1)


def cantonada_base(davant, conducte=None):
    s = bx(0, 66, 0, 66, 0, Z_FONS - 0.2)                                    # peu
    s += bx(0, 3, 0, 66, 0, Z_BASE) + bx(0, 66, 0, 3, 0, Z_BASE)    # abraça la planxa
    s += bx(0, COL, 0, COL, Z_BASE, Z_MARC)
    s += bracos(RAN_PL, Z_BASE, Z_CARTELA + 1, davant, z_topall=19.0)
    s += bx(0, 66, 0, 66, Z_CARTELA, Z_MARC)                        # cartela
    s -= bx(F0, COL - F0, F0, COL - F0, 30, Z_MARC + 1)             # el tub s'atura a z = 30
    s -= alleugeriment(45, Z_CARTELA - 8)
    if conducte:
        s -= buit_conducte(conducte, Z_CARTELA - 1, Z_MARC + 1)
    for x, y in ((20 + 9, 50), (50, 20)):
        s -= cz(x, y, 3.4, Z_CARTELA - 1, Z_MARC + 1)
    return s


def guia(davant, z0, z1, a_baix, conducte=None, frontissa=False):
    s = bx(0, COL, 0, COL, Z_MARC if a_baix else z0, z1)
    zc = (Z_TERRA + TG + 0.2) if a_baix else z0
    if conducte == "aigua":
        s += cz(CC, CC, D_COND + 3.2, zc, z1) + bx(23, CC, 23, CC, zc, z1)
        s += bx(23, CO, 23, CO, 297, 317)                         # cara plana per al suport del reg
    elif conducte == "cables":
        s += bx(COL - 1, CO, 9.6, CO, zc, z1)
    s += bracos(RAN_PC, z0 + (0.2 if a_baix else 0), z1, davant)
    if frontissa:
        s += bx(COL - 1, 36, 0, 10, z1 - 4.5, z1)
        s -= cz(32, 4.6, 4.4, z1 - 7, z1 + 1)
    s -= bx(F0, COL - F0, F0, COL - F0, 0, H)
    s -= alleugeriment(z0 + 12, z1 - (60 if frontissa else 12))
    if conducte == "aigua":                                       # el tub surt cap al repartidor
        s -= buit_conducte(conducte, 0, H) + bx(CC, CO + 1, CC - 5, CC + 5, z1 - 16, z1 + 1)
    elif conducte == "cables" and a_baix:
        s -= buit_conducte(conducte, 0, H)
        s -= bx(RC[0], CO + 1, 11.5, 20, 257, 269)                # cables del calefactor
        s -= bx(RC[0], CO + 1, 20, 30, 283, 292)                  # cable del sensor de terra
    elif conducte == "cables":                                    # tapat per dalt: no hi entra humitat del sostre
        s -= buit_conducte(conducte, 0, z1 - 2)
        s -= bx(RC[0], CO + 1, 17, 32, *Z_FINESTRA)
        s -= bx(RC[0], CO + 1, 18.5, 30.5, 386, 398)              # cable del BME280, tapat pel seu suport
        s += bx(CO - 0.5, CO + 1.8, 21.5, 27.5, 345, 380) + bx(CO + 1.8, CO + 3.4, 18.5, 30.5, 345, 380)   # carril
    return s


# Caixa de connexions, integrada a la cantonada dreta del darrere. S'imprimeix cap per avall.
CX = (COL, 85.0, 8.8, 49.0)
Z_CAIXA = 540.0
CARGOLS_CAIXA = ((31.6, 14.4), (79.4, 14.4), (31.6, 43.4), (79.4, 43.4))
ENDOLL = (57.0, 29.0)


def caixa_connexions():
    x0, x1, y0, y1 = CX
    s = bx(x0 - 1, x1, y0, y1, Z_CAIXA, Z_SOSTRE) - bx(x0 + 2, x1 - 2, y0 + 2, y1 - 2, Z_CAIXA - 1, Z_SOSTRE - 2.4)
    for x, y in CARGOLS_CAIXA:
        s += cz(x, y, 7.6, Z_CAIXA, Z_SOSTRE - 1) & bx(x0, x1, y0, y1, Z_CAIXA, Z_SOSTRE)
        s -= cz(x, y, 2.6, Z_CAIXA - 1, Z_CAIXA + 10)
    return s - cy(34, 568, 10, y1 - 4, y1 + 1)                    # sortida cap a la canaleta


def cantonada_sostre(caixa=False):
    s = bx(0, COL, 0, COL, Z_TAPA + 0.2, Z_SOSTRE)
    if caixa:
        s += caixa_connexions()
    s += bracos(RAN_PL, Z_TAPA + 0.2, Z_SOSTRE, False)
    s += bx(0, 50, 0, 50, 589, Z_SOSTRE)
    s += bx(0, 3, 0, 50, 589, H) + bx(0, 50, 0, 3, 589, H)
    r0, r1 = LLAVI, LLAVI + RAN_PL
    s -= bx(r0, r1, 27.5, 51, 500, Z_SOSTRE) + bx(27.5, 51, r0, r1, 500, Z_SOSTRE)
    rp = LLAVI + RAN_PC                                             # a baix hi entra el policarbonat, més gruixut
    s -= bx(r0, rp, 27.5, 51, 500, 528) + bx(27.5, 51, r0, rp, 500, 528)
    s -= bx(F0 - 0.2, COL - F0 + 0.2, F0 - 0.2, COL - F0 + 0.2, 500, 530)
    return s


for nom, davant, t, cond in (("davant_esq", True, lambda s: s, None), ("davant_dre", True, mx, None),
                             ("darrere_esq", False, my, "aigua"),
                             ("darrere_dre", False, lambda s: mx(my(s)), "cables")):
    afegeix(f"cantonada_base_{nom}", t(cantonada_base(davant, cond)), "impresa")
    afegeix(f"guia_baixa_{nom}", t(guia(davant, Z_GUIA, Z_JUNTA, True, cond)), "impresa")
    # el tub de reg ja ha sortit: a dalt només continua el conducte dels cables
    afegeix(f"guia_alta_{nom}", t(guia(davant, Z_JUNTA, Z_TAPA, False, cond if cond == "cables" else None,
                                      frontissa=(nom == "davant_esq"))), "impresa")
    afegeix(f"cantonada_sostre_{nom}", t(cantonada_sostre(caixa=(cond == "cables"))), "impresa")
    afegeix(f"tub_{nom}", t(bx(3, 23, 3, 23, 30, 30 + TUB_LLARG) - bx(4, 22, 4, 22, 29, 600)), "tub")


# ---------------------------------------------------------------- marc intermedi
def perfil_marc(llarg0, llarg1, eix, porta=False):
    """Perfil del marc. `eix` = 'x' (davant/darrere) o 'y' (laterals)."""
    def b(a0, a1, t0, t1, z0, z1):
        return bx(a0, a1, t0, t1, z0, z1) if eix == "x" else bx(t0, t1, a0, a1, z0, z1)
    s = b(llarg0, llarg1, 0, 9.2, Z_MARC, Z_GUIA)
    s += b(llarg0, llarg1, 9.2, CO, Z_MARC, Z_TERRA + TG)
    s += b(llarg0, llarg1, CO, 52, Z_MARC, Z_TERRA)          # repisa del terra
    if porta:
        s += b(max(llarg0, 37), min(llarg1, W - 37), 9.2, 17, Z_TERRA, Z_GUIA + 10)  # topall
    else:
        s -= b(llarg0 - 1, llarg1 + 1, LLAVI, LLAVI + RAN_PC, 137, Z_GUIA + 1)
        total = W if eix == "x" else D
        l0, l1 = max(llarg0, 66.5), min(llarg1, total - 66.5)
        e = LLAVI + RAN_PL
        s += b(l0, l1, 0, LLAVI, 110, Z_MARC) + b(l0, l1, e, e + LLAVI, 110, Z_MARC)
    return s


# Pletina que uneix per sota les dues meitats de cada costat del marc (4 peces iguals).
Z_PLETINA = Z_CARTELA                                            # 6 mm, enrasada amb la cartela
CARGOLS_PLETINA = ((15, 22), (15, 36), (38, 22), (38, 36))       # (distància a la junta, fondària)


def forats_marc(s, junta, eix):
    for d, t in CARGOLS_PLETINA:
        x, y = (junta - d, t) if eix == "x" else (t, junta - d)
        s -= cz(x, y, 2.6, Z_MARC - 1, Z_MARC + 8)
    return s


def pletina_marc():
    """Dibuixada al costat de davant. L'osca deixa passar el muntant central."""
    c = W / 2
    s = bx(c - 47, c + 47, 16, 52, Z_PLETINA, Z_MARC) - bx(c - 10.4, c + 10.4, 15, 30.3, 100, 130)
    for d, t in CARGOLS_PLETINA:
        for x in (c - d, c + d):
            s -= cz(x, t, 3.4, Z_PLETINA - 1, Z_MARC + 1)
            s -= Pos(x, t, Z_PLETINA) * Cone(3.3, 1.7, 1.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return s


def marc_frontal(porta, conducte=None):
    """Meitat esquerra."""
    s = perfil_marc(COL + 0.2, W / 2 - 0.1, "x", porta)
    s -= bx(COL - 1, 52.2, COL - 0.2, 60, 100, 160)           # lloc per al marc lateral
    s -= cz(50, 20, 2.6, Z_MARC - 1, Z_MARC + 8)
    if conducte:
        s -= buit_conducte(conducte, 100, 160)
    return forats_marc(s, W / 2, "x")


def marc_lateral(conducte):
    """Lateral esquerre, meitat de davant. Només les del darrere porten conducte."""
    s = perfil_marc(COL + 0.2, D / 2 - 0.1, "y")
    if conducte:
        s -= buit_conducte(conducte, 100, 160)
    s -= bx(COL - 0.2, 60, 0, COL + 0.2, 100, 160)
    s -= cz(29, 50, 2.6, Z_MARC - 1, Z_MARC + 8)
    return forats_marc(s, D / 2, "y")


fr = marc_frontal(True)
IMANT = (436.0, 150.0)
afegeix("marc_davant_esq", fr - cz(32, 4.6, 4.4, Z_GUIA - 7, Z_GUIA + 1), "impresa")
afegeix("marc_davant_dre", mx(fr) - cy(IMANT[0], IMANT[1], 6.2, 8.5, 12.4), "impresa")
dr = marc_frontal(False)
afegeix("marc_darrere_esq", my(dr), "impresa")
afegeix("marc_darrere_dre", mx(my(marc_frontal(False, "cables"))), "impresa")
for nom, t in (("esq_davant", lambda s: s), ("esq_darrere", my), ("dre_davant", mx),
               ("dre_darrere", lambda s: mx(my(s)))):
    afegeix(f"marc_{nom}", t(marc_lateral({"esq_darrere": "aigua", "dre_darrere": "cables"}.get(nom))), "impresa")

pl = pletina_marc()
pl_esq = Pos(0, D / 2, 0) * Rot(0, 0, -90) * Pos(-W / 2, 0, 0) * pl
for nom, forma in (("davant", pl), ("darrere", my(pl)), ("esq", pl_esq), ("dre", mx(pl_esq))):
    afegeix(f"pletina_marc_{nom}", forma, "impresa", "pletina_marc")

# ---------------------------------------------------------------- panells comprats (rectangles)
MIG = LLAVI + 0.2
afegeix("planxa_sota", bx(3.5, 496.5, 3.5, 396.5, Z_FONS, Z_FONS + PL), "planxa")
lat = bx(MIG, MIG + PL, 28.5, 371.5, 10.5, 118.5)
afegeix("planxa_base_esq", lat, "planxa")
afegeix("planxa_base_dre", mx(lat), "planxa")
X_CON = 385.0
afegeix("planxa_base_darrere", my(bx(28.5, X_CON, MIG, MIG + PL, 10.5, 118.5)), "planxa")
afegeix("planxa_enva", bx(250 - PL / 2, 250 + PL / 2, 14.5, 386.5, 10.5, 118.5), "planxa")
Y_DESG = 95.0                                                   # fins on arriba la peça del desguàs
afegeix("planxa_terra_dreta", bx(250.5, 460, 40, 360, Z_TERRA, Z_TERRA + TG), "planxa")
afegeix("planxa_terra_esquerra", bx(40, 249.5, Y_DESG + 0.5, 360, Z_TERRA, Z_TERRA + TG), "planxa")
afegeix("planxa_calaix", bx(30, 232, 9, 354, 12, 12 + TG), "planxa")

lat = bx(MIG, MIG + PC, 28.5, 371.5, 137.5, 526.5)
afegeix("pc_lateral_esq", lat, "pc")
afegeix("pc_lateral_dre", mx(lat), "pc")
Z_REIXA = 248.5
afegeix("pc_darrere", my(bx(28.5, 471.5, MIG, MIG + PC, Z_REIXA + 1, 526.5)), "pc")
afegeix("porta", bx(36.5, 465.5, MIG, MIG + PC, 147, 513), "pc")

lat = bx(MIG, MIG + PL, 28.5, 371.5, 528.5, Z_SOSTRE - 0.5)
afegeix("planxa_sostre_esq", lat, "planxa")
afegeix("planxa_sostre_dre", mx(lat), "planxa")
afegeix("planxa_sostre_darrere", my(bx(28.5, 471.5, MIG, MIG + PL, 528.5, Z_SOSTRE - 0.5)), "planxa")
afegeix("planxa_sostre_davant", bx(28.5, 471.5, MIG, MIG + PL, 520.5, Z_SOSTRE - 0.5), "planxa")
sup = bx(3.5, 496.5, 3.5, 124.5, Z_SOSTRE, H)
afegeix("planxa_dalt_davant", sup, "planxa")
afegeix("planxa_dalt_darrere", my(sup), "planxa")

# ---------------------------------------------------------------- reixa d'entrada d'aire
X_ALETES = {"dreta": (40.5, 175.5), "esquerra": (324.5, 459.5)}   # han de passar entre els conductes de les columnes
Z_FILES = ((148.0, 190.0), (198.0, 236.0))      # dues files de ranures, cadascuna amb la seva aleta


def tram_reixa(i, cega=False):
    """Un terç de la reixa, dibuixat al davant. Retorna (peça, pas d'aire en cm2, x0, x1 de les ranures)."""
    x0 = 28.5 + i * 443 / 3 + (0.1 if i else 0)
    x1 = 28.5 + (i + 1) * 443 / 3 - (0.1 if i < 2 else 0)
    s = bx(x0, x1, MIG, MIG + PC, 137.5, Z_REIXA)
    l0, l1 = max(x0, 36.5), min(x1, W - 36.5)
    e = LLAVI + RAN_PC
    s += bx(l0, l1, 0, LLAVI, Z_REIXA - 4, Z_REIXA + 8) + bx(l0, l1, e, e + LLAVI, Z_REIXA - 4, Z_REIXA + 8)
    pas, ample = 7.2, 5.4
    s0, s1 = max(l0 + 4, 43.5), min(l1 - 4, W - 43.5)             # l'aleta ha de tapar totes les ranures
    n = int((s1 - s0 + pas - ample) // pas)
    inici = (s0 + s1) / 2 - (n * pas - (pas - ample)) / 2
    # si la peça sobresurt cap a dins, la ranura del panell es refà després
    s += bx(l0, l1, LLAVI, e, Z_REIXA - 4, Z_REIXA)
    if cega:
        return s, 0.0, l0, l1
    for za, zb in Z_FILES:
        for k in range(n):
            s -= bx(inici + k * pas, inici + k * pas + ample, 0, 10, za, zb)
    return s, sum(n * ample * (zb - za) for za, zb in Z_FILES) / 100, l0, l1


# Aletes de làmina fina, penjades de la vora de dalt per dins: els extractors les obren i el seu pes les tanca.
AREA_REIXA = 0.0
for i, nom in ((0, "dreta"), (2, "esquerra")):
    s, area, l0, l1 = tram_reixa(i)
    AREA_REIXA += area
    afegeix(f"reixa_{nom}", my(s), "impresa")
    for f, (za, zb) in enumerate(Z_FILES):
        dalt = zb + 7
        afegeix(f"ref_aleta_{nom}_{f + 1}", my(bx(*X_ALETES[nom], 6.8, 7.1, za - 1, dalt)), "referencia")

# Tram central: reixa a la versió base, panell cec amb el mòdul de calor a l'altra.
s, AREA_CENTRE, l0, l1 = tram_reixa(1)
ALTERNATIVES.append((Peca("reixa_centre", my(s), "impresa", "reixa_centre"),
                     ("panell_calefactor", "canal_calefactor", "ref_calefactor", "ref_escut",
                      "ref_separador_1", "ref_separador_2", "ref_separador_3", "ref_separador_4")))

XH, ZH = 250.0, 218.0                          # centre del mòdul de calor
SEPARADOR = 25.0                               # niló M3: 10 mm, escut d'alumini i 15 mm més
Y_PAN = D - MIG - PC                           # cara interior del panell
s = my(tram_reixa(1, cega=True)[0])
FORATS_H = [(XH + dx, ZH + dz) for dx in (-37.5, 37.5) for dz in (-20, 20)]
for x, z in FORATS_H:
    s -= cy(x, z, 3.4, Y_PAN - 3, D + 1) + cy(x, z, 6.4, D - MIG - 1.8, D + 1)
# Visera a dues aigües, unida al panell: les gotes cauen als costats del mòdul.
perfil = Polyline((-58, 256), (0, 272), (58, 256), (58, 258.2), (0, 274.2), (-58, 258.2), close=True)
vis = Pos(XH, Y_PAN - 0.2, 0) * extrude(Plane.XZ * make_face(perfil), Y_PAN - 0.2 - 318)
paret = Polyline((-58, 250), (58, 250), (58, 258), (0, 274), (-58, 258), close=True)
vis += Pos(XH, Y_PAN - 0.2, 0) * extrude(Plane.XZ * make_face(paret), 2.4)
afegeix("panell_calefactor", s + vis, "impresa")

yh = Y_PAN - SEPARADOR
afegeix("ref_calefactor", bx(XH - 43.75, XH + 43.75, yh - 42, yh, ZH - 30, ZH + 30), "referencia")
sep = None
for i, (x, z) in enumerate(FORATS_H):
    t = cy(x, z, 6, yh + 0.1, Y_PAN - 0.1)
    afegeix(f"ref_separador_{i + 1}", t, "referencia")
    sep = t if sep is None else sep + t
afegeix("ref_escut", bx(XH - 55, XH + 55, Y_PAN - 10.5, Y_PAN - 10, ZH - 30, ZH + 28) - sep, "referencia")
# Cables del mòdul: canaleta enganxada al policarbonat, des de la columna fins sota la visera.
s = bx(311, 460.2, 379, Y_PAN - 0.2, 258, 270) - bx(310, 461, 380.4, Y_PAN - 1.6, 259.4, 271)
for x in (340, 385, 430):
    s -= cz(x, 386, 3, 257, 260)               # desguàs de la condensació
afegeix("canal_calefactor", s, "impresa")

# ---------------------------------------------------------------- base: frontals, envà, connectors
muntant = bx(240, 260, 2, 30, 10.5, 124.7) + bx(236, 240, 9, 14, 10.5, 124.7) + bx(260, 272, 9, 14, 10.5, 124.7)
muntant -= bx(249.8 - PL / 2, 250.2 + PL / 2, 14, 31, 0, 119)
for z in (35, 100):
    muntant -= cy(266, z, 2.6, 8, 15)
afegeix("muntant_central", muntant, "impresa")
afegeix("suport_enva", bx(240, 260, 366, 389.4, 10.5, 109.5) - bx(249.8 - PL / 2, 250.2 + PL / 2, 365, 387, 0, 200), "impresa")

frontal = bx(26.4, 239.6, 3, 7, 11, 124) - bx(26, 66.5, 2, 8, 118.5, 125)
calaix = frontal + bx(40, 222, 7, 24, 11, 14.5 + TG) - bx(29.5, 232.5, 8.8, 25, 11.8, 12.2 + TG)
calaix -= bx(93, 173, 0, 10, 106, 130)                           # tirador
afegeix("frontal_calaix", calaix, "impresa")
tapa = mx(frontal) + bx(454, 462, 7, 14, 40, 90) + bx(454, 473.4, 11.7, 14, 40, 90)
for z in (35, 100):
    tapa -= cy(266, z, 3.4, 0, 9)
for i in range(3):
    tapa -= cy(330 + i * 18, 95, 5.2, 0, 9)                      # 3 LED d'estat del Wi-Fi
tapa -= cy(402, 95, 7, 0, 9)                                    # sensor de llum, mirant cap a fora
afegeix("frontal_electronica", tapa, "impresa")

# Remat de l'envà: tanca el buit entre aigua i electrònica i aguanta el terra pel mig.
remat = bx(243, 257, 52.3, D / 2 - 0.1, 106, Z_TERRA) + bx(238, 262, 52.3, D / 2 - 0.1, 125, Z_TERRA)
remat -= bx(249.8 - PL / 2, 250.2 + PL / 2, 50, 201, 100, 118.6)
afegeix("remat_enva_davant", remat, "impresa", "remat_enva")
afegeix("remat_enva_darrere", my(remat), "impresa", "remat_enva")

# Peus sota la planxa de baix: porten a la taula el pes de l'envà i del dipòsit.
for i, (x, y) in enumerate(((240, 40), (240, 200), (240, 360), (30, 200), (369, 200))):
    afegeix(f"peu_{i + 1}", cz(x, y, 40, 0, Z_FONS), "impresa", "peu")

rail = bx(25, 36, 60, 260, Z_BASE, 11.9) + bx(25, 29.6, 60, 260, Z_BASE, 24)
afegeix("guia_calaix_esq", rail, "impresa")
afegeix("guia_calaix_dre", mirror(rail, about=Plane.YZ.offset(131)), "impresa")

e = LLAVI + RAN_PL
con = bx(X_CON + 0.5, 471.5, MIG, MIG + PL, 10.5, 118.5)
con += bx(X_CON - 9, X_CON + 6, 0, LLAVI, 10.5, 109.5) + bx(X_CON - 9, X_CON + 6, e, e + LLAVI, 10.5, 109.5)
con += bx(X_CON + 0.5, X_CON + 6, 0, e + LLAVI, 10.5, 109.5)
con -= cy(420, 60, 12.2, -1, 12)                                 # entrada de 12 V (provisional)
con -= bx(440, 450, -1, 12, 58, 62)                              # USB-C (provisional)
afegeix("panell_connectors", my(con), "impresa")

pcb = bx(283, 295, 154, 266, Z_BASE, 13.4)
for y in (164, 256):
    pcb += cz(289, y, 8, 13, 21.4)
    pcb -= cz(289, y, 2.6, 14, 22)
afegeix("suport_pcb_esq", pcb, "impresa", "suport_pcb")
afegeix("suport_pcb_dre", Pos(142, 0, 0) * pcb, "impresa", "suport_pcb")

# ---------------------------------------------------------------- porta
Y_EIX = MIG + PC / 2


def pinca_frontissa(z0, z1, baix):
    s = bx(32, 50, 0.6, 8.6, z0, z1) + cz(32, Y_EIX, 8, z0, z1)
    s -= bx(36.2, 51, LLAVI, LLAVI + RAN_PC, z0 + (1.8 if baix else -1), z1 + 1)
    if baix:
        s += cz(32, Y_EIX, 4, z0 - 5, z0 + 1)
    else:
        s -= cz(32, Y_EIX, 3.3, z1 - 12, z1 + 1)                 # cargol M4 des de dalt
    return s


afegeix("frontissa_baixa", pinca_frontissa(145.2, 185, True), "impresa")
afegeix("frontissa_alta", pinca_frontissa(471, 513, False), "impresa")
tir = bx(424, 467.9, 0.6, 8.6, 145.4, 175) - bx(423, 465.8, LLAVI, LLAVI + RAN_PC, 146.8, 176)
tir += bx(440, 452, -14, 0.6, 156, 172)
afegeix("tirador_porta", tir - cy(IMANT[0], IMANT[1], 6.2, 7.0, 9), "impresa")

# ---------------------------------------------------------------- sostre: ventiladors i llums
for i, nom in enumerate(("ventilador_esq", "centre", "ventilador_dre")):
    x0 = 3.5 + i * 493 / 3 + (0.1 if i else 0)
    x1 = 3.5 + (i + 1) * 493 / 3 - (0.1 if i < 2 else 0)
    s = bx(x0, x1, 125, 275, Z_SOSTRE, H)
    a0, a1 = max(x0, 12), min(x1, W - 12)
    for y0, y1, r0, r1 in ((125, 128, 117, 126), (272, 275, 274, 283)):
        s += bx(a0, a1, y0, y1, 577, Z_SOSTRE + 1) + bx(a0, a1, r0, r1, 590.4, Z_SOSTRE - 0.1)
    for x in ([x1 - 3] if i < 2 else []) + ([x0] if i else []):  # unions cargolades entre peces
        s += bx(x, x + 3, 127, 273, 577, Z_SOSTRE + 1)
        for y in (140, 200, 260):
            s -= cx(y, 584, 3.4, x - 1, x + 4)
    if nom == "centre":
        s -= bx(x0 + 3, x1 - 3, 128, 272, 590, H - 1.8)
    else:
        c = (x0 + x1) / 2
        s -= cz(c, 200, 116, 580, 610)
        for ang in (0, 60, 120):
            s += Pos(c, 200, H - 1.5) * Rot(0, 0, ang) * Box(118, 3, 3)
        for r in (22, 42):
            s += cz(c, 200, 2 * r, H - 3, H) - cz(c, 200, 2 * r - 5, H - 4, H + 1)
        for dx in (-52.5, 52.5):
            for dy in (-52.5, 52.5):
                s -= cz(c + dx, 200 + dy, 4.4, 580, 610)
        afegeix(f"ref_{nom}", bx(c - 60, c + 60, 140, 260, 569.8, 594.8) - cz(c, 200, 112, 560, 600), "referencia")
    afegeix(f"placa_{nom}", s, "impresa")

for nom, x, t in (("davant_esq", 90, lambda s: s), ("davant_dre", 390, lambda s: s),
                  ("darrere_esq", 90, my), ("darrere_dre", 390, my)):
    s = bx(x, x + 20, 121.8, 124.8, 560, 590) + bx(x, x + 20, 96, 124.8, 550, 563.5)
    s -= bx(x - 1, x + 21, 99.8, 117.2, 552.8, 561) + bx(x - 1, x + 21, 101.5, 115.5, 549, 553)
    s -= cy(x + 10, 583.5, 3.4, 121, 126)
    afegeix(f"pinca_llum_{nom}", t(s), "impresa", "pinca_llum")
for nom, t in (("davant", lambda s: s), ("darrere", my)):
    afegeix(f"ref_llum_{nom}", t(bx(50, 450, 100, 117, 553, 560.5)), "referencia")

# ---------------------------------------------------------------- sostre: connexió i cables
def dd(s):
    """De la cantonada de davant a l'esquerra a la del darrere a la dreta."""
    return mx(my(s))


# Tapa intercanviable: aquesta porta un connector rodó GX16 de 8 pols; una altra podria portar els contactes magnètics.
x0, x1, y0, y1 = CX
s = bx(x0 + 0.3, x1, y0, y1, Z_CAIXA - 2.6, Z_CAIXA - 0.1) - cz(*ENDOLL, 16.2, 530, 545)
for x, y in CARGOLS_CAIXA:
    s -= cz(x, y, 3.4, 530, 545)
afegeix("tapa_connexions", dd(s), "impresa")
afegeix("ref_base_endoll", dd(cz(*ENDOLL, 15.8, Z_CAIXA - 9, Z_CAIXA + 12)), "referencia")
afegeix("ref_endoll", dd(cz(*ENDOLL, 19, 490, Z_CAIXA - 9.2)), "referencia")

# Canaleta en U enganxada a la planxa dreta del sostre: porta els cables als ventiladors i als llums.
XC0, XC1 = W - 17.8, W - LLAVI - RAN_PL - 0.2                     # 482,2 a 494
def canaleta(ya, yb):
    s = bx(XC0, XC1, ya, yb, 562, 576) - bx(XC0 + 1.4, XC1 - 1.4, ya - 1, yb + 1, 563.4, 577)
    for y in (108.5, 200, 291.5):                                 # sortides: llum, ventiladors, llum
        s -= bx(XC0 - 1, XC0 + 2, y - 5, y + 5, 566, 577)
    return s


afegeix("canaleta_davant", canaleta(98, 218.4), "impresa")
s = canaleta(218.6, 350)
s += bx(456, XC0 + 0.1, 336, 350, 562, 576) - bx(457.4, XC0 + 1, 337.4, 351, 563.4, 577)   # recull els cables de la caixa
s -= bx(XC0 - 1, XC0 + 2, 337.4, 351, 563.4, 577)
afegeix("canaleta_darrere", s, "impresa")

# Cable del sostre: puja pel conducte, surt per la finestra, fa el bucle de degoteig i s'endolla per sota.
PUNTS = ((32.7, 24.5, 90), (32.7, 24.5, 452), (45, 24.5, 452), (53, 25, 437), (61, 27, 431), (68, 29, 440),
         (68, 29, 462), (60, 29, 476), (57, 29, 488))
cable = None
for a, b in zip(PUNTS, PUNTS[1:]):
    v = Vector(*b) - Vector(*a)
    t = Plane(origin=a, z_dir=v) * Cylinder(3.5, v.length, align=(Align.CENTER, Align.CENTER, Align.MIN))
    cable = t if cable is None else cable + t
    if b != PUNTS[-1]:
        cable += Pos(*b) * Sphere(3.5)
afegeix("ref_cable", dd(cable), "referencia")

# ---------------------------------------------------------------- suport del BME280
# Corre pel carril de la columna. La placa es lliga amb brides a l'aleta: hi va bé qualsevol fins a 18 x 35 mm.
s = bx(39.8, 42.1, 16, 33, 341, 402) + bx(42, 45.2, 13.5, 35.5, 341, 402)
s -= bx(39, 41.2, 21.2, 27.8, 340, 380.3) + bx(41, 43.2, 18.2, 30.8, 340, 380.3)
s -= bx(39, 46, 18.5, 30.5, 385.5, 399)
s += bx(45, 64, 23.7, 25.3, 343, 384)
for z in (350, 362, 374):
    s -= bx(47.5, 49.5, 23, 26, z, z + 3.5) + bx(60, 62, 23, 26, z, z + 3.5)
afegeix("suport_bme280", dd(s), "impresa")
# Caputxa: s'hi posa per dalt. Fa ombra i para les gotes, i l'aire passa per les ranures i per sota.
s = bx(40, 67.4, 11.7, 37.3, 343, 403.6) - bx(41.9, 66, 13.1, 35.9, 342, 402.2) - bx(39, 42, 15.6, 33.4, 342, 402.2)
for k in range(9):
    z = 350 + 5 * k
    s -= bx(65, 69, 15.5, 33.5, z, z + 2.4) + bx(47, 63.5, 11, 38, z, z + 2.4)
afegeix("caputxa_bme280", dd(s), "impresa")
afegeix("ref_bme280", dd(bx(50, 62, 25.5, 28, 351, 367)), "referencia")

# ---------------------------------------------------------------- reg
s = bx(39.7, 43.7, 335, 376, 300, 314) + cx(343, 307, 20, 39.7, 51.7) - cx(343, 307, 14.4, 39, 53)
s -= bx(39, 53, 335, 343, 302, 312)                              # clip obert cap endavant
afegeix("suport_repartidor_esq", s, "impresa")
afegeix("suport_repartidor_dre", mx(s), "impresa")
afegeix("ref_repartidor", cx(343, 307, 14, 41, 459) - cx(343, 307, 10, 45, 455), "referencia")

# ---------------------------------------------------------------- elements interiors (només referència)
# Desguàs: forat de la safata -> colador -> embut del terra -> dipòsit. Sense juntes ni tubs.
X_D, Y_D = 80.0, 66.0            # fora de la cartela i del test, i sobre el dipòsit amb el calaix obert
FORAT_SAFATA = 16.0
PENDENT = 0.012                  # cap a l'esquerra i cap endavant
Z_SAF = Z_TERRA + TG + 1.2                    # cantonada més baixa de la safata
Z_BROC = 114.0
G = math.degrees(math.atan(PENDENT))
INCLINA = Pos(42, 42, Z_SAF) * Rot(G, -G, 0) * Pos(-42, -42, -Z_SAF)


def con(x, y, z0, z1, r0, r1):
    return Pos(x, y, z0) * Cone(r0, r1, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


td = bx(40, 249.5, 40, Y_DESG, Z_TERRA, Z_TERRA + TG)
td += bx(52.5, 237.5, Y_DESG - 6, Y_DESG + 12, 125, Z_TERRA) + bx(68, 237.5, Y_DESG - 6, Y_DESG, 119.5, Z_TERRA)
td += con(X_D, Y_D, 126, Z_TERRA, 7, 12) + cz(X_D, Y_D, 14, Z_BROC, 127)
td -= con(X_D, Y_D, 126, Z_TERRA + TG + 0.01, 5, 15) + cz(X_D, Y_D, 10, Z_BROC - 1, 127)
afegeix("terra_desguas", td, "impresa")

saf = bx(42, 458, 42, 358, Z_SAF, Z_SAF + 20) - bx(44, 456, 44, 356, Z_SAF + 1.8, 160)
afegeix("ref_safata", INCLINA * (saf - cz(X_D, Y_D, FORAT_SAFATA, Z_SAF - 1, Z_SAF + 3)), "referencia")

z = Z_SAF + 1.8
col = cz(X_D, Y_D, 26, z, z + 1.4) + cz(X_D, Y_D, 15.2, z - 6, z + 0.1) - cz(X_D, Y_D, 12, z - 7, z)
for k in range(6):                                               # l'aigua hi entra arran de safata
    col -= Pos(X_D, Y_D, z + 0.7) * Rot(0, 0, 60 * k) * Pos(9, 0, 0) * Box(9, 2, 1.5)
    col -= Pos(X_D, Y_D, z) * Rot(0, 0, 60 * k + 30) * Pos(3.6, 0, 0) * Cylinder(1.25, 6)
afegeix("colador", INCLINA * col, "impresa")

dessota = INCLINA * bx(0, W, 0, D, Z_SAF, 200)                   # tot el que ocupa la safata cap amunt
for i, y in enumerate((98, 205, 340)):
    for costat, x0, x1 in (("esq", 44, 249.8), ("dre", 250.2, 456)):
        afegeix(f"falca_{i + 1}_{costat}", bx(x0, x1, y, y + 6, Z_TERRA + TG, 160) - dessota, "impresa")

afegeix("ref_diposit", bx(40, 222, 40, 340, 12.2 + TG, 112), "referencia")
afegeix("ref_pcb", bx(285, 435, 160, 260, 21.6, 46), "referencia")
for i, (x, y) in enumerate(((116, 116), (250, 116), (384, 116), (118, 256), (382, 256))):
    test = INCLINA * Pos(x, y, Z_SAF + 1.9) * Cone(48, 66, 130, align=(Align.CENTER, Align.CENTER, Align.MIN))
    afegeix(f"ref_test_{i + 1}", test, "referencia")


# ---------------------------------------------------------------- comprovacions
def cap_al_llit(forma):
    """Millor orientació (eix vertical i gir) que hi cap. Retorna (hi cap, mides, gir)."""
    vs = [(v.X, v.Y, v.Z) for v in forma.vertices()]
    for e in forma.edges():
        vs += [(p.X, p.Y, p.Z) for p in (e.position_at(t) for t in (0.25, 0.5, 0.75))]
    millor = None
    for eix in (2, 1, 0):
        a, b = [k for k in range(3) if k != eix]
        z = max(v[eix] for v in vs) - min(v[eix] for v in vs)
        for g in range(0, 91, 3):
            c, s_ = math.cos(math.radians(g)), math.sin(math.radians(g))
            u = [v[a] * c - v[b] * s_ for v in vs]
            w = [v[a] * s_ + v[b] * c for v in vs]
            m = (max(u) - min(u), max(w) - min(w), z)
            excés = max(m[i] / LLIT[i] for i in range(3))
            if millor is None or excés < millor[0] - 1e-9:
                millor = (excés, m, g)
    return millor[0] <= 1.0, millor[1], millor[2]


def volum_comu(a, b):
    comu = a & b
    if not comu:
        return 0.0
    return comu.volume if hasattr(comu, "volume") else sum(x.volume for x in comu)


def solapaments(minim=1.0):
    out = []
    caixes = [p.forma.bounding_box() for p in PECES]
    for (i, a), (j, b) in combinations(enumerate(PECES), 2):
        A, B = caixes[i], caixes[j]
        if (A.max.X <= B.min.X or B.max.X <= A.min.X or A.max.Y <= B.min.Y or B.max.Y <= A.min.Y
                or A.max.Z <= B.min.Z or B.max.Z <= A.min.Z):
            continue
        v = volum_comu(a.forma, b.forma)
        if v > minim:
            out.append((a.nom, b.nom, v))
    return out


def moviments(minim=1.0):
    """Obre el calaix, la porta i el sostre i busca xocs amb la resta."""
    def grup(*prefixos):
        return [p for p in PECES if p.nom.startswith(prefixos)]
    eix = Pos(32, Y_EIX, 0)
    casos = {
        "calaix": (grup("frontal_calaix", "planxa_calaix", "ref_diposit"),
                   [Pos(0, -d, 0) for d in (5, 20, 60, 150, 250, 350)]),
        "porta": (grup("porta", "frontissa", "tirador_porta"),
                  [eix * Rot(0, 0, -g) * eix.inverse() for g in (3, 10, 25, 45, 70, 90)]),
        "sostre": (grup("cantonada_sostre", "planxa_sostre", "planxa_dalt", "placa_", "pinca_llum",
                        "ref_llum", "ref_ventilador", "tapa_connexions", "canaleta", "ref_base_endoll"),
                   [Pos(0, 0, d) for d in (2, 6, 12, 30, 80)]),
        # la safata surt per la porta, sense tests ni colador i amb el calefactor posat
        "safata": (grup("ref_safata"), [Pos(0, -d, 22) for d in (0, 30, 60, 120, 250, 330)]),
    }
    fora = {"sostre": grup("ref_endoll", "ref_cable"),            # s'aixeca desendollat
            "safata": grup("porta", "frontissa", "tirador_porta", "ref_test", "colador")}
    out = []
    for nom, (mobils, passos) in casos.items():
        fixes = [p for p in PECES if p not in mobils and p not in fora.get(nom, [])]
        for pas in passos:
            for m in mobils:
                forma = pas * m.forma
                A = forma.bounding_box()
                for f in fixes:
                    B = f.forma.bounding_box()
                    if (A.max.X <= B.min.X or B.max.X <= A.min.X or A.max.Y <= B.min.Y
                            or B.max.Y <= A.min.Y or A.max.Z <= B.min.Z or B.max.Z <= A.min.Z):
                        continue
                    v = volum_comu(forma, f.forma)
                    if v > minim:
                        out.append((nom, m.nom, f.nom, v, pas))
    return out


def desguas_correcte():
    """L'aigua cau lliure fins al dipòsit, també amb el calaix obert 15 cm, i el punt baix és al forat."""
    peces = {p.nom: p.forma for p in PECES}
    raig = cz(X_D, Y_D, 8, 112.5, Z_SAF + 0.5)
    err = [f"{n} tapa el raig" for n, f in peces.items() if n != "colador" and volum_comu(raig, f) > 0.1]
    b = peces["ref_diposit"].bounding_box()
    for obert in (0, 150):
        if not (b.min.X + 10 < X_D < b.max.X - 10 and b.min.Y - obert + 10 < Y_D < b.max.Y - obert - 10):
            err.append(f"el broc no cau dins del dipòsit amb el calaix obert {obert} mm")
    return err


def conductes_lliures():
    """Els dos conductes han de quedar oberts de cap a cap i no comunicar-se amb les columnes del davant."""
    proves = {"cables": dd(bx(RC[0] + 0.5, RC[1] - 0.5, RC[2] + 0.5, RC[3] - 0.5, 112, 514)),
              "aigua": my(cz(CC, CC, D_COND - 1, 112, 330))}
    return [f"{p.nom} tapa el conducte de {c}" for c, f in proves.items() for p in PECES
            if p.nom != "ref_cable" and volum_comu(f, p.forma) > 0.1]


def aletes_lliures():
    """Cada aleta ha de poder girar cap a dins fins a 40 graus."""
    err = []
    for x0, x1 in X_ALETES.values():
        for za, zb in Z_FILES:
            eix = Pos(0, D - 6.8, zb + 1)
            lamina = bx(x0, x1, -0.3, 0, za - 2 - zb, 0)
            for g in (10, 25, 40):
                f = eix * Rot(-g, 0, 0) * lamina
                err += [f"{p.nom} frena una aleta a {g} graus" for p in PECES
                        if not p.nom.startswith("ref_aleta") and volum_comu(f, p.forma) > 0.5]
    return err


def massa_impresa(forma, h=0.6):
    """Grams amb parets d'1,2 mm i un 15 % de farciment, comptats amb vòxels de 0,6 mm."""
    v, t = forma.tessellate(0.1, 0.3)
    tri = np.array([(p.X, p.Y, p.Z) for p in v])[np.array(t)]
    mi = tri.min((0, 1)) - 3 * h + np.array([0.0137, 0.0071, 0.0193])
    nx, ny, nz = (np.ceil((tri.max((0, 1)) - mi) / h) + 3).astype(int)
    g = np.zeros((nx, ny, nz), bool)
    for a, b, c in (tri - mi) / h:
        d = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(d) < 1e-9:
            continue
        x0, y0 = np.floor(np.minimum(np.minimum(a, b), c)[:2]).astype(int)
        x1, y1 = np.ceil(np.maximum(np.maximum(a, b), c)[:2]).astype(int) + 1
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1), indexing="ij")
        u = ((b[1] - c[1]) * (X - c[0]) + (c[0] - b[0]) * (Y - c[1])) / d
        w = ((c[1] - a[1]) * (X - c[0]) + (a[0] - c[0]) * (Y - c[1])) / d
        m = (u >= 0) & (w >= 0) & (u + w < 1)
        z = np.ceil(u * a[2] + w * b[2] + (1 - u - w) * c[2]).astype(int)
        np.logical_xor.at(g, (X[m], Y[m], z[m]), True)
    g = np.logical_xor.accumulate(g, axis=2)
    nucli = g.copy()
    for _ in range(2):                                           # 2 vòxels = 1,2 mm de paret
        n = nucli.copy()
        for eix in range(3):
            n &= np.roll(nucli, 1, eix) & np.roll(nucli, -1, eix)
        nucli = n
    if abs(g.sum() * h ** 3 / forma.volume - 1) > 0.25:      # les parets de 2 vòxels i escaig arrodoneixen amunt
        raise ValueError(f"vòxels {g.sum() * h ** 3:.0f} mm3, volum {forma.volume:.0f} mm3")
    return forma.volume * (1 - 0.85 * nucli.sum() / g.sum()) * DENSITAT_PETG


COLORS = {"impresa": Color(0.18, 0.36, 0.30), "planxa": Color(0.90, 0.88, 0.82),
          "pc": Color(0.70, 0.88, 0.95, 0.35),
          "tub": Color(0.75, 0.77, 0.80), "referencia": Color(0.92, 0.60, 0.30)}
MATERIAL = {"planxa": f"PVC espumat {PL:g} mm", "pc": "Policarbonat cel·lular 4 mm"}


def main():
    errors = 0
    print(f"{len(PECES)} elements")
    for p in PECES:
        n = len(p.forma.solids())
        if n != 1 or not p.forma.is_valid:
            print(f"  FALLA  {p.nom}: {n} sòlids, vàlida={p.forma.is_valid}")
            errors += 1
    for alt, treu in ALTERNATIVES:                                # la mateixa comprovació per a l'altra versió
        if len(alt.forma.solids()) != 1 or not alt.forma.is_valid or not cap_al_llit(alt.forma)[0]:
            print(f"  FALLA  {alt.nom}")
            errors += 1
        for p in PECES:
            if p.nom not in treu and volum_comu(alt.forma, p.forma) > 1:
                print(f"  XOC    {alt.nom} / {p.nom}")
                errors += 1
    for a, b, v in solapaments():
        print(f"  XOC    {a} / {b}: {v:.0f} mm3")
        errors += 1

    for grup, a, b, v, pas in moviments():
        d, g = pas.position, pas.orientation.Z
        print(f"  TOPA   {grup}: {a} / {b}: {v:.0f} mm3 a y {d.Y:.0f}, z {d.Z:.0f}, gir {g:.0f}")
        errors += 1

    for e in desguas_correcte() + conductes_lliures() + aletes_lliures():
        print(f"  PAS    {e}")
        errors += 1

    impreses = [p for p in PECES if p.tipus == "impresa"]
    grams = 0.0
    pitjor = ("", 0.0)
    files = []
    for p in impreses:
        ok, m, g = cap_al_llit(p.forma)
        ratio = max(m[i] / LLIT[i] for i in range(3))
        pitjor = max(pitjor, (p.nom, ratio), key=lambda t: t[1])
        pes = massa_impresa(p.forma)
        grams += pes
        files.append((p.stl, round(m[0]), round(m[1]), round(m[2]), g, round(pes)))
        if not ok:
            print(f"  NO HI CAP  {p.nom}: {m[0]:.0f} x {m[1]:.0f} x {m[2]:.0f}")
            errors += 1
    bb = Compound([p.forma for p in PECES if p.tipus != "referencia" and p.nom != "tirador_porta"]).bounding_box()
    print(f"Mida exterior: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm")
    print(f"Peces impreses: {len(impreses)}, uns {grams / 1000:.2f} kg de PETG")
    print(f"La més justa al llit: {pitjor[0]} ({pitjor[1] * 100:.0f} %)")
    pesos = {p.nom: massa_impresa(p.forma) for a, treu in ALTERNATIVES
             for p in [a] + [q for q in PECES if q.nom in treu and q.tipus == "impresa"]}
    base = grams + sum(pesos[a.nom] - sum(pesos.get(n, 0) for n in treu) for a, treu in ALTERNATIVES)
    print(f"Versió base, sense calefactor: uns {base / 1000:.2f} kg de PETG")
    print(f"Pas d'aire de la reixa: {AREA_REIXA:.0f} cm2 amb calefactor, {AREA_REIXA + AREA_CENTRE:.0f} cm2 sense")

    SORTIDA.mkdir(exist_ok=True)
    (SORTIDA / "stl").mkdir(exist_ok=True)
    for vell in (SORTIDA / "stl").glob("*.stl"):                 # restes de versions anteriors
        vell.unlink()
    fills = []
    for p in PECES:
        p.forma.label = p.nom
        p.forma.color = COLORS[p.tipus]
        fills.append(p.forma)
    conjunt = Compound(label="hivernacle_v2", children=fills)
    export_step(conjunt, str(SORTIDA / "hivernacle_v2.step"))
    fets = {}
    for p in impreses:
        if p.stl not in fets:
            export_stl(p.forma, str(SORTIDA / "stl" / f"{p.stl}.stl"), tolerance=0.05, angular_tolerance=0.2)
        fets[p.stl] = fets.get(p.stl, 0) + 1

    for a, _ in ALTERNATIVES:
        export_stl(a.forma, str(SORTIDA / "stl" / f"{a.stl}.stl"), tolerance=0.05, angular_tolerance=0.2)
        _, m, g = cap_al_llit(a.forma)
        fets[a.stl] = "1 (només sense calefactor)"
        files.append((a.stl, round(m[0]), round(m[1]), round(m[2]), g, round(pesos[a.nom])))

    talls = {}
    for p in PECES:
        if p.tipus in MATERIAL:
            g, b, a = sorted((round(p.forma.bounding_box().size.X, 1), round(p.forma.bounding_box().size.Y, 1),
                              round(p.forma.bounding_box().size.Z, 1)))
            noms = [p.nom] if p.tipus != "planxa" or g < 1.5 * PL else [p.nom + " (capa 1)", p.nom + " (capa 2)"]
            talls.setdefault((MATERIAL[p.tipus], a, b), []).extend(noms)
    with open(SORTIDA / "llista_de_tall.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Material", "Llarg (mm)", "Ample (mm)", "Quantitat", "Peces"])
        for (mat, a, b), noms in sorted(talls.items()):
            w.writerow([mat, f"{a:g}".replace(".", ","), f"{b:g}".replace(".", ","), len(noms), ", ".join(noms)])
            print(f"  {len(noms)} x {mat}: {a:g} x {b:g}  ({', '.join(noms)})")
    with open(SORTIDA / "peces_impreses.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f, delimiter=";")
        w.writerow(["Fitxer STL", "Quantitat", "X al llit", "Y al llit", "Alçada", "Gir (graus)", "Grams aprox."])
        for nom in fets:
            fila = next(x for x in files if x[0] == nom)
            w.writerow([nom + ".stl", fets[nom], *fila[1:]])
    for mat in MATERIAL.values():
        print(f"  Total {mat}: {sum(a * b * len(n) for (m, a, b), n in talls.items() if m == mat) / 1e6:.2f} m2")
    print("ERRORS:", errors)
    return errors


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
