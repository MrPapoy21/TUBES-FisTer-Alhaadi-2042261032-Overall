"""
generate_data.py -- percobaan VIRTUAL mesin Atwood dengan encoder.

Apa yang dilakukan program ini?
  1. Mensimulasikan "sistem nyata" (katrol + dua beban) dengan integrasi numerik RK4.
     Sistem nyata memuat gesekan Coulomb dan gesekan kental yang tidak diketahui model.
  2. Meniru encoder: setiap katrol berputar sebesar DTHETA (satu pulsa), program mencatat
     WAKTU pulsa itu. Ditambah jitter waktu kecil, seperti pembacaan micros() pada Arduino.
  3. Menyimpan semuanya ke data/runs.csv.

Format data/runs.csv (sama dengan keluaran sketch Arduino, ditambah kolom metadata):
    run,set,m1_kg,m2_kg,pulsa,t_s
Waktu t dihitung dari pulsa pertama (pulsa ke-1 -> t = 0), sama seperti sketch Arduino.

Jalankan:  python3 generate_data.py
"""
import csv
import os

import numpy as np

import params as P


def simulasi_sistem(m1, m2, tauf, n_pulsa=P.N_PULSA, dt=1e-4):
    """Integrasi RK4 untuk theta(t); kembalikan waktu (s) setiap pulsa ke-1..n_pulsa.

    Persamaan gerak (m2 turun, m1 naik, tali tidak slip, a = alpha*R):
        (I + (m1+m2) R^2) * dw/dt = (m2 - m1) g R - tauf*sgn(w) - b*w
    """
    inersia_total = P.I_TRUE + (m1 + m2) * P.R**2
    torsi_pen = (m2 - m1) * P.G * P.R
    if torsi_pen <= tauf:
        raise ValueError("Torsi penggerak <= torsi gesek statis: sistem tidak bergerak.")

    def turunan(w):
        return (torsi_pen - tauf - P.B_VISK * w) / inersia_total  # w >= 0 sejak dilepas

    theta, w, t = 0.0, 0.0, 0.0
    waktu_pulsa = []
    k = 1
    while k <= n_pulsa:
        # RK4 untuk (theta, w)
        k1w = turunan(w);                  k1t = w
        k2w = turunan(w + 0.5*dt*k1w);     k2t = w + 0.5*dt*k1w
        k3w = turunan(w + 0.5*dt*k2w);     k3t = w + 0.5*dt*k2w
        k4w = turunan(w + dt*k3w);         k4t = w + dt*k3w
        w_baru = w + dt/6*(k1w + 2*k2w + 2*k3w + k4w)
        th_baru = theta + dt/6*(k1t + 2*k2t + 2*k3t + k4t)
        # deteksi lintasan pulsa (interpolasi linear di dalam langkah)
        while k <= n_pulsa and th_baru >= k * P.DTHETA:
            f = (k * P.DTHETA - theta) / (th_baru - theta)
            waktu_pulsa.append(t + f * dt)
            k += 1
        theta, w, t = th_baru, w_baru, t + dt
    return np.array(waktu_pulsa)


def main():
    rng = np.random.default_rng(P.SEED)
    os.makedirs("data", exist_ok=True)

    daftar = [("kal", P.M1_KAL, m2) for m2 in P.M2_KAL]
    daftar += [("val", m1, m2) for (m1, m2) in P.PASANGAN_VAL]

    baris = []
    nomor = 0
    for himpunan, m1, m2 in daftar:
        for _ in range(P.ULANGAN):
            nomor += 1
            tauf = P.TAUF_TRUE * (1 + P.TAUF_SPREAD * rng.standard_normal())
            t_pulsa = simulasi_sistem(m1, m2, tauf)
            t_pulsa = t_pulsa + P.T_JITTER * rng.standard_normal(t_pulsa.size)
            t_pulsa = np.sort(t_pulsa)
            t_pulsa = t_pulsa - t_pulsa[0]          # pulsa pertama = t 0
            for k, t in enumerate(t_pulsa, start=1):
                baris.append([nomor, himpunan, m1, m2, k, f"{t:.6f}"])

    with open("data/runs.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["run", "set", "m1_kg", "m2_kg", "pulsa", "t_s"])
        w.writerows(baris)
    print(f"Tersimpan: data/runs.csv  ({nomor} percobaan, {len(baris)} baris)")


if __name__ == "__main__":
    main()
