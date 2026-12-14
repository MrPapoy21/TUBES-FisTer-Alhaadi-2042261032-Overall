# Mesin Atwood dengan Katrol Bermassa (Fisika Terapan)

**Pertanyaan:** seberapa salah percepatan bila katrol dianggap tak bermassa, dan seberapa baik
hukum gerak rotasi `Στ = Iα` (dengan torsi gesek) memperbaikinya?

**Rumus inti:**  `a = [(m2 − m1)·g − τf/r] / [m1 + m2 + I/r²]`

## Isi folder

| Berkas | Fungsi |
|---|---|
| `params.py` | Semua parameter (massa, jari-jari, PPR encoder, bibit acak). Ubah di sini saja. |
| `generate_data.py` | Percobaan virtual: simulasi RK4 + waktu tiap pulsa encoder → `data/runs.csv` |
| `analyze.py` | Hitung α, regresi `τ = Iα + τf`, bandingkan 3 model → `results/` |
| `plot.gp` | Grafik Gnuplot → `figures/*.png` |
| `arduino/atwood_encoder.ino` | Sketch Arduino (mode simulasi virtual atau KY-040 asli) |
| `bandingkan_arduino.py` | Bandingkan keluaran Serial Wokwi dengan hasil Python → `results/arduino_vs_python.tex` |
| `laporan.tex` | Laporan LaTeX (angka dan tabel diambil otomatis dari `results/`) |

## Cara menjalankan

Kebutuhan: Python 3 + NumPy, Gnuplot, pdfLaTeX (atau Overleaf).

```bash
python3 generate_data.py     # membuat data/runs.csv
python3 analyze.py           # analisis + berkas untuk gnuplot & LaTeX
gnuplot plot.gp              # membuat 4 grafik di figures/
pdflatex laporan.tex         # jalankan 2 kali
```

Di Overleaf: unggah seluruh folder (zip) dan kompilasi `laporan.tex`.

## Menjalankan sketch Arduino (Wokwi / Tinkercad)

1. Buka Wokwi, pilih **Arduino Uno**, tempel isi `arduino/atwood_encoder.ino`.
2. Biarkan `MODE_SIMULASI 1` (tidak perlu komponen apa pun), lalu jalankan.
3. Serial Monitor menampilkan `pulsa,t_us`. Ubah `M1`, `M2`, dll. di sketch untuk variasi.
4. Untuk hardware asli: set `MODE_SIMULASI 0`, sambungkan KY-040 (CLK→D2, DT→D3, +→5V, GND→GND).

Keluaran Serial dapat dipakai sebagai data nyata: salin ke `data/runs.csv` dengan format
`run,set,m1_kg,m2_kg,pulsa,t_s` (kolom `t_s` = `t_us / 1e6`). Gunakan `set = kal` untuk data kalibrasi
dan `set = val` untuk data uji (beban yang tidak dipakai dalam regresi).

## Yang harus kelompok isi / periksa sendiri

- Nama, NRP, dan nomor kelompok di `laporan.tex` (cari tanda **[...]**), serta Lampiran A (kontribusi tiap anggota).
- `PPR` di `params.py` dan sketch: sesuaikan dengan komponen KY-040 yang dipakai.
- Tambahkan sumber bacaan lain di Daftar Pustaka.
- Hasil di sini berasal dari **data virtual**; bila kelompok memakai data hardware, jalankan ulang
  `analyze.py` dan `plot.gp`, lalu baca ulang bagian analisis di laporan (angka di teks mengikuti hasil otomatis,
  tetapi interpretasi perlu dicek).
- Setiap anggota harus bisa menjelaskan penurunan rumus dan alur kode (penilaian H dilakukan individual).

## Membandingkan hasil Wokwi dengan Python

1. Di Wokwi, jalankan sketch, lalu salin seluruh isi Serial Monitor.
2. Tempel ke `data/arduino_wokwi_m2_0.18.csv` (timpa isi yang lama) dan simpan.
   Berkas bawaan di folder ini dibuat dari kode sketch yang sama; pulsa terakhirnya (64,689973)
   identik dengan keluaran Wokwi, tetapi sebaiknya kelompok memakai salinan sendiri.
3. Jalankan `python bandingkan_arduino.py`. Hasilnya otomatis masuk ke laporan (Tabel 2).
4. Ambil screenshot Wokwi (kode bagian atas + Serial Monitor), simpan sebagai
   `figures/wokwi_screenshot.png`; laporan akan menampilkannya menggantikan kotak kosong.
   Di Overleaf, unggah file itu ke folder `figures/`.
