"""Càlcul tèrmic de la v3, comparada amb la v2 i el Far. Estimacions, no mesures.

Ús, des d'aquesta carpeta:  uv run --project ../v2 python termica.py
"""
import math

import numpy as np

JUNTES = 1.25                       # +25 % per juntes, el mateix marge que al disseny de la v2
P_LLUM, P_CALOR = 26.0, 6 * 12 ** 2 / 27.0


def ua(parts):
    return JUNTES * sum(u * a for u, a in parts)


U_PC, U_1MM = 3.9, 5.6
U_PC_EPS = 1 / (1 / U_PC + 0.020 / 0.036)            # policarbonat amb 20 mm de suro blanc
U_SOSTRE = 1 / (0.10 + 0.04 + 0.034 + 0.16)          # dues planxes de PVC amb aire al mig
U_SOSTRE_EPS = 1 / (1 / U_SOSTRE + 0.020 / 0.036)
H = 0.575
V3 = ua([(U_PC, 2 * 0.348 * H), (U_PC, 0.452 * H), (U_PC_EPS, 0.456 * H), (U_SOSTRE_EPS, 0.50 * 0.16), (U_SOSTRE, 0.50 * 0.16)])
V3_SENSE_EPS = ua([(U_PC, 2 * 0.348 * H), (U_PC, 0.908 * H), (U_SOSTRE, 0.16)])
FAR = ua([(U_1MM, math.pi * 0.407 * 0.42), (U_SOSTRE, math.pi * 0.2 ** 2)])
CASOS = {"v2 (del seu document)": (4.8, 29, 50), "Far": (FAR, 26, 0), "v3": (V3, P_LLUM, P_CALOR)}


def placa(p_res, h, mm=5):
    """Temperatura per sobre de l'aire d'una placa d'alumini de 400 x 70 x 0,5 mm amb tres resistències."""
    nx, ny = 400 // mm, 70 // mm
    q = np.zeros((nx, ny))
    for x in (75, 200, 325):                              # base de la resistència: 28 x 28 mm
        q[(x - 14) // mm:(x + 14) // mm, 21 // mm:49 // mm] = 1
    q *= 3 * p_res / q.sum()
    k, g = 230 * 0.0005, 2 * h * (mm / 1000) ** 2     # W/K entre cel·les veïnes i cap a l'aire (dues cares)
    t = np.zeros((nx, ny))
    for _ in range(12000):
        v = np.pad(t, 1, mode="edge")
        t = (q + k * (v[2:, 1:-1] + v[:-2, 1:-1] + v[1:-1, 2:] + v[1:-1, :-2])) / (4 * k + g)
    assert abs(t.sum() * g / (3 * p_res) - 1) < 0.02  # surt la mateixa calor que hi entra
    return t.mean(), t.max()


def main():
    print(f"{'':24}W/°C   llums   calefactor")
    for n, (u, l, c) in CASOS.items():
        print(f"{n:24}{u:4.1f}   +{l / u:4.1f}   +{c / u:4.1f} °C")
    print(f"v3 sense suro: {V3_SENSE_EPS:.1f} W/°C")
    print(f"Calefactor: {P_CALOR:.0f} W, {P_CALOR / 12:.1f} A")
    for t in (18, 15, 10, 5):
        print(f"  Habitació a {t} °C: de nit fins a {t + P_CALOR / V3:.0f} °C; sense calefactor, {t} °C")
    c = 6 * 0.8 * 2800 + 5 * 4186                     # 6 tests de terra humida i 5 L d'aigua, J/°C
    tau = c / V3 / 3600
    print(f"Inèrcia: en apagar els llums, la diferència es redueix al 37 % en {tau:.1f} h")
    print("Energia per nit de 10 h, mantenint 20 °C:", ", ".join(
        f"habitació a {t} °C: {min(P_CALOR, (20 - t) * V3) * 10 / 1000:.2f} kWh" for t in (17, 15, 12)))
    for h in (6, 10):
        m, x = placa(P_CALOR / 6, h)
        print(f"Placa amb h={h}: mitjana +{m:.0f}, punt més calent +{x:.0f} °C sobre l'aire")
    for sol in (0, 100, 200):
        q = 1.2 * 1005 * 0.5 * 131 / 3600             # meitat del cabal nominal d'un P12 Pro
        print(f"Estiu, 1 ventilador, llums i {sol} W de sol: +{(P_LLUM + sol) / (q + V3):.1f} °C")


if __name__ == "__main__":
    main()
