# plot.gp -- membuat 4 grafik laporan dari berkas di results/
# Jalankan:  gnuplot plot.gp        (setelah python3 analyze.py)

set terminal pngcairo enhanced font "Helvetica,12" size 900,600
set grid lt 1 lc rgb "#dddddd"
set key top left box

load "results/fit_params.gp"      # memuat I_fit, tauf_fit, I_geom, R_kat

# ---------------------------------------------------------------------------
# Grafik 1: sudut vs waktu (data encoder vs tiga model)
# ---------------------------------------------------------------------------
set output "figures/fig1_trajektori.png"
set title "Sudut katrol terhadap waktu (m_1 = 0,10 kg; m_2 = 0,18 kg)"
set xlabel "t (s)"
set ylabel "{/Symbol q} (rad)"
plot "results/trajektori_data.dat"  using 1:2 with points pt 7 ps 0.8 lc rgb "#222222" title "data encoder (KY-040)", \
     "results/trajektori_model.dat" using 1:2 with lines lw 2 lc rgb "#d62728" title "Model 1: katrol ideal", \
     "results/trajektori_model.dat" using 1:3 with lines lw 2 lc rgb "#ff7f0e" title "Model 2: + momen inersia I", \
     "results/trajektori_model.dat" using 1:4 with lines lw 2 lc rgb "#1f77b4" title "Model 3: + I dan {/Symbol t}_f"

# ---------------------------------------------------------------------------
# Grafik 2: regresi torsi vs percepatan sudut  (tau = I alpha + tau_f)
# ---------------------------------------------------------------------------
set output "figures/fig2_regresi.png"
set title "Regresi {/Symbol t} = I{/Symbol a} + {/Symbol t}_f  (data kalibrasi)"
set xlabel "{/Symbol a}  (rad/s^2)"
set ylabel "{/Symbol t}  (N m)"
set xrange [0:*]
set yrange [0:*]
set key top left box
f(x) = I_fit*x + tauf_fit
plot "results/regresi.dat" using 1:2:3 with xerrorbars pt 7 ps 1.2 lc rgb "#222222" title "data (rata-rata 3 ulangan)", \
     f(x) with lines lw 2 lc rgb "#1f77b4" title sprintf("fit: I = %.2e kg m^2, {/Symbol t}_f = %.2e N m", I_fit, tauf_fit)
unset xrange; unset yrange

# ---------------------------------------------------------------------------
# Grafik 3: galat relatif percepatan per model (kalibrasi + uji)
# ---------------------------------------------------------------------------
set output "figures/fig3_galat.png"
set title "Galat relatif percepatan terhadap data"
set xlabel "m_1 / m_2  (kg)"
set ylabel "(a_{model} - a_{data}) / a_{data}  (%)"
set yrange [-5:*]
set style data histograms
set style histogram clustered gap 1
set style fill solid 0.85 border -1
set boxwidth 0.9
set xtics rotate by -30
set key top right box
plot "results/model_vs_data.dat" using 11:xtic(1) title "Model 1: ideal" lc rgb "#d62728", \
     ""                          using 12         title "Model 2: + I"    lc rgb "#ff7f0e", \
     ""                          using 13         title "Model 3: + I, {/Symbol t}_f" lc rgb "#1f77b4"
set xtics norotate
unset yrange

# ---------------------------------------------------------------------------
# Grafik 4: galat model ideal sebagai fungsi momen inersia katrol
# ---------------------------------------------------------------------------
set output "figures/fig4_galat_vs_I.png"
set style data lines
set title "Seberapa salah anggapan 'katrol tak bermassa'?"
set xlabel "momen inersia katrol I  (10^{-4} kg m^2)"
set ylabel "galat model ideal  (%)"
set key top left box
set arrow 1 from I_geom*1e4, graph 0 to I_geom*1e4, graph 1 nohead dt 2 lc rgb "#555555"
set label 1 "I katrol percobaan" at I_geom*1e4+0.03, graph 0.92 left
plot "results/galat_vs_I.dat" using ($1*1e4):2 with lines lw 2 lc rgb "#d62728" title "m_1 = 0,10; m_2 = 0,15 kg", \
     ""                       using ($1*1e4):3 with lines lw 2 lc rgb "#ff7f0e" title "m_1 = 0,20; m_2 = 0,25 kg", \
     ""                       using ($1*1e4):4 with lines lw 2 lc rgb "#1f77b4" title "m_1 = 0,30; m_2 = 0,35 kg"
unset arrow; unset label
set output
