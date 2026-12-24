"""El Far: un hivernacle cilíndric, pensat des de zero.

Idees:
- La paret és una làmina fina corbada. La corba la fa rígida: no calen marcs ni panells.
- Quatre quarts iguals formen cada anell, i el tub de cada quart és al mig: poques peces diferents.
- Aigua a baix, electricitat a dalt. L'aire entra per la corona, passa per l'electrònica i els llums, i surt per baix.
- Tot el que es veu per fora és una campana que s'aixeca sencera; el dipòsit, la safata i els tests es queden a taula.
- Reg per inundació: la bomba omple la safata, els tests beuen per sota i l'aigua torna sola al dipòsit.

Eixos en mm, centre a l'origen, davant = -Y (270 graus).
Ús, des d'aquesta carpeta:  uv run --project ../v2 python far.py
"""
import csv
import math
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import numpy as np
from build123d import (Align, Box, Color, Compound, Cone, Cylinder, Plane, Pos, Rot, Solid, Sphere,
                       export_step, export_stl)

SORTIDA = Path(__file__).parent / "sortida"
BAIX = (Align.CENTER, Align.CENTER, Align.MIN)
LLIT = (216.0, 216.0, 236.0)
DENSITAT_PETG = 1.27e-3

# radis
R0, R1 = 196.0, 210.0            # anells
G_PORTA = (199.0, 200.5)         # ranura de la porta, per dins
G_FIX = (203.0, 204.5)           # ranura de la làmina fixa
R_TUB, D_TUB = 216.0, 16.0
# alçades
Z_PEU = (0.0, 16.0)
Z_MIG = (146.0, 200.0)
Z_ALT = (556.0, 584.0)
Z_TAPA = (610.0, 624.0)
Z_TUB = (5.0, 615.0)             # 610 mm: 4 tubs d'una barra de 2,5 m
Z_SAF = 130.0                    # sota de la safata
Z_LLUM = 562.0
OBERTURA = 84.0                  # graus, centrada al davant
NIVELL = 22.0                    # aigua a la safata quan rega


def cil(r, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=BAIX)


def con(r0, r1, z0, z1, x=0.0, y=0.0):
    return Pos(x, y, z0) * Cone(r0, r1, z1 - z0, align=BAIX)


def caixa(x0, x1, y0, y1, z0, z1):
    return Pos(x0, y0, z0) * Box(x1 - x0, y1 - y0, z1 - z0, align=(Align.MIN,) * 3)


def sector(r0, r1, z0, z1, a0, a1):
    """Tros d'anell entre dos angles, en graus."""
    pla = Plane(origin=(0, 0, z0), x_dir=(math.cos(math.radians(a0)), math.sin(math.radians(a0)), 0), z_dir=(0, 0, 1))
    return Solid.make_cylinder(r1, z1 - z0, pla, a1 - a0) - cil(r0, z0 - 1, z1 + 1)


def polar(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


@dataclass
class Peca:
    nom: str
    forma: object
    tipus: str          # impresa | transparent | opaca | tub | referencia | aigua | planta
    stl: str = ""


PECES: list[Peca] = []


def afegeix(nom, forma, tipus, stl=""):
    PECES.append(Peca(nom, forma, tipus, stl or (nom if tipus == "impresa" else "")))


def quatre(nom, forma):
    for k in range(4):
        afegeix(f"{nom}_{k + 1}", Rot(0, 0, 90 * k) * forma, "impresa", nom)


# ---------------------------------------------------------------- quarts d'anell (0 a 90 graus, tub a 45)
A_CLAU = 3.5                     # graus de clau a cada costat de la junta
H_CLAU = 6.0
CLAUS = []


def quart(z, z_clau, tub_z):
    """Quart d'anell de 90 graus justos, perquè s'imprimeixi pla. Una clau a part uneix cada junta."""
    s = sector(R0, R1, *z, 0, 90)
    x, y = polar(R_TUB, 45)
    s += cil(10.8, *z, x, y) + sector(R1 - 1, R_TUB, *z, 43, 47)
    s -= cil(D_TUB / 2 + 0.15, *tub_z, x, y)
    CLAUS.append(z_clau)
    return s


def encaix_clau(s, z, z_clau):
    """Buit de la clau i forats M3 verticals: passant per sota de la clau, roscat al plàstic per sobre."""
    for a, b, c in ((-0.1, A_CLAU + 0.1, 2.0), (90 - A_CLAU - 0.1, 90.1, 88.0)):
        s -= sector(R0 - 1, R1 + 1, z_clau - 0.1, z_clau + H_CLAU + 0.1, a, b)
        x, y = polar(207.3, c)
        s -= cil(1.7, z[0] - 1, z_clau + 1, x, y) + cil(1.3, z_clau, min(z[1] - 1, z_clau + H_CLAU + 12), x, y)
    return s


def ranura(g, z0, z1):
    return cil(g[1], z0, z1) - cil(g[0], z0 - 1, z1 + 1)


def radial(a, r0, r1, ample, z0, z1):
    return Rot(0, 0, a) * caixa(r0, r1, -ample / 2, ample / 2, z0, z1)


# Peu: hi neix la faldilla opaca. Un canal per sota porta els cables al tub.
s = quart(Z_PEU, 0, (5, 17)) - ranura(G_FIX, 10, 17)
s -= radial(45, R0 - 1, R_TUB + 12, 9, -1, 5.1)
quatre("anell_peu", encaix_clau(s, Z_PEU, 0))

# Mig: acaba la faldilla, hi surt l'aire i hi neixen la làmina fixa i la porta.
s = quart(Z_MIG, 160, (100, 201)) - ranura(G_FIX, 145, 154) - ranura(G_FIX, 192, 201) - ranura(G_PORTA, 192, 201)
N_RAN = 0
for k in range(24):
    a = 9.5 + k * (90 - 12) / 23
    if abs(a - 45) > 4.5:
        s -= radial(a, R0 - 1, R1 + 1, 9, 173.5, 189.5)
        N_RAN += 1
quatre("anell_mig", encaix_clau(s, Z_MIG, 160))

# Alt: ranures fondes, perquè la porta es pugui aixecar i treure.
s = quart(Z_ALT, 569.5, (500, 600)) - ranura(G_FIX, 555, 568) - ranura(G_PORTA, 555, 568) - ranura(G_FIX, 577, 585)
quatre("anell_alt", encaix_clau(s, Z_ALT, 569.5))

# Tapa: entre els quatre quarts es fa la reixa del ventilador, i el ventilador els cargola junts.
s = quart(Z_TAPA, 616, (600, 620)) - ranura(G_FIX, 609, 615)
s -= radial(45, R0 - 1, R_TUB, 9, 614.8, 620)                 # sortida dels cables cap a dins
s += sector(0.01, R0 + 1, 620.5, 624, 0, 90) - cil(58, 619, 625)
quadrant = caixa(0, 70, 0, 70, 621, 624)
s += (cil(59, 621, 624) - cil(55, 620, 625)) & quadrant
for r in (18, 36):
    s += (cil(r + 1.2, 621, 624) - cil(r - 1.2, 620, 625)) & quadrant
s += Rot(0, 0, 45) * caixa(14, 59, -1.4, 1.4, 621, 624)
s += caixa(14, 59, 0, 1.6, 621, 624) + caixa(0, 1.6, 14, 59, 621, 624)
s -= cil(2.2, 600, 630, 52.5, 52.5) + cil(1.7, 600, 630, *polar(110, 45))
quatre("tapa", encaix_clau(s, Z_TAPA, 616))

clau = sector(R0 + 0.2, R1 - 0.2, 0, H_CLAU, -A_CLAU, A_CLAU)
for a in (-2, 2):
    clau -= cil(1.7, -1, 8, *polar(207.3, a))
for z in CLAUS:
    for k in range(4):
        afegeix(f"clau_{z:g}_{k + 1}", Rot(0, 0, 90 * k) * Pos(0, 0, z) * clau, "impresa", "clau")

# ---------------------------------------------------------------- làmines corbades i tubs
m0, m1 = G_FIX[0] + 0.25, G_FIX[1] - 0.25                      # 1 mm
A_FIX = (270 + OBERTURA / 2, 630 - OBERTURA / 2)
afegeix("lamina_fixa", sector(m0, m1, 192.5, 567.5, *A_FIX), "transparent")
p0, p1 = G_PORTA[0] + 0.25, G_PORTA[1] - 0.25
A_PORTA = (270 - OBERTURA / 2 - 4, 270 + OBERTURA / 2 + 4)
Z_PORTA = (192.5, 559.5)
A_TIR = 233.0                                                  # el tirador va en un forat de 4 mm de la porta
eix_tir = Rot(0, 0, A_TIR) * Pos(0, 0, 380) * Rot(0, 90, 0)
afegeix("porta", sector(p0, p1, *Z_PORTA, *A_PORTA) - eix_tir * cil(2, 150, 230), "transparent")
afegeix("faldilla", sector(m0, m1, 10.5, 153.5, 91, 450.5), "opaca")
afegeix("corona", sector(m0, m1, 577.5, 614.5, 91, 450.5), "opaca")
for k in range(4):
    afegeix(f"tub_{k + 1}", cil(D_TUB / 2, *Z_TUB, *polar(R_TUB, 45 + 90 * k))
            - cil(D_TUB / 2 - 1, 0, 700, *polar(R_TUB, 45 + 90 * k)), "tub")

# Tirador: pom per fora i volandera per dins, amb un cargol M3. Fa de topall contra la làmina fixa.
pom = eix_tir * (con(8, 11, p1 + 1.2, 222) + cil(5, p1 + 0.3, p1 + 1.3) - cil(1.3, 190, 215))
afegeix("tirador", pom, "impresa")
afegeix("volandera_tirador", eix_tir * (cil(7, p0 - 2.6, p0 - 0.5) - cil(1.7, 180, 215)), "impresa")

# ---------------------------------------------------------------- aigua
def got(r0, r1, z0, z1, gruix):
    return con(r0, r1, z0, z1) - con(r0 - gruix, r1 - gruix, z0 + gruix, z1 + 0.01)


HEX = 75.0                                                    # forat entre tres tests
X_ENT, X_SOB = polar(HEX, 90), polar(HEX, 270)
afegeix("ref_diposit", got(158, 171, 0.5, Z_SAF - 0.1, 1.8), "referencia")
afegeix("aigua_diposit", con(156, 166.5, 2.5, 108) - cil(88.5, 0, 200), "aigua")
saf = got(176, 193, Z_SAF, 170, 2)
for x, y in (X_ENT, X_SOB):
    saf -= cil(8, Z_SAF - 1, Z_SAF + 4, x, y)
afegeix("ref_safata", saf, "referencia")

# La safata es recolza a la vora del dipòsit i, pel mig, a la torre.
# Torre: aguanta la safata des del fons del dipòsit i protegeix la bomba.
s = cil(88, 2.6, Z_SAF - 0.1) - cil(85.4, 0, 200)
for k in range(6):
    s -= Rot(0, 0, 60 * k) * caixa(70, 95, -29, 29, 14, 108)
s += cil(88, Z_SAF - 3.1, Z_SAF - 0.1) - cil(64, 100, 200)
for x, y in (X_ENT, X_SOB):
    s -= cil(12.5, 100, 200, x, y)
afegeix("torre", s, "impresa")
# Sobreeixidor: marca el nivell de l'aigua, i el que sobra cau al dipòsit.
x, y = X_SOB
z = Z_SAF + 2
s = cil(7.8, Z_SAF - 14, z + NIVELL, x, y) + cil(11.5, z + 0.1, z + 2.2, x, y) - cil(6, 0, 300, x, y)
afegeix("sobreeixidor", s, "impresa")
# Entrada: l'aigua puja per aquí i, amb la bomba aturada, hi torna a baixar.
x, y = X_ENT
s = cil(7.8, Z_SAF - 6, z + 2.2, x, y) + cil(11.5, z + 0.1, z + 2.2, x, y) + cil(5.2, Z_SAF - 20, Z_SAF - 5, x, y)
s -= cil(3.2, 0, z + 0.9, x, y)
for k in range(6):
    s -= Pos(x, y, z + 0.6) * Rot(0, 0, 60 * k) * caixa(0, 13, -0.9, 0.9, 0, 3)
afegeix("entrada_aigua", s, "impresa")
afegeix("ref_bomba", caixa(x - 19, x + 19, y - 38, y + 6, 3, 40), "referencia")
afegeix("ref_tub_aigua", cil(6.8, 40.1, Z_SAF - 6.2, x, y) - cil(5.4, 30, 200, x, y), "referencia")

# ---------------------------------------------------------------- set tests
for k in range(7):
    x, y = (0, 0) if k == 6 else polar(129.5, 60 * k)
    zt = Z_SAF + 2.1
    afegeix(f"ref_test_{k + 1}", con(43, 64.5, zt, zt + 108, x, y), "referencia")
    planta = Pos(x, y, zt + 128) * Sphere(30)
    for j in range(5):
        px, py = polar(26, 72 * j + 20 * k)
        planta += Pos(x + px, y + py, zt + 138 + 9 * (j % 3)) * Sphere(21)
    afegeix(f"planta_{k + 1}", planta & cil(400, zt + 108.2, 500), "planta")

# ---------------------------------------------------------------- corona: ventilador, llum, electrònica i sonda
afegeix("ref_ventilador", caixa(-60, 60, -60, 60, 595, 620) - cil(57, 590, 630), "referencia")
plat = cil(150, Z_LLUM, Z_LLUM + 1.5) + (cil(150, Z_LLUM, Z_LLUM + 12) - cil(148.5, 500, 700))
for k in range(4):
    plat -= cil(1.7, 500, 700, *polar(110, 45 + 90 * k))
afegeix("ref_plat_llum", plat, "referencia")
LLARG_LED = 0
for i, (y, l) in enumerate(((22, 270), (64, 250), (106, 190))):
    for sg in (1, -1):
        afegeix(f"ref_led_{i}_{'a' if sg > 0 else 'b'}", caixa(-l / 2, l / 2, sg * y - 5, sg * y + 5, Z_LLUM - 2.5, Z_LLUM - 0.05),
                "referencia")
        LLARG_LED += l
sep = cil(5, Z_LLUM + 1.6, 620.4) - cil(1.7, 500, 700)
for k in range(4):
    afegeix(f"separador_{k + 1}", Pos(*polar(110, 45 + 90 * k), 0) * sep, "impresa", "separador")

# Barret: protegeix el ventilador de les gotes i evita que s'hi deixi res a sobre.
b = con(80, 30, 646, 658) + cil(80, 643, 646.1) - con(77, 26, 642.9, 654.5)
for sx in (-1, 1):
    for sy in (-1, 1):
        x, y = sx * 52.5, sy * 52.5
        b += cil(5, 624.1, 647, x, y)
        b -= cil(1.7, 620, 640, x, y)
afegeix("barret", b, "impresa")

cx0, cx1, cy0, cy1 = -52, 52, 66, 140
s = caixa(cx0, cx1, cy0, cy1, 590, 617.8) - caixa(cx0 + 1.8, cx1 - 1.8, cy0 + 1.8, cy1 - 1.8, 591.8, 618)
for x in (-44, 44):
    for y in (74, 132):
        s += cil(3.6, 591, 597, x, y) - cil(1.3, 592, 598, x, y)
s -= caixa(30, 48, cy1 - 3, cy1 + 1, 600, 612)                # cables que venen del tub
s += caixa(-13, 13, cy1 - 1, 188, 590, 593)                   # braç de la sonda
s -= cil(6.2, 580, 600, 0, 174)
afegeix("caixa_electronica", s, "impresa")
afegeix("tapa_electronica", caixa(cx0, cx1, cy0, cy1, 618, 620.3), "impresa")
# Sonda: baixa el BME280 fins a l'alçada de les plantes, amb ombra i aire.
s = cil(6, 470, 593.2, 0, 174) + cil(9, 593.1, 595, 0, 174) + con(15, 6, 462, 475, 0, 174) + cil(15, 425, 462, 0, 174)
s -= cil(4.2, 400, 600, 0, 174) + cil(13.2, 420, 461, 0, 174)
for k in range(6):
    s -= Pos(0, 174, 429 + 5.4 * k) * Rot(0, 0, 45) * caixa(-20, 20, -8, 8, 0, 2.4)
    s -= Pos(0, 174, 429 + 5.4 * k) * Rot(0, 0, 135) * caixa(-20, 20, -8, 8, 0, 2.4)
afegeix("sonda", s, "impresa")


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


def porta_lliure():
    """Gira la porta fins a deixar el davant obert, i després l'aixeca per treure-la."""
    mobils = [p for p in PECES if p.nom in ("porta", "tirador", "volandera_tirador")]
    fixes = [p for p in PECES if p not in mobils]
    passos = [(f"girada {g} graus", Rot(0, 0, g)) for g in (10, 25, 40, 55, GIR_PORTA)] + [("aixecada 8 mm", Pos(0, 0, 8))]
    for nom, pas in passos:
        for m in mobils:
            f = pas * m.forma
            for p in fixes:
                if es_toquen(f.bounding_box(), p.forma.bounding_box()) and volum_comu(f, p.forma) > 1:
                    yield f"PORTA  {nom}: {m.nom} topa amb {p.nom}"


GIR_PORTA = 75


DE_TAULA = ("ref_diposit", "aigua", "torre", "sobreeixidor", "entrada", "ref_bomba", "ref_tub", "ref_safata", "ref_test",
            "planta")


def campana_lliure():
    """La campana s'aixeca sencera sense tocar el dipòsit, la safata ni els tests."""
    dins = [p for p in PECES if p.nom.startswith(DE_TAULA)]
    for h in (5, 30, 90, 180, 300, 420):
        for m in PECES:
            if m in dins:
                continue
            f = Pos(0, 0, h) * m.forma
            for p in dins:
                if es_toquen(f.bounding_box(), p.forma.bounding_box()) and volum_comu(f, p.forma) > 1:
                    yield f"CAMPANA  a {h} mm: {m.nom} topa amb {p.nom}"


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


COLORS = {"impresa": Color(0.80, 0.36, 0.26), "transparent": Color(0.7, 0.88, 0.95, 0.3), "opaca": Color(0.96, 0.94, 0.88),
          "tub": Color(0.75, 0.77, 0.8), "referencia": Color(0.55, 0.58, 0.62), "aigua": Color(0.3, 0.6, 0.85, 0.5),
          "planta": Color(0.35, 0.6, 0.3)}


def main():
    errors = 0
    for p in PECES:
        if len(p.forma.solids()) != 1 or not p.forma.is_valid:
            print(f"  FALLA  {p.nom}: {len(p.forma.solids())} sòlids, vàlida={p.forma.is_valid}")
            errors += 1
    for e in [*solapaments(), *porta_lliure(), *campana_lliure()]:
        print("  " + e)
        errors += 1

    SORTIDA.mkdir(exist_ok=True)
    (SORTIDA / "stl").mkdir(exist_ok=True)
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
            w.writerow([nom + ".stl", len(ps), *(round(x) for x in m), g, round(pes)])
            print(f"  {len(ps)} x {nom}: {m[0]:.0f} x {m[1]:.0f} x {m[2]:.0f}, {pes:.0f} g ({r * 100:.0f} % del llit)")
            export_stl(ps[0].forma, str(SORTIDA / "stl" / f"{nom}.stl"), tolerance=0.05, angular_tolerance=0.2)
    fills = []
    for p in PECES:
        p.forma.label, p.forma.color = p.nom, COLORS[p.tipus]
        fills.append(p.forma)
    export_step(Compound(label="far", children=fills), str(SORTIDA / "far.step"))

    bb = Compound([p.forma for p in PECES]).bounding_box().size
    rm = (m0 + m1) / 2
    print(f"Mida: {bb.X:.0f} x {bb.Y:.0f} x {bb.Z:.0f} mm")
    print(f"Peces impreses: {sum(len(x) for x in models.values())}, de {len(models)} models, {total / 1000:.2f} kg")
    for nom, r, (a0, a1), h in (("làmina fixa", rm, A_FIX, 375), ("porta", (p0 + p1) / 2, A_PORTA, 367),
                                ("faldilla", rm, (91, 450.5), 143), ("corona", rm, (91, 450.5), 37)):
        print(f"  Làmina d'1 mm, {nom}: {math.radians(a1 - a0) * r:.0f} x {h}")
    print(f"Tires LED: {LLARG_LED / 1000:.2f} m")
    print(f"Sortida d'aire: {4 * N_RAN * 9 * 16 / 100:.0f} cm2")
    area = math.pi * 17.5 ** 2 - 7 * math.pi * 4.7 ** 2
    print(f"Aigua per inundar la safata: {area * NIVELL / 10 / 1000:.1f} L; dipòsit: "
          f"{next(p for p in PECES if p.nom == 'aigua_diposit').forma.volume / 1e6 + math.pi * .854 ** 2 * 1.05 :.1f} L")
    print("ERRORS:", errors)
    return errors


if __name__ == "__main__":
    raise SystemExit(1 if main() else 0)
