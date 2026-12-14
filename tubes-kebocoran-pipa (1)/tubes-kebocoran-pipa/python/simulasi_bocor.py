"""
simulasi_bocor.py
Tubes Fisika Terapan, bagian mekanika fluida: kebocoran pipa air PDAM.

Pipa PVC lurus panjang L dan diameter dalam D. Ujung awal disambung ke PDAM
(tekanan p_s), ujung akhir ke keran. Di jarak x_b ada lubang bocor berdiameter d_b.

   PDAM p_s       sensor 1                lubang bocor          sensor 2     keran
   ====[P1,Q1]=============================O==========================[P2,Q2]====>
       x = 0                              x = x_b                             x = L
                                           |  Q_bocor
                                           v

Rumusnya:
  - kontinuitas: Q1 = Q2 + Q_bocor
  - gesekan pipa (Darcy-Weisbach): p_awal - p_akhir = f (panjang/D) (rho v^2 / 2)
  - Torricelli untuk lubang dan keran: Q = Cd * A * sqrt(2 p / rho)
  - tekanan di lubang (p_b) dicari pakai metode bagi-dua
  - bocor dianggap terdeteksi kalau Q1 - Q2 lebih dari batas
  - letak bocor ditebak dari P1, P2, Q1, Q2

Hasilnya disimpan di folder ../data (untuk Gnuplot) dan ../laporan/results (untuk LaTeX).
Jalankan: python simulasi_bocor.py
"""

import os
import numpy as np

# ------------------------------------------------------------------
# 0. PARAMETER (boleh diubah)
# ------------------------------------------------------------------
RHO = 998.0          # rapat massa air [kg/m^3]
G = 9.81             # [m/s^2]
D = 0.020            # diameter dalam pipa PVC 3/4" [m]
L = 20.0             # panjang pipa [m]
F_GESEK = 0.025      # faktor gesek Darcy pipa PVC (dianggap tetap)
P_SUPLAI = 100e3     # tekanan PDAM (gauge) di ujung awal [Pa] = 1 bar
D_KERAN = 0.010      # diameter bukaan keran [m]
CD_KERAN = 0.80      # koefisien debit keran
CD_BOCOR = 0.62      # koefisien debit lubang bocor (orifis tepi tajam)
X_BOCOR = 12.0       # lokasi bocor dari ujung awal [m]
D_BOCOR = 0.003      # diameter lubang bocor [m]

A = np.pi * D**2 / 4
A_KERAN = np.pi * D_KERAN**2 / 4

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(DATA_DIR, exist_ok=True)
HASIL_TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "laporan", "results")
os.makedirs(HASIL_TEX, exist_ok=True)

LPM = 60000.0        # 1 m^3/s = 60 000 L/menit


def k_pipa(panjang):
    """Konstanta rugi gesek: dp = k * Q^2  [Pa/(m^3/s)^2]."""
    return F_GESEK * (panjang / D) * RHO / (2 * A**2)


K_KERAN = RHO / (2 * (CD_KERAN * A_KERAN)**2)   # p_keran = K_KERAN * Q^2


def debit_lubang(p, d_lubang, cd=CD_BOCOR):
    """Torricelli: Q = Cd A sqrt(2p/rho)."""
    a = np.pi * d_lubang**2 / 4
    return cd * a * np.sqrt(2 * max(p, 0.0) / RHO)


def bagi_dua(f, a, b, tol=1e-6, maks=200):
    """Metode bagi-dua: cari akar f di [a, b]. Mengembalikan (akar, iterasi)."""
    fa = f(a)
    for i in range(1, maks + 1):
        c = 0.5 * (a + b)
        fc = f(c)
        if abs(b - a) < tol:
            return c, i
        if fa * fc <= 0:
            b = c
        else:
            a, fa = c, fc
    return c, maks


def selesaikan(p_s=P_SUPLAI, x_b=X_BOCOR, d_b=D_BOCOR):
    """Hitung keadaan tunak pipa bocor.
    Mengembalikan dict: p_b, Q1, Q2, Qb, p2 (tekanan sebelum keran), iterasi."""
    k1 = k_pipa(x_b)
    k2 = k_pipa(L - x_b)
    if d_b <= 0:
        Q = np.sqrt(p_s / (k1 + k2 + K_KERAN))
        p_b = p_s - k1 * Q**2
        return dict(p_b=p_b, Q1=Q, Q2=Q, Qb=0.0, p2=K_KERAN * Q**2, it=0)

    def sisa(p_b):     # kontinuitas di titik bocor: Q1 - Q2 - Qb = 0
        Q1 = np.sqrt((p_s - p_b) / k1)
        Q2 = np.sqrt(p_b / (k2 + K_KERAN))
        return Q1 - Q2 - debit_lubang(p_b, d_b)

    p_b, it = bagi_dua(sisa, 0.0, p_s, tol=1e-4)
    Q1 = np.sqrt((p_s - p_b) / k1)
    Q2 = np.sqrt(p_b / (k2 + K_KERAN))
    return dict(p_b=p_b, Q1=Q1, Q2=Q2, Qb=debit_lubang(p_b, d_b),
                p2=K_KERAN * Q2**2, it=it)


def lokasi_bocor(p1, p2, Q1, Q2):
    """Perkiraan lokasi bocor dari dua sensor di ujung pipa.
    p_b = p1 - k' x Q1^2 = p2 + k' (L - x) Q2^2, dengan k' = k_pipa(1 m)."""
    kp = k_pipa(1.0)
    return (p1 - p2 - kp * L * Q2**2) / (kp * (Q1**2 - Q2**2))


def profil_tekanan(hasil, x_b, p_s=P_SUPLAI):
    """Tekanan sepanjang pipa (garis gradien tekanan)."""
    x = np.linspace(0, L, 401)
    kp = k_pipa(1.0)
    p = np.where(x <= x_b, p_s - kp * x * hasil["Q1"]**2,
                 hasil["p_b"] - kp * (x - x_b) * hasil["Q2"]**2)
    return x, p


def main():
    print("=" * 64)
    print(" SIMULASI KEBOCORAN PIPA AIR PDAM")
    print("=" * 64)
    normal = selesaikan(d_b=0.0)
    bocor = selesaikan()
    v_normal = normal["Q1"] / A
    Re = RHO * v_normal * D / 1.0e-3
    print(f"Tanpa bocor : Q = {normal['Q1']*LPM:.2f} L/menit, v = {v_normal:.2f} m/s, Re = {Re:.0f}")
    print(f"Bocor d = {D_BOCOR*1000:.1f} mm di x = {X_BOCOR:.1f} m  "
          f"(bagi-dua: {bocor['it']} iterasi)")
    print(f"  p di titik bocor = {bocor['p_b']/1000:.2f} kPa")
    print(f"  Q1 (masuk)  = {bocor['Q1']*LPM:.2f} L/menit")
    print(f"  Q2 (keluar) = {bocor['Q2']*LPM:.2f} L/menit")
    print(f"  Q bocor     = {bocor['Qb']*LPM:.3f} L/menit  "
          f"(cek Q1-Q2 = {(bocor['Q1']-bocor['Q2'])*LPM:.3f})")
    v_jet = np.sqrt(2 * bocor["p_b"] / RHO)
    print(f"  kecepatan semburan bocor = {v_jet:.2f} m/s, "
          f"tinggi semburan maks = {v_jet**2/(2*G):.2f} m")
    hilang_hari = bocor["Qb"] * 86400
    print(f"  air hilang = {hilang_hari*1000:.0f} L/hari = {hilang_hari*30:.1f} m^3/bulan")

    # ---------- 1. profil tekanan sepanjang pipa ----------
    x, p_n = profil_tekanan(normal, X_BOCOR)
    _, p_b = profil_tekanan(bocor, X_BOCOR)
    np.savetxt(os.path.join(DATA_DIR, "profil_tekanan.dat"),
               np.column_stack([x, p_n / 1000, p_b / 1000]), fmt="%.5f",
               header="x[m] p_normal[kPa] p_bocor[kPa]")

    # ---------- 2. pengaruh diameter lubang ----------
    d_list = np.linspace(0, 0.008, 81)
    baris = []
    for d in d_list:
        h = selesaikan(d_b=d)
        baris.append([d * 1000, h["Q1"] * LPM, h["Q2"] * LPM, h["Qb"] * LPM,
                      h["p_b"] / 1000, 100 * h["Qb"] / h["Q1"]])
    np.savetxt(os.path.join(DATA_DIR, "variasi_diameter.dat"), np.array(baris), fmt="%.5f",
               header="d_bocor[mm] Q1[L/mnt] Q2[L/mnt] Qbocor[L/mnt] p_b[kPa] persen_bocor")

    # ---------- 3. pengaruh tekanan suplai ----------
    baris = []
    for ps in np.linspace(10e3, 200e3, 77):
        h = selesaikan(p_s=ps)
        baris.append([ps / 1000, h["Qb"] * LPM, h["Q1"] * LPM, h["Q2"] * LPM, h["p_b"] / 1000])
    np.savetxt(os.path.join(DATA_DIR, "variasi_tekanan.dat"), np.array(baris), fmt="%.5f",
               header="p_suplai[kPa] Qbocor[L/mnt] Q1 Q2 p_b[kPa]")

    # ---------- 4. pengaruh lokasi bocor ----------
    baris = []
    for xb in np.linspace(0.5, L - 0.5, 77):
        h = selesaikan(x_b=xb)
        baris.append([xb, h["Qb"] * LPM, h["p_b"] / 1000, h["p2"] / 1000])
    np.savetxt(os.path.join(DATA_DIR, "variasi_lokasi.dat"), np.array(baris), fmt="%.5f",
               header="x_bocor[m] Qbocor[L/mnt] p_b[kPa] p2[kPa]")

    # ---------- 5. deteksi bocor dalam waktu (data sensor sintetis) ----------
    rng = np.random.default_rng(2026)
    dt = 1.0
    t = np.arange(0, 300 + dt, dt)
    t_bocor = 120.0
    SIG_Q = 0.30 / LPM          # derau sensor debit 0,3 L/menit
    SIG_P = 0.5e3               # derau sensor tekanan 0,5 kPa
    AMBANG = 1.0 / LPM          # ambang selisih debit 1 L/menit
    JENDELA = 10                # rata-rata bergerak 10 detik
    Q1s, Q2s, P1s, P2s = [], [], [], []
    for ti in t:
        h = bocor if ti >= t_bocor else normal
        Q1s.append(h["Q1"] + rng.normal(0, SIG_Q))
        Q2s.append(h["Q2"] + rng.normal(0, SIG_Q))
        P1s.append(P_SUPLAI + rng.normal(0, SIG_P))
        P2s.append(h["p2"] + rng.normal(0, SIG_P))
    Q1s, Q2s, P1s, P2s = map(np.array, (Q1s, Q2s, P1s, P2s))
    dQ = Q1s - Q2s
    dQ_rata = np.convolve(dQ, np.ones(JENDELA) / JENDELA, mode="full")[:len(dQ)]
    alarm = (dQ_rata > AMBANG).astype(int)
    alarm[:JENDELA] = 0
    t_deteksi = t[np.argmax(alarm)] if alarm.any() else np.nan
    np.savetxt(os.path.join(DATA_DIR, "deteksi_waktu.dat"),
               np.column_stack([t, Q1s * LPM, Q2s * LPM, dQ * LPM, dQ_rata * LPM, alarm,
                                P1s / 1000, P2s / 1000]), fmt="%.4f",
               header="t[s] Q1[L/mnt] Q2[L/mnt] dQ dQ_rata alarm P1[kPa] P2[kPa]")
    print(f"\nBocor dimulai t = {t_bocor:.0f} s, alarm menyala t = {t_deteksi:.0f} s "
          f"(terlambat {t_deteksi - t_bocor:.0f} s)")
    alarm_palsu = int(alarm[t < t_bocor].sum())
    print(f"Alarm palsu sebelum bocor: {alarm_palsu} kali")

    # ---------- 6. perkiraan lokasi bocor dengan data rata-rata 60 s ----------
    N_RATA = 60
    baris = []
    for xb in [2, 4, 6, 8, 10, 12, 14, 16, 18]:
        h = selesaikan(x_b=xb)
        est = []
        for _ in range(30):
            q1 = h["Q1"] + rng.normal(0, SIG_Q / np.sqrt(N_RATA))
            q2 = h["Q2"] + rng.normal(0, SIG_Q / np.sqrt(N_RATA))
            p1 = P_SUPLAI + rng.normal(0, SIG_P / np.sqrt(N_RATA))
            p2 = h["p2"] + rng.normal(0, SIG_P / np.sqrt(N_RATA))
            est.append(lokasi_bocor(p1, p2, q1, q2))
        est = np.array(est)
        x_tepat = lokasi_bocor(P_SUPLAI, h["p2"], h["Q1"], h["Q2"])
        baris.append([xb, x_tepat, est.mean(), est.std(ddof=1)])
    baris = np.array(baris)
    np.savetxt(os.path.join(DATA_DIR, "lokasi_estimasi.dat"), baris, fmt="%.4f",
               header="x_sebenarnya[m] x_tanpa_derau[m] x_rata[m] simpangan[m]")
    print("\nPerkiraan lokasi bocor (30 percobaan, data dirata-rata 60 s):")
    for r in baris:
        print(f"  x = {r[0]:4.1f} m -> tanpa derau {r[1]:.3f} m, dengan derau {r[2]:.2f} +- {r[3]:.2f} m")

    # ---------- 7. dua tingkat model: ideal (tanpa gesek) vs lengkap ----------
    # Model 1: Torricelli langsung dengan tekanan PDAM, pipa tanpa gesekan
    # Model 2: model lengkap (gesekan Darcy-Weisbach + kontinuitas + bagi-dua)
    baris_tex = []
    galat_m1 = []
    for d in [0.001, 0.002, 0.003, 0.005, 0.008]:
        h = selesaikan(d_b=d)
        q1 = debit_lubang(P_SUPLAI, d) * LPM
        q2 = h["Qb"] * LPM
        galat_m1.append(100 * (q1 - q2) / q2)
        baris_tex.append(f"{d*1000:.0f} & {h['p_b']/1000:.1f} & {q1:.2f} & {q2:.2f} & "
                         f"{100*(q1-q2)/q2:.1f}".replace(".", "{,}"))
    with open(os.path.join(HASIL_TEX, "tabel_model.tex"), "w") as f:
        f.write(" \\\\\n".join(baris_tex) + "\n")
    sisa_kontinuitas = abs(bocor["Q1"] - bocor["Q2"] - bocor["Qb"]) / bocor["Qb"]
    print(f"\nModel ideal vs lengkap: galat model ideal {min(galat_m1):.1f} s.d. {max(galat_m1):.1f} %")
    print(f"Sisa kontinuitas relatif = {sisa_kontinuitas:.1e}")

    # ---------- 8. angka untuk laporan LaTeX (makro) ----------
    def koma(v, n):
        return f"{v:.{n}f}".replace(".", "{,}")
    makro = {
        "QnormalPipa": koma(normal["Q1"] * LPM, 2),
        "vnormalPipa": koma(v_normal, 2),
        "RePipa": f"{Re:.0f}",
        "pbPipa": koma(bocor["p_b"] / 1000, 2),
        "QsatuPipa": koma(bocor["Q1"] * LPM, 2),
        "QduaPipa": koma(bocor["Q2"] * LPM, 2),
        "QbocorPipa": koma(bocor["Qb"] * LPM, 2),
        "iterasiPipa": f"{bocor['it']}",
        "vjetPipa": koma(v_jet, 2),
        "tinggijetPipa": koma(v_jet**2 / (2 * G), 1),
        "hilangHariPipa": f"{hilang_hari*1000:.0f}",
        "hilangBulanPipa": koma(hilang_hari * 30, 0),
        "pduaNormalPipa": koma(normal["p2"] / 1000, 1),
        "pduaBocorPipa": koma(bocor["p2"] / 1000, 1),
        "tDeteksiPipa": f"{t_deteksi:.0f}",
        "tTundaPipa": f"{t_deteksi - t_bocor:.0f}",
        "alarmPalsuPipa": f"{alarm_palsu}",
        "simpLokMinPipa": koma(baris[:, 3].min(), 2),
        "simpLokMaksPipa": koma(baris[:, 3].max(), 2),
        "galatIdealMinPipa": koma(min(galat_m1), 0),
        "galatIdealMaksPipa": koma(max(galat_m1), 0),
        "sisaKontPipa": f"{sisa_kontinuitas:.0e}".replace("e-0", "e-").replace("e-", "\\times10^{-") + "}",
    }
    with open(os.path.join(HASIL_TEX, "parameter.tex"), "w") as f:
        f.write("% dibuat otomatis oleh python/simulasi_bocor.py -- jangan diedit manual\n")
        for k, v in makro.items():
            f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")

    with open(os.path.join(DATA_DIR, "ringkasan.txt"), "w") as f:
        f.write(f"Q_normal_Lpm={normal['Q1']*LPM:.2f}\nv_normal={v_normal:.3f}\nRe={Re:.0f}\n"
                f"p_b_kPa={bocor['p_b']/1000:.2f}\nQ1_Lpm={bocor['Q1']*LPM:.2f}\n"
                f"Q2_Lpm={bocor['Q2']*LPM:.2f}\nQb_Lpm={bocor['Qb']*LPM:.3f}\n"
                f"iterasi={bocor['it']}\nv_jet={v_jet:.2f}\ntinggi_jet={v_jet**2/(2*G):.2f}\n"
                f"hilang_L_hari={hilang_hari*1000:.0f}\nhilang_m3_bulan={hilang_hari*30:.1f}\n"
                f"p2_normal_kPa={normal['p2']/1000:.2f}\np2_bocor_kPa={bocor['p2']/1000:.2f}\n"
                f"t_deteksi={t_deteksi:.0f}\nalarm_palsu={alarm_palsu}\n")
    print(f"\nData disimpan di: {os.path.normpath(DATA_DIR)}")

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(10, 4))
        ax[0].plot(x, p_n / 1000, label="tanpa bocor")
        ax[0].plot(x, p_b / 1000, label="bocor")
        ax[0].set_xlabel("x (m)"); ax[0].set_ylabel("p (kPa)"); ax[0].set_title("Tekanan sepanjang pipa")
        ax[1].plot(t, Q1s * LPM, label="Q1"); ax[1].plot(t, Q2s * LPM, label="Q2")
        ax[1].set_xlabel("t (s)"); ax[1].set_ylabel("Q (L/menit)"); ax[1].set_title("Data sensor")
        for a in ax:
            a.legend(); a.grid(alpha=.3)
        fig.tight_layout()
        fig.savefig(os.path.join(DATA_DIR, "pratinjau_matplotlib.png"), dpi=120)
    except ImportError:
        pass


if __name__ == "__main__":
    main()
