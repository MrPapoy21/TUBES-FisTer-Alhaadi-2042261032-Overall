"""
params.py -- parameter sistem mesin Atwood dengan katrol bermassa.

Semua satuan SI. Berkas ini dipakai bersama oleh generate_data.py dan analyze.py
supaya angka yang dipakai selalu konsisten.
"""

G = 9.81  # percepatan gravitasi (m/s^2)

# ---- Katrol (bentuk cakram pejal) -------------------------------------------
R = 0.030          # jari-jari alur tali (m)
M_KATROL = 0.200   # massa katrol (kg)
I_GEOM = 0.5 * M_KATROL * R**2   # I = 1/2 M R^2  -> nilai "dari rumus geometri"

# ---- Encoder KY-040 ---------------------------------------------------------
PPR = 20           # pulsa per putaran (periksa datasheet / pengaturan Wokwi)
DTHETA = 2 * 3.141592653589793 / PPR   # resolusi sudut (rad per pulsa)
N_PULSA = 64       # jumlah pulsa yang direkam tiap percobaan

# ---- "Sistem nyata" untuk percobaan virtual ---------------------------------
# Nilai ini TIDAK diketahui oleh model; model harus menemukannya lewat regresi.
I_TRUE = 9.6e-5    # momen inersia sebenarnya (kg m^2): cakram + hub + poros
TAUF_TRUE = 1.0e-3 # torsi gesek Coulomb poros (N m)
B_VISK = 2.0e-6    # gesekan kental (N m s/rad) -- SENGAJA tidak masuk model
TAUF_SPREAD = 0.05 # sebaran antar-percobaan pada torsi gesek (5 %)
T_JITTER = 0.5e-3  # jitter pengukuran waktu per pulsa (s)
SEED = 2026        # supaya hasil bisa diulang persis

# ---- Rancangan percobaan ----------------------------------------------------
M1_KAL = 0.10                              # beban ringan tetap (kg)
M2_KAL = [0.12, 0.15, 0.18, 0.21, 0.24]    # beban berat divariasikan (kg)
PASANGAN_VAL = [(0.20, 0.25), (0.30, 0.35), (0.05, 0.25)]  # data uji (tidak dipakai regresi)
ULANGAN = 3
