"""
analyze.py -- olah data encoder, uji tiga tingkat model, siapkan berkas untuk Gnuplot & LaTeX.

Alur:
  1. Baca data/runs.csv  (waktu tiap pulsa encoder).
  2. Untuk tiap percobaan: cocokkan theta(t) = a t^2 + b t + c  ->  alpha = 2a.
     (b dan c dibiarkan bebas supaya tidak perlu tahu kapan beban dilepas.)
  3. KALIBRASI: dari data set "kal", regresi linear  tau = I*alpha + tau_f
        dengan tau = R [ (m2-m1) g - (m1+m2) a ],   a = alpha R
     -> kemiringan = I, titik potong = tau_f.
  4. VALIDASI: bandingkan percepatan terukur dengan tiga model, di set "kal" dan "val":
        Model 1 (ideal)        : a = (m2-m1) g / (m1+m2)
        Model 2 (+ I geometri) : a = (m2-m1) g / (m1+m2 + I_geom/R^2)
        Model 3 (+ I, tau_f)   : a = [(m2-m1) g - tau_f/R] / (m1+m2 + I_fit/R^2)
  5. Tulis keluaran ke results/ (untuk Gnuplot) dan results/*.tex (untuk laporan).

Jalankan:  python3 analyze.py
"""
import csv
import os
from collections import defaultdict

import numpy as np

import params as P

os.makedirs("results", exist_ok=True)


# ----------------------------------------------------------------------------
# 1. Baca data
# ----------------------------------------------------------------------------
def baca_data(nama="data/runs.csv"):
    runs = defaultdict(lambda: {"t": [], "k": []})
    meta = {}
    with open(nama) as f:
        for row in csv.DictReader(f):
            r = int(row["run"])
            runs[r]["t"].append(float(row["t_s"]))
            runs[r]["k"].append(int(row["pulsa"]))
            meta[r] = (row["set"], float(row["m1_kg"]), float(row["m2_kg"]))
    return runs, meta


# ----------------------------------------------------------------------------
# 2. Percepatan sudut dari satu percobaan
# ----------------------------------------------------------------------------
def fit_alpha(t, k):
    t = np.asarray(t)
    theta = np.asarray(k) * P.DTHETA                 # sudut pada saat pulsa ke-k
    (a, b, c), cov = np.polyfit(t, theta, 2, cov=True)
    return 2 * a, 2 * np.sqrt(cov[0, 0]), (a, b, c)


# ----------------------------------------------------------------------------
# 3-4. Tiga model percepatan
# ----------------------------------------------------------------------------
def a_ideal(m1, m2):
    return (m2 - m1) * P.G / (m1 + m2)


def a_dgn_I(m1, m2, I):
    return (m2 - m1) * P.G / (m1 + m2 + I / P.R**2)


def a_lengkap(m1, m2, I, tauf):
    return ((m2 - m1) * P.G - tauf / P.R) / (m1 + m2 + I / P.R**2)


def sci(val, unc, eksp):
    """Format '(m +- u) x 10^eksp' untuk LaTeX."""
    return rf"$({val/10**eksp:.2f} \pm {unc/10**eksp:.2f}) \times 10^{{{eksp}}}$"


def main():
    runs, meta = baca_data()

    # ---- percepatan tiap percobaan, lalu rata-rata per kelompok (m1, m2) ----
    kelompok = defaultdict(list)
    detail = {}
    for r, d in runs.items():
        alpha, u_alpha, koef = fit_alpha(d["t"], d["k"])
        himp, m1, m2 = meta[r]
        kelompok[(himp, m1, m2)].append(alpha)
        detail[r] = (alpha, u_alpha, koef)

    grup = []  # (himpunan, m1, m2, alpha_rata, u_alpha_rata)
    for (himp, m1, m2), alphas in kelompok.items():
        al = np.array(alphas)
        u = al.std(ddof=1) / np.sqrt(al.size)
        grup.append((himp, m1, m2, al.mean(), u))
    grup.sort(key=lambda g: (g[0] != "kal", g[2], g[1]))

    # ---- kalibrasi: regresi tau vs alpha ----
    kal = [g for g in grup if g[0] == "kal"]
    x = np.array([g[3] for g in kal])                       # alpha (rad/s^2)
    tau = np.array([P.R * ((g[2] - g[1]) * P.G - (g[1] + g[2]) * g[3] * P.R) for g in kal])
    (I_fit, tauf_fit), cov = np.polyfit(x, tau, 1, cov=True)
    u_I, u_tauf = np.sqrt(np.diag(cov))
    resid = tau - (I_fit * x + tauf_fit)
    R2 = 1 - np.sum(resid**2) / np.sum((tau - tau.mean()) ** 2)

    # ---- tabel model vs data ----
    baris, err = [], {"kal": [[], [], []], "val": [[], [], []]}
    for himp, m1, m2, alpha, u_alpha in grup:
        a_data = alpha * P.R
        a1 = a_ideal(m1, m2)
        a2 = a_dgn_I(m1, m2, P.I_GEOM)
        a3 = a_lengkap(m1, m2, I_fit, tauf_fit)
        e = [(a - a_data) / a_data * 100 for a in (a1, a2, a3)]
        for j in range(3):
            err[himp][j].append(e[j])
        baris.append((himp, m1, m2, alpha, u_alpha, a_data, a1, a2, a3, *e))

    # ---- tulis berkas untuk Gnuplot ----
    with open("results/model_vs_data.dat", "w") as f:
        f.write("# label set m1 m2 alpha u_alpha a_data a_ideal a_I a_full err_ideal err_I err_full\n")
        for (himp, m1, m2, al, ua, ad, a1, a2, a3, e1, e2, e3) in baris:
            f.write(f"{m1:.2f}/{m2:.2f} {himp} {m1:.2f} {m2:.2f} {al:.4f} {ua:.4f} "
                    f"{ad:.4f} {a1:.4f} {a2:.4f} {a3:.4f} {e1:.2f} {e2:.2f} {e3:.2f}\n")

    with open("results/regresi.dat", "w") as f:
        f.write("# alpha(rad/s^2) tau(N m) u_alpha\n")
        for xi, ti, g in zip(x, tau, kal):
            f.write(f"{xi:.5f} {ti:.6f} {g[4]:.5f}\n")

    with open("results/fit_params.gp", "w") as f:
        f.write(f"I_fit = {I_fit:.6e}\n")
        f.write(f"tauf_fit = {tauf_fit:.6e}\n")
        f.write(f"I_geom = {P.I_GEOM:.6e}\n")
        f.write(f"R_kat = {P.R:.6f}\n")

    # trajektori percobaan perwakilan: kal, m2 = 0,18 kg, ulangan pertama
    rep = next(r for r, m in meta.items() if m == ("kal", P.M1_KAL, 0.18))
    alpha_r, _, (a, b, c) = detail[rep]
    tv = -b / (2 * a)                       # waktu saat kecepatan sudut = 0 (saat dilepas)
    theta_v = c - b**2 / (4 * a)
    t_data = np.array(runs[rep]["t"]) - tv
    th_data = np.array(runs[rep]["k"]) * P.DTHETA - theta_v
    m1r, m2r = P.M1_KAL, 0.18
    al1 = a_ideal(m1r, m2r) / P.R
    al2 = a_dgn_I(m1r, m2r, P.I_GEOM) / P.R
    al3 = a_lengkap(m1r, m2r, I_fit, tauf_fit) / P.R
    with open("results/trajektori_data.dat", "w") as f:
        f.write("# t(s) theta(rad)  (waktu dihitung dari saat dilepas)\n")
        for ti, thi in zip(t_data, th_data):
            f.write(f"{ti:.5f} {thi:.5f}\n")
    with open("results/trajektori_model.dat", "w") as f:
        f.write("# t(s) theta_ideal theta_I theta_lengkap (rad)\n")
        for ti in np.linspace(0, t_data.max() * 1.02, 120):
            f.write(f"{ti:.5f} {0.5*al1*ti**2:.5f} {0.5*al2*ti**2:.5f} {0.5*al3*ti**2:.5f}\n")

    # galat model ideal sebagai fungsi I (rumus tertutup: err = (I/R^2)/(m1+m2))
    pasangan = [(0.10, 0.15), (0.20, 0.25), (0.30, 0.35)]
    with open("results/galat_vs_I.dat", "w") as f:
        f.write("# I(kg m^2)  galat_ideal(%) untuk pasangan "
                + " ; ".join(f"{a:.2f}/{b:.2f}" for a, b in pasangan) + "\n")
        for I in np.linspace(0, 3.0e-4, 61):
            vals = []
            for m1, m2 in pasangan:
                ai, aI = a_ideal(m1, m2), a_dgn_I(m1, m2, I)
                vals.append((ai - aI) / aI * 100)
            f.write(f"{I:.6e} " + " ".join(f"{v:.3f}" for v in vals) + "\n")

    # ---- tulis berkas LaTeX ----
    with open("results/parameter.tex", "w") as f:
        f.write(f"\\newcommand{{\\Ifit}}{{{sci(I_fit, u_I, -5)}~kg\\,m$^2$}}\n")
        f.write(f"\\newcommand{{\\taufit}}{{{sci(tauf_fit, u_tauf, -3)}~N\\,m}}\n")
        f.write(f"\\newcommand{{\\Igeom}}{{${P.I_GEOM/1e-5:.2f} \\times 10^{{-5}}$~kg\\,m$^2$}}\n")
        f.write(f"\\newcommand{{\\Rsq}}{{{R2:.4f}}}\n")
        for himp, nama in (("kal", "Kal"), ("val", "Val")):
            for j, ms in enumerate(("Ideal", "I", "Full")):
                nilai = np.mean(np.abs(err[himp][j]))
                f.write(f"\\newcommand{{\\err{ms}{nama}}}{{{nilai:.1f}}}\n")

    # Baris tabel dipisah " \\" dan baris terakhir TANPA "\\" (ditambahkan di laporan.tex),
    # karena "\\" di akhir berkas yang di-\input membuat \bottomrule error.
    rows = []
    for (himp, m1, m2, al, ua, ad, a1, a2, a3, e1, e2, e3) in baris:
        rows.append(f"{'kal.' if himp=='kal' else 'uji'} & {m1:.2f} & {m2:.2f} & "
                    f"{ad:.3f} & {a1:.3f} ({e1:+.1f}) & {a2:.3f} ({e2:+.1f}) & "
                    f"{a3:.3f} ({e3:+.1f})")
    with open("results/tabel_hasil.tex", "w") as f:
        f.write(" \\\\\n".join(rows) + "\n")

    # ---- ringkasan di layar ----
    print("=== KALIBRASI (regresi tau = I*alpha + tau_f) ===")
    print(f"I_fit    = {I_fit:.4e} +/- {u_I:.1e} kg m^2   (I_geom = {P.I_GEOM:.4e}, I_true = {P.I_TRUE:.4e})")
    print(f"tau_f    = {tauf_fit:.4e} +/- {u_tauf:.1e} N m  (tau_f_true = {P.TAUF_TRUE:.4e})")
    print(f"R^2      = {R2:.5f}")
    print("\n=== GALAT RELATIF PERCEPATAN (model - data)/data, % ===")
    print(f"{'set':<4}{'m1':>6}{'m2':>6}{'a_data':>9}{'ideal':>9}{'+I':>9}{'+I,tau_f':>10}")
    for (himp, m1, m2, al, ua, ad, a1, a2, a3, e1, e2, e3) in baris:
        print(f"{himp:<4}{m1:>6.2f}{m2:>6.2f}{ad:>9.3f}{e1:>+9.1f}{e2:>+9.1f}{e3:>+10.1f}")
    print("\nRata-rata |galat| (%):")
    for himp in ("kal", "val"):
        print(f"  {himp}: ideal {np.mean(np.abs(err[himp][0])):.1f} | +I {np.mean(np.abs(err[himp][1])):.1f}"
              f" | +I,tau_f {np.mean(np.abs(err[himp][2])):.1f}")


if __name__ == "__main__":
    main()
