"""Plànol de tall de les planxes, amb talls rectes de banda a banda (cúter i regle).

Llegeix sortida/llista_de_tall.csv (abans cal executar estructura.py).
Ús:  uv run python tall.py
"""
import csv
import random
from pathlib import Path

SORTIDA = Path(__file__).parent / "sortida"
MARGE = 2.0         # separació entre peces
VORA = 3.0          # vora de la planxa que es descarta
# material -> (llarg, ample, es poden girar les peces)
PLANXES = {"PVC espumat 3 mm": (2000, 1000, True),
           "Policarbonat cel·lular 4 mm": (2000, 1050, False)}   # canals al llarg dels 2000 mm
# alçada de cada peça de policarbonat un cop muntada: ha d'anar en el sentit dels canals
ALT = {"pc_lateral_esq": 389, "pc_lateral_dre": 389, "pc_darrere": 277, "porta": 366}


def peces(material, unitats):
    out = []
    with open(SORTIDA / "llista_de_tall.csv", encoding="utf-8-sig") as f:
        for fila in csv.DictReader(f, delimiter=";"):
            if fila["Material"] != material:
                continue
            a, b = (float(fila[k].replace(",", ".")) for k in ("Llarg (mm)", "Ample (mm)"))
            noms = fila["Peces"].split(", ")
            assert len(noms) == int(fila["Quantitat"])
            for nom in noms:
                if nom in ALT:
                    a, b = (a, b) if abs(a - ALT[nom]) < 1 else (b, a)
                    assert abs(a - ALT[nom]) < 1, nom
                out += [(nom, a, b)] * unitats
    return out


def colloca(llista, L, A, gira, rng):
    """Guillotina: cada peça va al buit on sobra menys i el buit es parteix en dos amb un tall recte."""
    planxes, lliures = [], []
    for nom, a, b in llista:
        millor = None
        for i, (p, x, y, w, h) in enumerate(lliures):
            for u, v in ((a, b), (b, a)) if gira else ((a, b),):
                if u <= w and v <= h:
                    nota = min(w - u, h - v) + rng.random() * 25
                    if millor is None or nota < millor[0]:
                        millor = (nota, i, u, v)
        if millor is None:
            planxes.append([])
            lliures.append((len(planxes) - 1, VORA, VORA, L - 2 * VORA, A - 2 * VORA))
            u, v = (b, a) if gira and rng.random() < 0.5 and b <= L and a <= A - 2 * VORA else (a, b)
            millor = (0, len(lliures) - 1, u, v)
        _, i, u, v = millor
        p, x, y, w, h = lliures.pop(i)
        planxes[p].append((nom, x, y, u, v))
        du, dv = w - u - MARGE, h - v - MARGE
        if (du > dv) if rng.random() < 0.8 else (du <= dv):
            nous = [(p, x + u + MARGE, y, du, h), (p, x, y + v + MARGE, u, dv)]
        else:
            nous = [(p, x + u + MARGE, y, du, v), (p, x, y + v + MARGE, w, dv)]
        lliures += [n for n in nous if n[3] > 20 and n[4] > 20]
    return planxes


def optimitza(llista, L, A, gira, intents=6000):
    rng = random.Random(1)
    minim = -(-sum(a * b for _, a, b in llista) // (L * A))
    millor = None
    for _ in range(intents):
        ordre = sorted(llista, key=lambda p: -max(p[1], p[2]) * p[1] ** 0.5 * p[2] ** 0.5 * rng.uniform(0.6, 1.4))
        r = colloca(ordre, L, A, gira, rng)
        # menys planxes i, a igualtat, la darrera tan buida com es pugui
        nota = (len(r), min(sum(u * v for *_, u, v in p) for p in r))
        if millor is None or nota < millor[0]:
            millor = (nota, r)
            if len(llista) > 30 and len(r) == minim:
                break
    return millor[1]


def comprova(planxes, llista, L, A):
    assert sorted((n, *sorted((u, v))) for p in planxes for n, _, _, u, v in p) == \
        sorted((n, *sorted((a, b))) for n, a, b in llista), "falten o sobren peces"
    for p in planxes:
        for i, (n, x, y, u, v) in enumerate(p):
            assert x >= 0 and y >= 0 and x + u <= L and y + v <= A, f"{n} surt de la planxa"
            for m, x2, y2, u2, v2 in p[:i]:
                assert x + u <= x2 or x2 + u2 <= x or y + v <= y2 or y2 + v2 <= y, f"{n} trepitja {m}"


def svg(planxes, L, A, titol, canals, fitxer):
    pas = A + 190
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {L + 40} {pas * len(planxes) + 20}" '
         f'width="1100" font-family="Arial, sans-serif"><rect x="-20" y="-20" width="{L + 40}" '
         f'height="{pas * len(planxes) + 20}" fill="#fff"/>']
    for i, p in enumerate(planxes):
        us = sum(u * v for *_, u, v in p) / (L * A)
        o.append(f'<g transform="translate(0,{i * pas + 90})"><text x="0" y="-28" font-size="38" fill="#222">{titol}, '
                 f'planxa {i + 1} de {len(planxes)}: {L} × {A} mm, {us * 100:.0f} % aprofitat{canals}</text>'
                 f'<rect width="{L}" height="{A}" fill="#eceae4" stroke="#222" stroke-width="3"/>')
        for n, x, y, u, v in p:
            nom = n.replace("planxa_", "").replace("pc_", "").replace("_", " ")
            mida = f"{u:g} × {v:g}".replace(".", ",")
            o.append(f'<rect x="{x:g}" y="{y:g}" width="{u:g}" height="{v:g}" fill="#cfe3d8" stroke="#1f5c46" stroke-width="2"/>')
            g, k = (f' transform="rotate(-90 {x + u / 2:g} {y + v / 2:g})"', u) if v > u * 1.3 else ("", v)
            fs = min(26, k * 0.32, max(u, v) / (0.56 * max(len(nom), len(mida))))
            o.append(f'<g{g} font-size="{fs:.1f}" text-anchor="middle" fill="#12382b"><text x="{x + u / 2:g}" '
                     f'y="{y + v / 2 - fs * 0.15:.1f}">{nom}</text><text x="{x + u / 2:g}" y="{y + v / 2 + fs:.1f}">{mida}</text></g>')
        o.append("</g>")
    (SORTIDA / fitxer).write_text("\n".join(o) + "</svg>\n", encoding="utf-8")


def main():
    for material, (L, A, gira) in PLANXES.items():
        for unitats in (1, 5):
            ll = peces(material, unitats)
            r = optimitza(ll, L, A, gira)
            comprova(r, ll, L, A)
            curt = "pvc" if gira else "policarbonat"
            svg(r, L, A, f"{material}, {unitats} unitat{'s' if unitats > 1 else ''}",
                "" if gira else ". Canals: d'esquerra a dreta", f"tall_{curt}_{unitats}u.svg")
            print(f"{material}, {unitats} u.: {len(r)} planxes, {len(ll)} peces,",
                  [f"{sum(u * v for *_, u, v in p) / (L * A) * 100:.0f} %" for p in r])


if __name__ == "__main__":
    main()
