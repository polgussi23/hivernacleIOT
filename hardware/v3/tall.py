"""Plànols de la v3: com es reparteixen les peces a cada planxa, i les mides i forats de cada peça.

Fa servir el repartidor de la v2 (hardware/v2/tall.py). Tots els talls són rectes, amb cúter i regle.
Ús, des d'aquesta carpeta:  uv run --project ../v2 python tall.py
"""
import importlib.util
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

AQUI = Path(__file__).parent
SORTIDA = AQUI / "sortida"
_spec = importlib.util.spec_from_file_location("tall_v2", AQUI.parent / "v2" / "tall.py")
t = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(t)
t.SORTIDA, t.MARGE, t.VORA = SORTIDA, 1.0, 2.0

NOMS = {"policarbonat": "Policarbonat cel·lular 4 mm", "pvc": "PVC espumat 3 mm", "alumini": "Alumini 0,5 mm", "suro": "Suro blanc 20 mm"}
PLANXES = {"policarbonat": (2000, 1050, False), "pvc": (2000, 1000, True)}      # els canals van al llarg dels 2000 mm


def reparteix(tasca):
    material, unitats, peces = tasca
    L, A, gira = PLANXES[material]
    # al policarbonat, l'alçada de la peça va en el sentit dels canals
    ll = [(n, h, w) if not gira else (n, w, h) for n, (w, h) in peces.items()] * unitats
    r = t.optimitza(ll, L, A, gira, 3000)
    t.comprova(r, ll, L, A)
    t.svg(r, L, A, f"{NOMS[material]}, {unitats} unitat{'s' if unitats > 1 else ''}", "" if gira else ". Canals: d'esquerra a dreta",
          f"tall_{material}_{unitats}u.svg")
    return material, unitats, len(r), [sum(u * v for *_, u, v in p) / (L * A) for p in r]


def num(v):
    return f"{v:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def full(forats, fitxer):
    """Un dibuix per peça, amb els forats numerats i una taula de distàncies al costat."""
    grups = {}
    for nom, (tipus, w, h, fs) in forats.items():
        clau = (tipus, round(w, 1), round(h, 1), tuple((round(u, 1), round(v, 1), d, f) for u, v, d, f in fs))
        grups.setdefault(clau, []).append(nom.replace("_", " "))
    o, y0, amplada, x0, fila = [], 80, 1480, 0, 0
    for (tipus, w, h, fs), noms in grups.items():
        rodons = [f for f in fs if f[3] == "rodó"]
        espai = w + (215 if rodons else 60)
        if x0 and x0 + espai > amplada - 40:
            x0, y0, fila = 0, y0 + fila + 95, 0
        fila = max(fila, h, 18 * len(rodons) + 20)
        o.append(f'<g transform="translate({x0 + 40},{y0})"><text y="-30" font-size="20" font-weight="bold">{" i ".join(noms)}</text>'
                 f'<text y="-9" font-size="16">{NOMS[tipus]}: {num(w)} × {num(h)} mm{f" ({len(noms)} iguals)" if len(noms) > 1 else ""}</text>'
                 f'<rect width="{w}" height="{h}" fill="#eef4f1" stroke="#1f5c46" stroke-width="2"/>')
        for u, v, d, _ in (f for f in fs if f[3] != "rodó"):
            a, b, c, e = max(u - d / 2, 0), max(h - v - d / 2, 0), min(u + d / 2, w), min(h - v + d / 2, h)
            t_ = d / 2 * (2 - 2 ** 0.5) if d > 50 else 0                 # el que es deixa a cada racó de l'octàgon
            pts = [(a + t_, b), (c - t_, b), (c, b + t_), (c, e - t_), (c - t_, e), (a + t_, e), (a, e - t_), (a, b + t_)]
            o.append(f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in pts)}" fill="#fff" stroke="#b23" stroke-width="1.5"/>')
            if d > 50:
                o.append(f'<text x="{u:.1f}" y="{h - v:.1f}" font-size="15" text-anchor="middle">{num(d)} × {num(d)}</text>'
                         f'<text x="{u:.1f}" y="{h - v + 19:.1f}" font-size="13" text-anchor="middle">centrat a</text>'
                         f'<text x="{u:.1f}" y="{h - v + 35:.1f}" font-size="13" text-anchor="middle">{num(u)} ; {num(v)}</text>'
                         f'<text x="{u:.1f}" y="{h - v - 24:.1f}" font-size="13" text-anchor="middle">racons: {num(t_)}</text>')
        for k, (u, v, d, _) in enumerate(rodons, 1):
            o.append(f'<circle cx="{u:.1f}" cy="{h - v:.1f}" r="{max(d / 2, 3):.1f}" fill="#fff" stroke="#b23" stroke-width="2"/>'
                     f'<text x="{u + (-8 if u > w - 20 else 8):.1f}" y="{h - v + 5:.1f}" font-size="14" font-weight="bold" '
                     f'text-anchor="{"end" if u > w - 20 else "start"}" fill="#b23">{k}</text>'
                     f'<text x="{w + 14}" y="{18 * k - 4}" font-size="14"><tspan font-weight="bold" fill="#b23">{k}</tspan>'
                     f'<tspan x="{w + 38}">{num(u)} ; {num(v)}{"" if d < 4 else f"   ø {num(d)}"}</tspan></text>')
        o.append("</g>")
        x0 += espai
    alt = y0 + fila + 70
    cap = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {amplada} {alt:.0f}" width="{amplada}" height="{alt:.0f}" '
           f'font-family="Arial, sans-serif" fill="#222"><rect width="{amplada}" height="{alt:.0f}" fill="#fff"/>'
           f'<text x="40" y="{alt - 24:.0f}" font-size="16">Taula: distància des de la vora esquerra ; des de baix, en mm. Al sostre i a la tapa, vistos des de dalt, baix és el davant. '
           "Sense diàmetre indicat: 3,4 mm (cargol M3). Racons del sostre: 18 × 18.</text>")
    (SORTIDA / fitxer).write_text(cap + "\n".join(o) + "</svg>\n", encoding="utf-8")


def main():
    from estructura import FORATS
    tasques = [(m, u, {n: (w, h) for n, (tp, w, h, _) in FORATS.items() if tp == m}) for m in PLANXES for u in (1, 5)]
    with ProcessPoolExecutor(4) as ex:
        for m, u, n, us in ex.map(reparteix, tasques):
            print(f"{NOMS[m]}, {u} u.: {n} planxes,", [f"{x * 100:.0f} %" for x in us])
    alu = [(w, h) for tp, w, h, _ in FORATS.values() if tp == "alumini"]
    assert max(w for w, _ in alu) <= 500 and sum(h for _, h in alu) <= 250
    print(f"Alumini: les {len(alu)} tires fan {sum(h for _, h in alu):.0f} mm dels 250 de la planxa")
    full(FORATS, "mides_i_forats.svg")


if __name__ == "__main__":
    main()
