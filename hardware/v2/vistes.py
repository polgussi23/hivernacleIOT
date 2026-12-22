"""Dibuixa vistes del model en PNG, sense cap programa de CAD.  Ús: uv run python vistes.py [carpeta]"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from estructura import PECES, W, Y_D, Y_EIX, bx

RGB = {"impresa": (52, 104, 86), "planxa": (226, 220, 205), "pc": (150, 205, 225),
       "tub": (185, 190, 198), "referencia": (225, 150, 85)}
OPAC = {"pc": 0.30}


def malla(forma):
    v, t = forma.tessellate(0.3, 0.4)
    return np.array([(p.X, p.Y, p.Z) for p in v])[np.array(t)]


def dibuixa(elements, fitxer, azimut, elevacio, w=1100, h=1100):
    """elements: llista de (triangles Nx3x3, rgb, opacitat)."""
    k = 2                                                   # sobremostreig
    W, H = w * k, h * k
    a, e = np.radians(azimut), np.radians(elevacio)
    dreta = np.array([np.cos(a), np.sin(a), 0])
    endins = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])
    amunt = np.cross(dreta, endins)
    M = np.stack([dreta, amunt, endins])
    tot = np.concatenate([t for t, _, _ in elements]).reshape(-1, 3) @ M.T
    mi, ma = tot.min(0), tot.max(0)
    esc = 0.94 * min(W / (ma[0] - mi[0]), H / (ma[1] - mi[1]))
    cx, cy = (mi[0] + ma[0]) / 2, (mi[1] + ma[1]) / 2
    img = np.full((H, W, 3), 255.0)
    prof = np.full((H, W), np.inf)
    llum = np.array([-0.35, 0.6, -0.72])
    for passada in (False, True):                           # primer opacs, després transparents
        for tri, rgb, alfa in elements:
            if (alfa < 1) != passada:
                continue
            capa = np.full((H, W), np.inf) if passada else prof
            color = np.zeros((H, W, 3)) if passada else img
            for p in tri @ M.T:
                n = np.cross(p[1] - p[0], p[2] - p[0])
                ln = np.linalg.norm(n)
                if ln < 1e-9:
                    continue
                n = n / ln * (-1 if n[2] > 0 else 1)
                x = (p[:, 0] - cx) * esc + W / 2
                y = H / 2 - (p[:, 1] - cy) * esc
                x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 2, W)
                y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 2, H)
                d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
                if x0 >= x1 or y0 >= y1 or abs(d) < 1e-9:
                    continue
                gx, gy = np.arange(x0, x1) + 0.5, (np.arange(y0, y1) + 0.5)[:, None]
                u = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
                v = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
                z = u * p[0, 2] + v * p[1, 2] + (1 - u - v) * p[2, 2]
                dins = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (z < capa[y0:y1, x0:x1])
                to = 0.50 + 0.50 * max(0.0, float(n @ llum))
                capa[y0:y1, x0:x1][dins] = z[dins]
                color[y0:y1, x0:x1][dins] = np.array(rgb) * to
            if passada:
                m = capa < prof
                img[m] = img[m] * (1 - alfa) + color[m] * alfa
    vora = np.zeros((H, W), bool)                           # contorns per canvi de profunditat
    q = np.where(np.isinf(prof), 1e5, prof)
    vora[1:-1, 1:-1] = np.maximum(abs(q[2:, 1:-1] + q[:-2, 1:-1] - 2 * q[1:-1, 1:-1]),
                                  abs(q[1:-1, 2:] + q[1:-1, :-2] - 2 * q[1:-1, 1:-1])) > 2.0
    img[vora] *= 0.45
    Image.fromarray(img.clip(0, 255).astype("uint8")).resize((w, h), Image.LANCZOS).save(fitxer)


def main():
    on = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "sortida"
    on.mkdir(exist_ok=True, parents=True)
    M = {p.nom: (malla(p.forma), RGB[p.tipus], OPAC.get(p.tipus, 1.0)) for p in PECES}

    def mou(nom, dy=0.0, dz=0.0):
        t, c, o = M[nom]
        return t + np.array([0, dy, dz]), c, o

    sostre = ("cantonada_sostre", "planxa_sostre", "planxa_dalt", "placa_", "pinca_llum", "ref_llum",
              "ref_ventilador", "tapa_connexions", "canaleta", "ref_base_endoll")
    porta = ("porta", "frontissa", "tirador_porta")
    calaix = ("frontal_calaix", "planxa_calaix", "ref_diposit")
    dibuixa(list(M.values()), on / "vista_davant.png", 30, 22)
    dibuixa(list(M.values()), on / "vista_darrere.png", 212, 22)

    obert = []
    for nom, (t, c, o) in M.items():
        if nom.startswith(sostre):
            obert.append(mou(nom, dz=170))
        elif nom.startswith(calaix):
            obert.append(mou(nom, dy=-170))
        elif nom.startswith(porta):
            g = np.radians(-100)
            R = np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0], [0, 0, 1]])
            eix = np.array([32, Y_EIX, 0])
            obert.append(((t - eix) @ R.T + eix, c, o))
        else:
            obert.append((t, c, o))
    dibuixa(obert, on / "vista_obert.png", 28, 24)
    dibuixa([M[p.nom] for p in PECES if p.tipus in ("impresa", "tub")], on / "vista_esquelet.png", 30, 22)

    # tall per l'eix del desguàs, vist de davant
    zona = bx(20, 270, Y_D, Y_D + 120, 0, 190)
    tall = []
    for p in PECES:
        c = p.forma & zona
        for f in ([c] if hasattr(c, "tessellate") else c or []):
            if f.volume > 1:
                tall.append((malla(f), RGB[p.tipus], OPAC.get(p.tipus, 1.0)))
    dibuixa(tall, on / "vista_desgues.png", 0, 8, 1200, 900)
    # marc intermedi vist des de sota
    sota = ("marc_", "pletina_", "remat_", "terra_desguas", "planxa_terra", "planxa_enva", "cantonada_base")
    dibuixa([M[n] for n in M if n.startswith(sota)], on / "vista_marc_sota.png", 30, -35)

    # connexió del sostre, vista des de dins i des de sota, sense la porta ni els panells
    zona = bx(330, W, 90, 400, 405, 600)
    tall = []
    for p in PECES:
        if p.tipus == "pc" or p.nom.startswith(("guia_alta_davant", "cantonada_sostre_davant", "tub_davant")):
            continue
        c = p.forma & zona
        for f in ([c] if hasattr(c, "tessellate") else c or []):
            if f.volume > 1:
                tall.append((malla(f), RGB[p.tipus], 1.0))
    dibuixa(tall, on / "vista_connexio.png", -35, -22, 1100, 900)

    # calefactor, reixa i BME280, vistos des de davant sense la porta, els tests ni la columna dreta de davant
    treu = ("porta", "frontissa", "tirador", "ref_test", "cantonada_base_davant", "guia_alta_davant", "guia_baixa_davant",
            "tub_davant", "pc_lateral", "marc_dre", "marc_davant", "frontal", "ref_diposit", "planxa_calaix", "muntant")
    zona = bx(150, W, 300, 400, 125, 480)
    tall = []
    for p in PECES:
        if p.nom.startswith(treu):
            continue
        c = p.forma & zona
        for f in ([c] if hasattr(c, "tessellate") else c or []):
            if f.volume > 1:
                tall.append((malla(f), RGB[p.tipus], OPAC.get(p.tipus, 1.0)))
    dibuixa(tall, on / "vista_calefactor.png", 25, 18, 1100, 1000)


if __name__ == "__main__":
    main()
