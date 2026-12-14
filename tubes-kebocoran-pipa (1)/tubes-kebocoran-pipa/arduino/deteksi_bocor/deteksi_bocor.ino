/*
  deteksi_bocor.ino
  Tubes Fisika Terapan, bagian mekanika fluida: deteksi kebocoran pipa PDAM.
  Dijalankan di Wokwi (rangkaiannya ada di diagram.json).

  Rumusnya sama dengan program Python:
    PDAM p_s --[sensor 1: P1,Q1]------ bocor (x_b, d_b) ------[sensor 2: P2,Q2]--> keran
    kontinuitas Q1 = Q2 + Q_bocor, gesekan dp = k * Q^2, Torricelli untuk lubang,
    dan tekanan di lubang dicari pakai bagi-dua.

  Wokwi tidak punya sensor debit dan sensor tekanan air, jadi pipanya dihitung di dalam
  Arduino lalu diberi derau acak biar mirip bacaan sensor asli.

  Pin:
    A0 = potensiometer tekanan PDAM (0-200 kPa)
    A1 = potensiometer diameter lubang (0-8 mm, paling kiri = tidak bocor)
    A2 = potensiometer letak bocor (0-20 m)
    D2 = tombol ganti tampilan LCD
    D5 = LED hijau (normal), D6 = LED merah (bocor), D8 = buzzer
    LCD 20x4 I2C di A4 (SDA) dan A5 (SCL)
  Serial 115200, format CSV:
    t_s,ps_kPa,d_mm,x_m,Q1,Q2,dQ_rata,P1_kPa,P2_kPa,alarm,x_perkiraan_m
*/

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int PIN_POT_P = A0, PIN_POT_D = A1, PIN_POT_X = A2;
const int PIN_TOMBOL = 2, PIN_HIJAU = 5, PIN_MERAH = 6, PIN_BUZZER = 8;

// ---------------- parameter pipa ----------------
const float RHO = 998.0;
const float D = 0.020;          // diameter dalam pipa [m]
const float L = 20.0;           // panjang pipa [m]
const float F_GESEK = 0.025;    // faktor gesek Darcy
const float D_KERAN = 0.010, CD_KERAN = 0.80;
const float CD_BOCOR = 0.62;
const float LPM = 60000.0;      // m^3/s -> L/menit

// ---------------- deteksi ----------------
const float AMBANG = 1.0;       // ambang selisih debit [L/menit]
const int JENDELA = 10;         // rata-rata 10 sampel (1 sampel/detik)
const float DERAU_Q = 0.3;      // derau sensor debit [L/menit]
const float DERAU_P = 0.5;      // derau sensor tekanan [kPa]

LiquidCrystal_I2C lcd(0x27, 20, 4);

float A_PIPA, K1M, K_KERAN;     // dihitung di setup
float bufDQ[JENDELA];
int idx = 0, terisi = 0;
int halaman = 0;
bool tombolLama = HIGH;
unsigned long tSampel = 0;
float q1f = 0, q2f = 0, P1f = 0, P2f = 0;   // rata-rata eksponensial untuk lokasi
bool awal = true;
int nStabil = 0;              // berapa detik setelan potensiometer tidak berubah
float psLama = -1, dLama = -1, xLama = -1;

// hasil model
float p_s, d_b, x_b, Q1, Q2, Qb, p_b, p2;

float acak(float sigma) {       // derau kira-kira normal (jumlah 4 bilangan acak)
  float s = 0;
  for (int i = 0; i < 4; i++) s += random(-1000, 1001) / 1000.0;
  return s * sigma * 0.866;
}

float debitLubang(float p, float d) {
  float a = PI * d * d / 4.0;
  return CD_BOCOR * a * sqrt(2.0 * max(p, 0.0f) / RHO);
}

// sisa kontinuitas di titik bocor
float sisa(float pb, float k1, float k2) {
  float q1 = sqrt((p_s - pb) / k1);
  float q2 = sqrt(pb / (k2 + K_KERAN));
  return q1 - q2 - debitLubang(pb, d_b);
}

void hitungPipa() {
  float xb = constrain(x_b, 0.5, L - 0.5);
  float k1 = K1M * xb, k2 = K1M * (L - xb);
  if (d_b < 0.0002 || p_s < 100) {           // tidak bocor
    float Q = sqrt(p_s / (k1 + k2 + K_KERAN));
    Q1 = Q2 = Q; Qb = 0; p_b = p_s - k1 * Q * Q;
  } else {                                   // metode bagi-dua
    float a = 0, b = p_s, fa = sisa(a, k1, k2);
    for (int i = 0; i < 40; i++) {
      float c = 0.5 * (a + b), fc = sisa(c, k1, k2);
      if (fa * fc <= 0) b = c; else { a = c; fa = fc; }
    }
    p_b = 0.5 * (a + b);
    Q1 = sqrt((p_s - p_b) / k1);
    Q2 = sqrt(p_b / (k2 + K_KERAN));
    Qb = debitLubang(p_b, d_b);
  }
  p2 = K_KERAN * Q2 * Q2;
}

void setup() {
  Serial.begin(115200);
  pinMode(PIN_TOMBOL, INPUT_PULLUP);
  pinMode(PIN_HIJAU, OUTPUT);
  pinMode(PIN_MERAH, OUTPUT);
  pinMode(PIN_BUZZER, OUTPUT);
  randomSeed(analogRead(A3));

  A_PIPA = PI * D * D / 4.0;
  K1M = F_GESEK * (1.0 / D) * RHO / (2.0 * A_PIPA * A_PIPA);  // per meter
  float aK = PI * D_KERAN * D_KERAN / 4.0;
  K_KERAN = RHO / (2.0 * (CD_KERAN * aK) * (CD_KERAN * aK));

  lcd.init();
  lcd.backlight();
  lcd.setCursor(0, 0); lcd.print("DETEKSI BOCOR PIPA");
  lcd.setCursor(0, 1); lcd.print("Mekanika Fluida");
  delay(1500);
  lcd.clear();
  Serial.println("t_s,ps_kPa,d_mm,x_m,Q1_Lpm,Q2_Lpm,dQ_rata_Lpm,P1_kPa,P2_kPa,alarm,x_perkiraan_m");
}

void loop() {
  bool tombol = digitalRead(PIN_TOMBOL);
  if (tombolLama == HIGH && tombol == LOW) { halaman = 1 - halaman; lcd.clear(); delay(30); }
  tombolLama = tombol;

  if (millis() - tSampel < 1000) return;     // 1 sampel per detik
  tSampel = millis();

  // ---- baca masukan ----
  p_s = analogRead(PIN_POT_P) / 1023.0 * 200000.0;   // Pa
  d_b = analogRead(PIN_POT_D) / 1023.0 * 0.008;      // m
  x_b = analogRead(PIN_POT_X) / 1023.0 * L;          // m
  x_b = constrain(x_b, 0.5, L - 0.5);   // lubang tidak tepat di sensor (sama seperti di hitungPipa)

  // kalau potensiometer diputar, kondisi pipanya berubah. Rata-rata lama harus dibuang,
  // kalau tidak, data kondisi lama dan baru tercampur dan tebakan letak bocor jadi ngawur.
  if (fabs(p_s - psLama) > 2000 || fabs(d_b - dLama) > 0.0002 || fabs(x_b - xLama) > 0.3) {
    awal = true;
    nStabil = 0;
    psLama = p_s; dLama = d_b; xLama = x_b;
  }
  if (nStabil < 1000) nStabil++;
  hitungPipa();

  // ---- "pembacaan sensor" = model + derau ----
  float q1 = Q1 * LPM + acak(DERAU_Q);
  float q2 = Q2 * LPM + acak(DERAU_Q);
  float P1 = p_s / 1000.0 + acak(DERAU_P);
  float P2 = p2 / 1000.0 + acak(DERAU_P);

  // ---- rata-rata bergerak selisih debit ----
  bufDQ[idx] = q1 - q2;
  idx = (idx + 1) % JENDELA;
  if (terisi < JENDELA) terisi++;
  float jumlah = 0;
  for (int i = 0; i < terisi; i++) jumlah += bufDQ[i];
  float dQrata = jumlah / terisi;
  bool alarm = (terisi == JENDELA) && (dQrata > AMBANG);

  // ---- perkiraan lokasi bocor dari P1, P2, Q1, Q2 (dirata-rata dulu) ----
  const float ALFA = 0.05;     // makin kecil makin halus (setara ~20 detik)
  if (awal) { q1f = q1; q2f = q2; P1f = P1; P2f = P2; awal = false; }
  q1f += ALFA * (q1 - q1f); q2f += ALFA * (q2 - q2f);
  P1f += ALFA * (P1 - P1f); P2f += ALFA * (P2 - P2f);
  float x_est = -1;
  bool siap = nStabil >= 30;   // tunggu 30 detik setelah setelan diubah
  if (alarm && siap) {
    float Q1s = q1f / LPM, Q2s = q2f / LPM;
    x_est = (P1f * 1000 - P2f * 1000 - K1M * L * Q2s * Q2s) / (K1M * (Q1s * Q1s - Q2s * Q2s));
    x_est = constrain(x_est, 0, L);
  }

  // ---- indikator ----
  digitalWrite(PIN_HIJAU, !alarm);
  digitalWrite(PIN_MERAH, alarm);
  if (alarm) tone(PIN_BUZZER, 1200); else noTone(PIN_BUZZER);

  // ---- LCD ----
  char s[21];
  char f1[8], f2[8], f3[8];
  if (halaman == 0) {
    dtostrf(q1, 5, 1, f1); dtostrf(q2, 5, 1, f2);
    snprintf(s, 21, "Q1 %s Q2 %s", f1, f2);        lcd.setCursor(0, 0); lcd.print(s);
    dtostrf(dQrata, 5, 2, f1);
    snprintf(s, 21, "Selisih %s L/mnt  ", f1);      lcd.setCursor(0, 1); lcd.print(s);
    dtostrf(Qb * 86400.0, 6, 2, f1);
    snprintf(s, 21, "Hilang %s m3/hr ", f1);        lcd.setCursor(0, 2); lcd.print(s);
  } else {
    dtostrf(P1, 5, 1, f1); dtostrf(P2, 5, 1, f2);
    snprintf(s, 21, "P1%s P2%s kPa", f1, f2);       lcd.setCursor(0, 0); lcd.print(s);
    dtostrf(d_b * 1000, 3, 1, f1); dtostrf(x_b, 4, 1, f2);
    snprintf(s, 21, "Atur: d%smm x%sm ", f1, f2);   lcd.setCursor(0, 1); lcd.print(s);
    if (alarm && siap) { dtostrf(x_est, 4, 1, f3); snprintf(s, 21, "Perkiraan x=%s m   ", f3); }
    else if (alarm) snprintf(s, 21, "Perkiraan: tunggu%2ds", 30 - nStabil);
    else snprintf(s, 21, "Perkiraan x= -      ");
    lcd.setCursor(0, 2); lcd.print(s);
  }
  lcd.setCursor(0, 3);
  lcd.print(alarm ? "STATUS: ** BOCOR ** " : "STATUS: normal      ");

  // ---- CSV ----
  Serial.print(millis() / 1000.0, 0); Serial.print(',');
  Serial.print(p_s / 1000.0, 2);       Serial.print(',');
  Serial.print(d_b * 1000.0, 3);       Serial.print(',');
  Serial.print(x_b, 3);                Serial.print(',');
  Serial.print(q1, 2);     Serial.print(',');
  Serial.print(q2, 2);     Serial.print(',');
  Serial.print(dQrata, 3); Serial.print(',');
  Serial.print(P1, 2);     Serial.print(',');
  Serial.print(P2, 2);     Serial.print(',');
  Serial.print(alarm ? 1 : 0); Serial.print(',');
  Serial.println(x_est, 2);
}
