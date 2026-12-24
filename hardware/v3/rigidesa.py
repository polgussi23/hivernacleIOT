"""Rigidesa de la v3: quant s'enfonsen la safata i el sostre, i què aguanten els tubs. Estimacions, no mesures.

Ús, des d'aquesta carpeta:  uv run --project ../v2 python rigidesa.py
"""
import math

import numpy as np


def placa(lx, ly, t, e, q, suports=(), carregues=(), pas=8.0, r=8.0):
    """Placa prima amb les quatre vores recolzades (diferències finites). Retorna la fletxa màxima en mm.

    q: N/mm2 repartits. suports: punts que no baixen. carregues: (x, y, N). Origen al centre.
    No compta que una làmina molt doblegada també estira, així que exagera les fletxes més grans que el gruix.
    """
    nx, ny = round(lx / pas) - 1, round(ly / pas) - 1
    d = e * t ** 3 / (12 * (1 - 0.35 ** 2))

    def lap(n):
        return (np.eye(n, k=1) + np.eye(n, k=-1) - 2 * np.eye(n)) / pas ** 2
    L = np.kron(lap(nx), np.eye(ny)) + np.kron(np.eye(nx), lap(ny))
    x = (np.arange(1, nx + 1) - (nx + 1) / 2) * pas
    y = (np.arange(1, ny + 1) - (ny + 1) / 2) * pas
    X, Y = (a.ravel() for a in np.meshgrid(x, y, indexing="ij"))
    f = np.full(X.size, float(q))
    for cx, cy, n in carregues:
        f[np.argmin((X - cx) ** 2 + (Y - cy) ** 2)] += n / pas ** 2
    K = d * L @ L
    for sx, sy in suports:
        m = (X - sx) ** 2 + (Y - sy) ** 2 <= r ** 2
        m[np.argmin((X - sx) ** 2 + (Y - sy) ** 2)] = True
        K[m, m] += 1e3
    return np.abs(np.linalg.solve(K, f)).max()


E_PP, E_PVC_ESPUMAT, E_PVC, E_PC = 1300.0, 1000.0, 3000.0, 2300.0      # MPa, valors habituals
PES_SAFATA = 9.0 * 9.81                                                 # 6 tests molls i aigua, N


def main():
    # comprovació del mètode: placa quadrada recolzada, valor de taula 0,00406 q a4 / D
    d = 1000 * 27 / (12 * (1 - 0.35 ** 2))
    print(f"Prova del mètode (ha de donar 1,00): {placa(320, 320, 3, 1000, 1e-4) / (0.00406 * 1e-4 * 320 ** 4 / d):.2f}")
    q = PES_SAFATA / (384 * 264)
    dos = [(-150, 0), (150, 0)]
    for nom, s in (("2 suports al mig (model 0.1)", dos), ("3 suports al mig", dos + [(0, 0)]),
                   ("3 al mig i 2 a les vores", dos + [(0, 0), (0, -112), (0, 112)])):
        print(f"Fons de la safata, {nom}: {placa(384, 264, 2, E_PP, q, s):.1f} mm")
    pesos = [(0, 0, 2.0), (145, -10, 1.0), (0, -82, 1.0), (0, 82, 1.0), (0, 148, 0.3)]     # ventilador, placa, llums, sonda
    propi = 3 * 0.6e-6 * 9.81 * 1000 / 1000
    print(f"Sostre recolzat a les quatre vores: {placa(456, 328, 3, E_PVC_ESPUMAT, propi, (), pesos):.1f} mm")
    a, p = 456.0, sum(c[2] for c in pesos) + propi * 456 * 340
    print(f"Sostre recolzat només als racons, com al model 0.1: uns {0.0255 * p / (456 * 340) * a ** 4 / d:.0f} mm")
    i = 3 * 25 ** 3 / 12
    print(f"Biga davantera de PVC de 25 x 3 mm: {5 * (p / 2) * 344 ** 3 / (384 * E_PVC_ESPUMAT * i):.2f} mm")
    it = math.pi / 64 * (16 ** 4 - 13.4 ** 4)
    print(f"Un tub es vinclaria amb {math.pi ** 2 * E_PVC * it / 579 ** 2 / 9.81:.0f} kg a sobre")
    f, h = 20.0, 600.0
    pell, sil = 0.8 * E_PC / 2.7, 0.4 * 5 * 540                          # N/mm: dues pells de 0,4 mm, i un cordó de silicona
    print(f"Empenta lateral de 2 kg a dalt, panells enganxats: {f * h / (pell * 456) + 2 * f * (h / 456) / sil:.2f} mm")
    k_tub = 4 * 3 * E_PVC * it / h ** 3
    print(f"La mateixa empenta sense els panells: {f / k_tub:.0f} mm")


if __name__ == "__main__":
    main()
