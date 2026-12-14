# Simulasi Arduino: Deteksi Kebocoran Pipa (Wokwi)

Isi folder `deteksi_bocor/`:

| Berkas | Fungsi |
|---|---|
| `deteksi_bocor.ino` | Sketsa Arduino Uno (sudah dicek bisa dikompilasi) |
| `diagram.json` | Rangkaian siap pakai untuk Wokwi |
| `libraries.txt` | Daftar library untuk Wokwi |

Wokwi tidak punya sensor debit air atau sensor tekanan air, jadi pipanya
disimulasikan di dalam Arduino (rumus sama persis dengan Python), lalu ditambah derau acak
supaya angka yang muncul mirip pembacaan sensor sungguhan.

## Cara pakai di Wokwi

1. Buka https://wokwi.com, pilih **New Project > Arduino Uno**.
2. Salin isi `deteksi_bocor.ino` ke tab `sketch.ino`.
3. Buka tab `diagram.json`, hapus isinya, tempel isi `diagram.json` dari folder ini.
4. Klik panah di samping tab, **New file...**, beri nama `libraries.txt`, tempel isinya.
5. Tekan **Start Simulation**.
6. Atur ketiga potensiometer:
   - kiri = tekanan PDAM (0 sampai 200 kPa, kira-kira 0 sampai 2 bar),
   - tengah = diameter lubang bocor (0 sampai 8 mm). **Putar ke paling kiri = tidak bocor**,
   - kanan = lokasi bocor (0 sampai 20 m).
7. Nilai awal potensiometer di `diagram.json` sudah diatur ke kasus utama (100 kPa, 3 mm, 12 m),
   jadi begitu simulasi jalan, angkanya bisa langsung dibandingkan dengan Python.
   Untuk melihat kondisi normal, putar potensiometer tengah ke paling kiri: status "normal", LED hijau.
   Lalu putar perlahan ke kanan: selisih debit naik. Setelah melewati 1 L/menit (rata-rata 10 s),
   LED merah dan buzzer menyala, status "** BOCOR **".
8. Tekan tombol biru **GANTI LAYAR** untuk melihat tekanan P1, P2, setelan d dan x, dan
   **perkiraan lokasi bocor** hasil hitungan Arduino. Setiap kali potensiometer diputar, LCD menulis "tunggu" selama 30 detik dulu sebelum menampilkan tebakan letak bocor.
9. Serial Monitor seharusnya mengeluarkan CSV
   `t_s,ps_kPa,d_mm,x_m,Q1_Lpm,Q2_Lpm,dQ_rata_Lpm,P1_kPa,P2_kPa,alarm,x_perkiraan_m`.
   Kalau panel Serial Monitor tidak muncul atau kosong, hasilnya tetap bisa dilihat dari LCD.
10. Ambil screenshot Wokwi (rangkaian, LCD, Serial Monitor), simpan sebagai
   `laporan/figures/wokwi_screenshot.png`, lalu kompilasi ulang laporan.

Library: **LiquidCrystal I2C** (Frank de Brabander), sudah tercantum di `libraries.txt`.
