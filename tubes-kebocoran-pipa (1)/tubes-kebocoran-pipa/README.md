# Tubes Fisika Terapan - Kebocoran Pipa Air PDAM

Ini bagian mekanika fluida. Kasusnya pipa PVC lurus 20 m (diameter dalam 20 mm) yang bocor di satu
titik. Di ujung awal dan ujung akhir pipa ada sensor debit dan sensor tekanan, dan dari selisih
bacaannya kita bisa tahu pipa bocor atau tidak, sekalian menebak letak bocornya.

## Isi folder

```
python/simulasi_bocor.py      program utama (pakai numpy, matplotlib boleh tidak ada)
data/                         hasil hitungan Python, dipakai Gnuplot
gnuplot/grafik.gp             skrip Gnuplot, hasilnya masuk ke folder grafik/
grafik/                       6 grafik PNG
arduino/deteksi_bocor/        sketch Arduino + diagram.json untuk Wokwi
arduino/README_arduino.md     cara menjalankan di Wokwi
laporan/                      laporan LaTeX dan PDF-nya
laporan/results/              angka-angka laporan (ditulis otomatis oleh Python, jangan diedit)
laporan/figures/              taruh screenshot Wokwi di sini (wokwi_screenshot.png)
```

## Cara menjalankan

```bash
cd python  && python simulasi_bocor.py      # hitung dan simpan data
cd ../gnuplot && gnuplot grafik.gp          # bikin grafik
cd ../laporan && pdflatex laporan.tex       # compile laporan, jalankan 2 kali
```

Laporannya juga bisa di-compile di Overleaf, cukup upload zip lalu buka `laporan/laporan.tex`.

## Rumus yang dipakai

- Kontinuitas: Q1 = Q2 + Q_bocor, dengan Q = A v
- Torricelli untuk lubang: Q_bocor = Cd A_b sqrt(2 p_b / rho)
- Bernoulli + gesekan pipa (Darcy-Weisbach): dp = f (L/D) rho v^2 / 2
- Letak bocor: x = (P1 - P2 - k' L Q2^2) / (k' (Q1^2 - Q2^2)), dengan k' = f rho / (2 D A^2)

## Yang masih harus diisi

Tidak ada, nama dan NRP sudah diisi.
