"""
bandingkan_arduino.py -- bandingkan keluaran Serial Arduino (Wokwi) dengan hasil Python.

Cara pakai:
  1. Jalankan sketch di Wokwi (mode simulasi), salin seluruh isi Serial Monitor
     ke berkas teks, misalnya  data/arduino_wokwi_m2_0.18.csv
     (baris "pulsa,t_us" dan baris yang diawali "#" boleh ikut, akan diabaikan).
  2. Pastikan  python analyze.py  sudah dijalankan (supaya results/model_vs_data.dat ada).
  3. Jalankan:
         python bandingkan_arduino.py
     atau dengan berkas / massa lain:
         python bandingkan_arduino.py data/berkasku.csv 0.10 0.24
     (argumen: berkas, m1 dalam kg, m2 dalam kg; harus sama dengan M1 dan M2 di sketch)

Keluaran: ringkasan di layar dan results/arduino_vs_python.tex (dipakai laporan.tex).
"""
import sys

import numpy as np

import params as P

berkas = sys.argv[1] if len(sys.argv) > 1 else "data/arduino_wokwi_m2_0.18.csv"
m1 = float(sys.argv[2]) if len(sys.argv) > 2 else 0.10
m2 = float(sys.argv[3]) if len(sys.argv) > 3 else 0.18

# ---- baca keluaran Serial: baris "pulsa,t_us" ----
k, t = [], []
with open(berkas) as f:
    for baris in f:
        baris = baris.strip()
        if not baris or baris.startswith("#") or baris.startswith("pulsa"):
            continue
        a, b = baris.split(",")
        k.append(int(a))
        t.append(int(b) * 1e-6)          # mikrodetik -> detik
k, t = np.array(k), np.array(t)

# ---- fit theta(t) = a t^2 + b t + c  (sama seperti analyze.py) ----
theta = k * P.DTHETA
(a2, b1, c0), cov = np.polyfit(t, theta, 2, cov=True)
alpha = 2 * a2
a_arduino = alpha * P.R

# ---- ambil hasil Python untuk pasangan massa yang sama ----
a_py = a_full = None
with open("results/model_vs_data.dat") as f:
    for baris in f:
        if baris.startswith("#"):
            continue
        c = baris.split()
        if c[1] == "kal" and abs(float(c[2]) - m1) < 1e-9 and abs(float(c[3]) - m2) < 1e-9:
            a_py, a_full = float(c[6]), float(c[9])
if a_py is None:
    sys.exit(f"Pasangan massa {m1}/{m2} tidak ada di data kalibrasi results/model_vs_data.dat")

selisih = (a_arduino - a_py) / a_py * 100

print(f"Berkas              : {berkas}  ({k.size} pulsa)")
print(f"Waktu pulsa terakhir: {t[-1]:.6f} s")
print(f"alpha (Arduino)     : {alpha:.3f} rad/s^2")
print(f"a Arduino           : {a_arduino:.4f} m/s^2")
print(f"a Python (data)     : {a_py:.4f} m/s^2   (rata-rata 3 ulangan)")
print(f"a Model 3 (rumus)   : {a_full:.4f} m/s^2")
print(f"Selisih Arduino-Python: {selisih:+.2f} %")

with open("results/arduino_vs_python.tex", "w") as f:
    f.write(f"\\newcommand{{\\mArd}}{{{m2:.2f}}}\n")
    f.write(f"\\newcommand{{\\nPulsaArd}}{{{k.size}}}\n")
    f.write(f"\\newcommand{{\\tAkhirArd}}{{{t[-1]:.3f}}}\n")
    f.write(f"\\newcommand{{\\alphaArd}}{{{alpha:.2f}}}\n")
    f.write(f"\\newcommand{{\\aArd}}{{{a_arduino:.3f}}}\n")
    f.write(f"\\newcommand{{\\aPy}}{{{a_py:.3f}}}\n")
    f.write(f"\\newcommand{{\\aMdl}}{{{a_full:.3f}}}\n")
    f.write(f"\\newcommand{{\\selisihAP}}{{{selisih:+.2f}}}\n")
print("Tersimpan: results/arduino_vs_python.tex")
