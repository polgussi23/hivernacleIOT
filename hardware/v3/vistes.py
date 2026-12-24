"""Dibuixa vistes de la v3 en PNG.  Ús: uv run --project ../v2 python vistes.py"""
import numpy as np
from PIL import Image

from estructura import PECES, SORTIDA, Z_VINIL, caixa

RGB = {"impresa": (46, 112, 96), "policarbonat": (170, 212, 228), "pvc": (244, 242, 236), "suro": (232, 233, 240),
       "alumini": (200, 205, 212), "tub": (150, 157, 165), "referencia": (150, 156, 164), "aigua": (70, 140, 205),
       "planta": (92, 152, 78)}
OPAC = {"policarbonat": 0.24, "aigua": 0.6}
NOM_RGB = {"ref_test": (176, 104, 70), "ref_led": (255, 214, 110), "ref_diposit": (238, 240, 243), "ref_safata": (238, 240, 243),
           "ref_tapa": (225, 228, 232), "ref_bomba": (40, 60, 90), "ref_resistencia": (212, 160, 40), "ref_placa": (30, 105, 60),
           "ref_disc": (215, 225, 235)}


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
    ext = dict(M)                                            # per fora, amb el vinil blanc posat
    for p in PECES:
        if p.tipus == "policarbonat":
            ext[p.nom] = (malla(p.forma & caixa(-400, 400, -400, 400, Z_VINIL, 700)), *estil(p))
            ext[p.nom + "_vinil"] = (malla(p.forma & caixa(-400, 400, -400, 400, 0, Z_VINIL)), (240, 240, 236), 1.0)
    dibuixa(list(ext.values()), "v3_tancat.png", 28, 16, 1000, 1150)

    fora = {"porta": (0, -330, 0), "porta_vinil": (0, -330, 0), "pom": (0, -330, 0), "tapa": (0, 0, 150), "reixa_valvula": (0, 0, 150), "ref_disc": (0, 0, 150),
            "barret": (0, 0, 150)}
    dibuixa([(t + np.array(fora.get(n, (0, 0, 0))), c, o) for n, (t, c, o) in ext.items()], "v3_obert.png", 28, 20, 1000, 1150)

    zona = caixa(-400, 65.0, -300, 300, -5, 700)             # tall per la bomba, mirat des de la dreta
    tall = []
    for p in PECES:
        c = p.forma & zona
        for f in ([c] if hasattr(c, "tessellate") else c or []):
            if f.volume > 1:
                tall.append((malla(f), *estil(p)))
    dibuixa(tall, "v3_tall.png", 90, 5, 900, 1250)

    calor = ("suport_nivell", "ref_flotador", "ref_termic", "ref_ntc", "ref_nilo", "ref_diposit", "aigua", "columna", "ref_tapa_dip", "separador", "placa_calor", "ref_resist", "potes", "ref_safata",
             "sobreeixidor", "entrada", "ref_bomba", "ref_tub")
    dz = {"ref_safata": 170, "sobreeixidor": 170, "entrada": 170, "ref_diposit": -110, "aigua": -110, "columna": -110, "ref_bomba": 60,
          "ref_tub": 60}
    dz["ref_tub"] = dz["ref_bomba"] = -110
    dibuixa([(t + np.array([0, 0, next((v for k, v in dz.items() if n.startswith(k)), 0)]), c, o) for n, (t, c, o) in M.items()
             if n.startswith(calor)], "v3_calor.png", 28, 28, 1100, 1100)


if __name__ == "__main__":
    main()
