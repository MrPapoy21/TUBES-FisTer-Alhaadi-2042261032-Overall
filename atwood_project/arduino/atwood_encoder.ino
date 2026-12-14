/*
 * atwood_encoder.ino -- pengukuran mesin Atwood dengan encoder KY-040
 *
 * Keluaran Serial (CSV):  pulsa,t_us
 *   pulsa = nomor pulsa (1, 2, 3, ...)
 *   t_us  = waktu sejak pulsa pertama, dalam mikrodetik
 * Data ini dipakai Python (analyze.py) untuk menghitung percepatan sudut alpha
 * dari kecocokan  theta(t) = a t^2 + b t + c,  theta = pulsa * (2*pi/PPR).
 *
 * Dua mode (ubah MODE_SIMULASI di bawah):
 *   1 = SIMULASI VIRTUAL : tanpa komponen apa pun. Arduino menghitung sendiri gerak
 *                          katrol dari model fisika, lalu "mengeluarkan" pulsa encoder
 *                          virtual. Cocok untuk tugas simulasi (Wokwi / Tinkercad).
 *   0 = ENCODER ASLI     : KY-040 terpasang pada poros katrol.
 *                          CLK -> D2, DT -> D3, + -> 5V, GND -> GND.
 *
 * Catatan: di Wokwi, knob KY-040 hanya bisa diputar dengan mouse, jadi tidak bisa meniru
 * katrol yang berputar sendiri. Itulah alasan mode simulasi virtual disediakan.
 */

#define MODE_SIMULASI 1

const uint16_t PPR      = 20;                 // pulsa per putaran (cek komponen Anda)
const float    DTHETA   = 2.0f * PI / PPR;    // resolusi sudut (rad per pulsa)
const uint16_t N_PULSA  = 64;                 // jumlah pulsa yang direkam

#if MODE_SIMULASI
// ---------------------------------------------------------------------------
// MODE 1: simulasi virtual (semua satuan SI)
// ---------------------------------------------------------------------------
const float G      = 9.81f;     // gravitasi (m/s^2)
const float M1     = 0.10f;     // beban ringan (kg)
const float M2     = 0.18f;     // beban berat (kg)
const float R      = 0.030f;    // jari-jari katrol (m)
const float I_KAT  = 9.6e-5f;   // momen inersia katrol (kg m^2)
const float TAU_F  = 1.0e-3f;   // torsi gesek poros (N m)
const float B_VISK = 2.0e-6f;   // gesekan kental (N m s/rad)

void setup() {
  Serial.begin(115200);
  Serial.println(F("pulsa,t_us"));

  const float inersia_total = I_KAT + (M1 + M2) * R * R;     // I + (m1+m2) R^2
  const float torsi_pen     = (M2 - M1) * G * R;             // (m2-m1) g R

  if (torsi_pen <= TAU_F) {
    Serial.println(F("# Torsi penggerak <= torsi gesek: katrol tidak bergerak."));
    return;
  }

  const unsigned long DT_US = 100;           // langkah waktu 100 mikrodetik
  const float dt = DT_US * 1e-6f;
  float theta = 0.0f, omega = 0.0f;
  unsigned long langkah = 0;
  unsigned long t_pertama = 0;
  uint16_t k = 1;

  while (k <= N_PULSA) {
    float alpha = (torsi_pen - TAU_F - B_VISK * omega) / inersia_total;
    omega += alpha * dt;                     // Euler semi-implisit
    float theta_baru = theta + omega * dt;
    langkah++;

    while (k <= N_PULSA && theta_baru >= k * DTHETA) {
      float f = (k * DTHETA - theta) / (theta_baru - theta);          // interpolasi
      unsigned long t_us = (langkah - 1) * DT_US + (unsigned long)(f * DT_US);
      if (k == 1) t_pertama = t_us;
      Serial.print(k);
      Serial.print(',');
      Serial.println(t_us - t_pertama);
      k++;
    }
    theta = theta_baru;
  }
  Serial.println(F("# selesai"));
}

void loop() {}

#else
// ---------------------------------------------------------------------------
// MODE 0: encoder KY-040 asli
// ---------------------------------------------------------------------------
const uint8_t PIN_CLK = 2;                   // pin interupsi INT0
const uint8_t PIN_DT  = 3;
const unsigned long DEBOUNCE_US = 1000;      // abaikan pulsa < 1 ms (kontak mekanis memantul)

volatile unsigned long t_buf[N_PULSA];       // waktu tiap pulsa (mikrodetik)
volatile uint16_t n_pulsa = 0;
volatile unsigned long t_terakhir = 0;
uint16_t n_tercetak = 0;
unsigned long t_pertama = 0;

void isrEncoder() {                          // dipanggil pada tepi turun CLK
  unsigned long sekarang = micros();
  if (sekarang - t_terakhir < DEBOUNCE_US) return;
  t_terakhir = sekarang;
  if (n_pulsa < N_PULSA) {
    t_buf[n_pulsa] = sekarang;
    n_pulsa++;
  }
}

void setup() {
  pinMode(PIN_CLK, INPUT_PULLUP);
  pinMode(PIN_DT, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIN_CLK), isrEncoder, FALLING);
  Serial.begin(115200);
  Serial.println(F("pulsa,t_us"));
}

void loop() {
  noInterrupts();
  uint16_t n = n_pulsa;                      // salin pencacah dengan aman
  interrupts();

  while (n_tercetak < n) {
    noInterrupts();
    unsigned long t = t_buf[n_tercetak];
    interrupts();
    if (n_tercetak == 0) t_pertama = t;
    Serial.print(n_tercetak + 1);
    Serial.print(',');
    Serial.println(t - t_pertama);
    n_tercetak++;
  }
}
#endif
