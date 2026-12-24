"""Dibuixa vistes del far en PNG.  Ús: uv run --project ../v2 python vistes.py"""
import numpy as np
from PIL import Image

from far import DE_TAULA, GIR_PORTA, PECES, SORTIDA, caixa

RGB = {"impresa": (206, 98, 70), "transparent": (165, 210, 228), "opaca": (244, 238, 224), "tub": (188, 193, 200),
       "referencia": (150, 156, 164), "aigua": (70, 140, 205), "planta": (92, 152, 78)}
OPAC = {"transparent": 0.20, "aigua": 0.55}
NOM_RGB = {"ref_test": (150, 88, 60), "ref_led": (255, 214, 110), "ref_diposit": (205, 212, 220), "ref_safata": (92, 98, 104),
           "ref_bomba": (40, 60, 90)}


def malla(forma):
    v, t = forma.tessellate(0.25, 0.15)
    return np.array([(p.X, p.Y, p.Z) for p in v])[np.array(t)]


def dibuixa(elements, fitxer, azimut, elevacio, w=1000, h=1250):
    k = 2
    W, H = w * k, h * k
    a, e = np.radians(azimut), np.radians(elevacio)
    dreta = np.array([np.cos(a), np.sin(a), 0])
    endins = np.array([-np.sin(a) * np.cos(e), np.cos(a) * np.cos(e), -np.sin(e)])
    M = np.stack([dreta, np.cross(dreta, endins), endins])
    tot = np.concatenate([t for t, _, _ in elements]).reshape(-1, 3) @ M.T
    mi, ma = tot.min(0), tot.max(0)
    esc = 0.92 * min(W / (ma[0] - mi[0]), H / (ma[1] - mi[1]))
    cx, cy = (mi[0] + ma[0]) / 2, (mi[1] + ma[1]) / 2
    img = np.full((H, W, 3), 250.0)
    prof = np.full((H, W), np.inf)
    llum = np.array([-0.45, 0.6, -0.66])
    for passada in (False, True):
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
                x, y = (p[:, 0] - cx) * esc + W / 2, H / 2 - (p[:, 1] - cy) * esc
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
                to = 0.52 + 0.48 * max(0.0, float(n @ llum))
                capa[y0:y1, x0:x1][dins] = z[dins]
                color[y0:y1, x0:x1][dins] = np.array(rgb) * to
            if passada:
                m = capa < prof
                img[m] = img[m] * (1 - alfa) + color[m] * alfa
    q = np.where(np.isinf(prof), 1e5, prof)
    vora = np.zeros((H, W), bool)
    vora[1:-1, 1:-1] = np.maximum(abs(q[2:, 1:-1] + q[:-2, 1:-1] - 2 * q[1:-1, 1:-1]),
                                  abs(q[1:-1, 2:] + q[1:-1, :-2] - 2 * q[1:-1, 1:-1])) > 2.5
    img[vora] *= 0.55
    Image.fromarray(img.clip(0, 255).astype("uint8")).resize((w, h), Image.LANCZOS).save(SORTIDA / fitxer)


def estil(p):
    return next((c for n, c in NOM_RGB.items() if p.nom.startswith(n)), RGB[p.tipus]), OPAC.get(p.tipus, 1.0)


def main():
    SORTIDA.mkdir(exist_ok=True)
    M = {p.nom: (malla(p.forma), *estil(p)) for p in PECES}
    dibuixa(list(M.values()), "far_tancat.png", 24, 16)

    g = np.radians(GIR_PORTA)
    R = np.array([[np.cos(g), -np.sin(g), 0], [np.sin(g), np.cos(g), 0], [0, 0, 1]])
    obert = [(t @ R.T, c, o) if n in ("porta", "tirador", "volandera_tirador") else (t, c, o) for n, (t, c, o) in M.items()]
    dibuixa(obert, "far_obert.png", 8, 20)

    zona = caixa(-300, 0.0, -300, 300, -5, 700)              # meitat esquerra, mirada des de la dreta
    tall = []
    for p in PECES:
        c = p.forma & zona
        for f in ([c] if hasattr(c, "tessellate") else c or []):
            if f.volume > 1:
                tall.append((malla(f), *estil(p)))
    dibuixa(tall, "far_tall.png", 90, 6)

    campana = [(t if n.startswith(DE_TAULA) else t + np.array([0, 0, 430]), c, o) for n, (t, c, o) in M.items()]
    dibuixa(campana, "far_campana.png", 24, 12, 900, 1500)


if __name__ == "__main__":
    main()
