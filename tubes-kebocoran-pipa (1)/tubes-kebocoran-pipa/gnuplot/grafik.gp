# grafik.gp - grafik tugas besar: KEBOCORAN PIPA AIR PDAM
# Jalankan dari folder gnuplot:   gnuplot grafik.gp
# Data dari ../data (hasil python simulasi_bocor.py), PNG ke ../grafik

set terminal pngcairo size 1000,650 enhanced font "Sans,13"
set encoding utf8
set grid lc rgb "#d0d0d0"
set key box opaque
set border lw 1.2
set fit quiet nolog
DATA = "../data/"
OUT  = "../grafik/"
system("mkdir -p ../grafik")
c1 = "#1f77b4"; c2 = "#ff7f0e"; c3 = "#2ca02c"; c4 = "#d62728"; c5 = "#9467bd"

# ---------------------------------------------------------------
# 1. Tekanan sepanjang pipa (garis gradien tekanan)
# ---------------------------------------------------------------
set output OUT."g1_profil_tekanan.png"
set title "Grafik 1. Tekanan sepanjang pipa: normal vs bocor (d = 3 mm, x = 12 m)"
set xlabel "jarak dari ujung awal x (m)"
set ylabel "tekanan gauge p (kPa)"
set key right top
set arrow 1 from 12, graph 0 to 12, graph 1 nohead dt 2 lc rgb "gray50" lw 2
set label 1 "lokasi bocor" at 12.3, graph 0.92 tc rgb "gray30"
plot DATA."profil_tekanan.dat" u 1:2 w l lw 3 lc rgb c1 title "tanpa bocor", \
     "" u 1:3 w l lw 3 lc rgb c4 title "dengan bocor"
unset arrow 1; unset label 1

# ---------------------------------------------------------------
# 2. Pengaruh diameter lubang bocor
# ---------------------------------------------------------------
set output OUT."g2_variasi_diameter.png"
set title "Grafik 2. Debit masuk, keluar, dan bocor terhadap diameter lubang"
set xlabel "diameter lubang bocor d (mm)"
set ylabel "debit Q (L/menit)"
set key left center
plot DATA."variasi_diameter.dat" u 1:2 w l lw 3 lc rgb c1 title "Q_1 (masuk, sensor 1)", \
     "" u 1:3 w l lw 3 lc rgb c3 title "Q_2 (keluar, sensor 2)", \
     "" u 1:4 w l lw 3 lc rgb c4 title "Q_{bocor} = Q_1 - Q_2"

# ---------------------------------------------------------------
# 3. Debit bocor terhadap tekanan suplai (hukum akar)
# ---------------------------------------------------------------
set output OUT."g3_variasi_tekanan.png"
set title "Grafik 3. Debit bocor terhadap tekanan PDAM (Q sebanding akar p)"
set xlabel "tekanan suplai p_s (kPa)"
set ylabel "debit bocor Q_{bocor} (L/menit)"
set key left top
g(x) = a*sqrt(x)
a = 0.3
fit g(x) DATA."variasi_tekanan.dat" u 1:2 via a
plot DATA."variasi_tekanan.dat" u 1:2 every 4 w p pt 7 ps 1.4 lc rgb c1 title "hasil Python", \
     g(x) w l lw 3 lc rgb c4 title sprintf("fit Q = %.3f {/Symbol \326}p_s", a)

# ---------------------------------------------------------------
# 4. Pengaruh lokasi bocor
# ---------------------------------------------------------------
set output OUT."g4_variasi_lokasi.png"
set title "Grafik 4. Debit bocor dan tekanan di titik bocor terhadap lokasi bocor"
set xlabel "lokasi bocor x_b (m)"
set ylabel "debit bocor (L/menit)"
set y2label "tekanan di titik bocor (kPa)"
set y2tics
set ytics nomirror
set key right top
plot DATA."variasi_lokasi.dat" u 1:2 w l lw 3 lc rgb c4 axes x1y1 title "Q_{bocor}", \
     "" u 1:3 w l lw 3 dt 2 lc rgb c1 axes x1y2 title "p di titik bocor"
unset y2tics; unset y2label; set ytics mirror

# ---------------------------------------------------------------
# 5. Deteksi bocor terhadap waktu (dua panel)
# ---------------------------------------------------------------
set output OUT."g5_deteksi_waktu.png"
set terminal pngcairo size 1000,800 enhanced font "Sans,13"
set multiplot layout 2,1 title "Grafik 5. Data sensor debit dan deteksi bocor (bocor mulai t = 120 s)"
unset title
set xlabel ""
set ylabel "debit (L/menit)"
set key right center
set yrange [34:43]
plot DATA."deteksi_waktu.dat" u 1:2 w l lw 1.5 lc rgb c1 title "Q_1 sensor 1", \
     "" u 1:3 w l lw 1.5 lc rgb c3 title "Q_2 sensor 2"
set xlabel "waktu t (s)"
set ylabel "Q_1 - Q_2 (L/menit)"
set yrange [-1.5:4.5]
set key left top
plot DATA."deteksi_waktu.dat" u 1:4 w l lw 1 lc rgb "gray60" title "selisih mentah", \
     "" u 1:5 w l lw 3 lc rgb c5 title "rata-rata 10 s", \
     1.0 w l lw 2 dt 2 lc rgb c4 title "ambang 1 L/menit", \
     "" u 1:($6*4) w steps lw 2 lc rgb c2 title "ALARM (nyala)"
unset multiplot
set yrange [*:*]
set terminal pngcairo size 1000,650 enhanced font "Sans,13"

# ---------------------------------------------------------------
# 6. Perkiraan lokasi bocor
# ---------------------------------------------------------------
set output OUT."g6_lokasi_estimasi.png"
set title "Grafik 6. Lokasi bocor hasil perkiraan dari dua sensor vs lokasi sebenarnya"
set xlabel "lokasi bocor sebenarnya (m)"
set ylabel "lokasi bocor hasil perkiraan (m)"
set key left top
set xrange [0:20]; set yrange [0:20]
plot x w l lw 2 dt 2 lc rgb "black" title "perkiraan = sebenarnya", \
     DATA."lokasi_estimasi.dat" u 1:3:4 w yerrorbars pt 7 ps 1.4 lw 2 lc rgb c4 title "rata-rata {/Symbol \261} simpangan (30 percobaan)"

set output
print "Semua grafik selesai dibuat di folder ../grafik"
