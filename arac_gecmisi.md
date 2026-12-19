# Araç geçmişi: Peugeot 407 2.0 HDi (2005)

Bu dosya aracın teşhis geçmişini tutar. Her ölçüm oturumundan sonra yeni bir bölüm eklenir ve ham dosyalar `kayitlar/<tarih>/` klasörüne konur. En yeni oturum en üstte. Aracın verdiği her değerin anlamı ve formülü: [veri_sozlugu.md](veri_sozlugu.md). Yapılacak ölçüm senaryoları: [senaryolar.md](senaryolar.md). Veri kaynakları: [kaynaklar.md](kaynaklar.md).

## Araç ve beyin kimliği

| Bilgi | Değer | Kaynak |
|---|---|---|
| Motor beyni | Siemens SID803 (HDI_SID803) | FAPLite, 21 80 |
| PSA parça no | 9655041480 | 21 80 |
| Kalibrasyon (mod 09) | 9655 7700 99 | 09 04 |
| Yazılım referansı | 636108 | 21 FE |
| Protokol | ISO 14230-4 KWP fast (K-line), protokol 5 | ATDP |
| Motor beyni adresi | 0x10. İkinci bir beyin 0xA4'ten cevap veriyor (tanımlanmadı) | ATH1 ile 0100 |
| VIN | Okunamadı (09 02 desteklenmiyor) | |
| Beyin programlama | Fabrika 13.10.2004 (yazılım 568149), yeniden programlama 22.11.2006 (yazılım 636108) — tahmin, bkz. [bilinmeyen_bloklar.md](bilinmeyen_bloklar.md) | 21 F0, 21 FE |

**Bağlantı yöntemi:** `ATPC`, 6 sn bekleme, `ATSP5`, `ATSH8110F1`, `ATKW0`, `ATFI` (BUS INIT: OK), sonra `10C0` (50 C0). Genel OBD başlatmasıyla açılan oturumda 21xx, 1A ve 10 servisleri `7F .. 11` (desteklenmiyor) cevabı veriyor.

**Cevap veren 21xx blokları:** 80, 8A, A0, B0, C0, C3, C4, C5, C6, C7, C8, CA, CC, D1, E1, F0, F1, FE, FF. PSA-RE'de tanımı olmayanlar (C7, 8A, F0, F1, E1) uygulamada ham hex olarak kaydediliyor; C7 için tahmini çözüm [bilinmeyen_bloklar.md](bilinmeyen_bloklar.md) dosyasında.

## Arıza kodları

| Kod | Anlam (PSA-RE) | İlk görülme | Durum baytı | Son görülme |
|---|---|---|---|---|
| P1351 | Ön/son ısıtma rölesi devresi | önceki deneme (Torque) | 28 | 2026-12-17 |
| P1598 | Soğutma devresi by-pass elektrovalfi | önceki deneme (Torque) | 28 | 2026-12-17 |
| P1614 | Hız sınırlayıcı sert nokta anahtarı | önceki deneme (Car Scanner) | 28 | 2026-12-17 |
| P1644 | Hız sınırlayıcı sert nokta anahtarı | önceki deneme (Car Scanner) | 28 | 2026-12-17 |
| P0102 | Hava akış (MAF) sensörü sinyali | 2026-12-17 | 13 | 2026-12-17 |
| P0113 | Emme havası sıcaklık sinyali (MAF içi) | 2026-12-17 | 13 | 2026-12-17 |
| P2562 | Turbo konum kopya sinyali | 2026-12-17 | 28 | 2026-12-17 |
| P0299 | Turbo basınç sinyali (yetersiz basınç) | 2026-12-17 | 28 | 2026-12-17 |

Kodlar hiç silinmedi. Durum baytlarının (13 / 28) PSA'daki anlamı doğrulanmadı.

## Referans ölçümler (rölanti)

| Değer | 2026-12-17 19:22 | Önceki deneme (FAPLite) |
|---|---|---|
| Devir | 768 rpm | |
| Su sıcaklığı | 66 °C (ısınmamış) | |
| Akü | 14.24 V | 14.35 V |
| Enjektör 1 düzeltme | %95.16 | %95.94 |
| Enjektör 2 düzeltme | %106.86 | %106.08 |
| Enjektör 3 düzeltme | %105.30 | %103.74 |
| Enjektör 4 düzeltme | %90.48 | %91.26 |
| Ray basıncı istenen / ölçülen | 258.7 / 258.7 bar | |
| Hava akışı istenen / ölçülen | 561 / 436 mg/strok | |
| Turbo basıncı istenen / ölçülen | 1001 / 874 mbar | 895 mbar |
| Atmosfer basıncı | 894.6 mbar | |
| Turbo konum istenen / kopya | %87.8 / %10.5 (ölçekleri farklı) | |
| EGR konum istenen / kopya | %0 / %0.35 | |
| Yakıt sıcaklığı | 43 °C | |
| Emme havası (MAF içi / manifold) | 30 / 25 °C | |
| Klima gaz basıncı | 4.13 bar | 6.93 bar |

## Sahibinin bildirdiği belirtiler (18.12.2026)

- **Yakıt besleme:** Yakıt pompası arızalı. Sabah ilk çalıştırmadan önce yakıt filtresi hattındaki el pompasıyla (elcik) hava basılıyor, sonra marşa basılıyor.
  - Verilerde bakılacaklar: marşta ray basıncının yükselme süresi, kaç denemede çalıştığı, yük altında ray istenen/ölçülen farkı, yakıt debi ve basınç regülatörü açma oranları (C8), çalıştıktan sonraki ilk dakikalarda ray dalgalanması.
- **Tiz ses:** Sabah ilk çalıştırmadan sonra yaklaşık ilk 10 dakika tiz bir ses var. Şiddeti vites atışlarında ve gaza basışla değişiyor, sonra kayboluyor.
  - Ayırt etmek için (S17): vites boşta debriyaj bas-bırak (debriyaj bilyası / şanzıman giriş mili), boşta devir yükseltme (motor tarafı: turbo, yüksek basınç pompası, alternatör / kayış), direksiyon çevirme (direksiyon pompası). Ses kaydı ve işaretler veriyle aynı zaman çizgisinde.
  - Verilerde bakılacaklar: işaret anlarında devir, hız, vites, pedal, turbo istenen/ölçülen, ray basıncı, su ve yakıt sıcaklığı; sesin kaybolduğu an hangi sıcaklığa denk geliyor.

## Açık sorular

- P0299 ve P2562: turbo, gaz verilince istenen basınca ve konuma ulaşıyor mu? Tam gazlı sürüş kaydı gerekiyor.
- P0102 ve P0113: MAF sensörü yük altında istenen hava akışını takip ediyor mu, ani düşüşler var mı?
- Enjektör düzeltmeleri ısınmış motorda ve sürüş boyunca sabit mi kalıyor?
- 0xA4 adresindeki ikinci beyin hangisi?

## Oturumlar

### 2026-12-18: build-14 denemesi

- 00:00: Tam tarama (açıklama "deneme"), sürüşten hemen sonra, su 58 °C. Uygulama düzgün çalıştı: standart veri, 6 OBD kodu, 8 PSA kodu, 19 blok, tarama sonunda standart moda dönüş.
- Isınmaya başlamış rölantide EGR açık (%31) ve istenen hava (278 mg/strok) ile ölçülen (289 mg/strok) birbirine yakın. Soğuk rölantide görülen 561 / 436 farkının soğuk motor stratejisinden geldiği tahmini bununla uyumlu.
- Enjektör düzeltmeleri: 1: %95.2, 2: %106.1, 3: %103.7, 4: %92.8 (önceki ölçümlerle tutarlı).
- Turbo konum kopyası yine %10.54 (değişmiyor). Atmosfer 894.6 mbar, turbo basıncı 895 mbar.
- 23:59: İlk bağlantı denemesi "UNABLE TO CONNECT" verdi, ikinci denemede bağlandı. Build-16 ile otomatik ikinci deneme eklendi.
- 00:20: Sıcak marş + sürüş kaydı (açıklama "dominos-yurt sıcak"): 302 satır, 6 dk 7 sn, yeniden bağlanma yok.
  - Marş öncesi (kontak açık, motor kapalı, su 61 °C): akü 12.43 V, turbo basıncı 128 mbar, turbo konum istenen %0, kopya %10.54. Motor kapalıyken 128 mbar değeri internetteki başka bir 407 SID803 raporunda da aynı (0.128 bar); beyin motor dururken bu alanda gerçek basınç göstermiyor olabilir.
  - Marş: kontak voltajı 9.49 V'a düştü, marş anında ray basıncı 39 bar, ilk saniyede 282 bar; motor ~1 sn içinde çalıştı. Şarj 14.0-14.5 V.
  - Su 58 → 80 °C, fan hiç çalışmadı. Soğutma by-pass valfi %4 ile %96 arasında çalıştı. EGR istenen ile kopya birbirini takip ediyor (en fazla %90 / %72).
  - Turbo: istenen en fazla 2236 mbar, ölçülen en fazla 959 mbar; konum kopyası yine sabit %10.54. En yüksek hız 59 km/h, devir 2400, pedal %68.
  - Doğrulanması gereken: C0'daki turbo basıncı alanı gerçekten manifold basıncı mı? Yük altında standart PID 0B ile karşılaştırılacak.
- Ham dosyalar: `kayitlar/2026-12-18/`

### 2026-12-17: ilk ölçümler

- 18:51: Standart OBD taraması tamamlandı, 6 kod okundu. PSA bağlantısı kurulamadı (protokol aramada zaman aşımı).
- 19:10: `ATFI` ile ilk deneme BUS INIT: ERROR verdi (oturum açıktı).
- 19:17: Konsol testi. Genel oturumda PSA servisleri `7F .. 11` döndü. 0100 isteğine 0x10 ve 0xA4 cevap verdi.
- 19:22: Tam tarama başarılı. `ATKW0` ile hızlı başlatma OK, 8 PSA kodu ve 19 blok okundu. Rölanti değerleri yukarıdaki tabloda.
- 19:25 ve 19:28: İki kısa kayıt boş kaldı (uygulama hatası: PSA oturumundan sonra standart sorgular cevapsız). Build-6 ve sonrasında düzeltildi.
- 23:44: CAN testi (S0). ATSP6 (500 kbit/s, 11 bit), başlık 6A8 / cevap 688: `10C0` ve `21C0` → `CAN ERROR`. Soketin standart CAN pinlerinde (6/14) 500 kbit/s CAN görünmüyor; motor beynine sadece K-line'dan ulaşılıyor.
- 23:47: Tam tarama (açıklama "rölanti"). Konsoldan kalan CAN ayarları ve `ATH1` yüzünden standart kısım boş, PSA cevapları başlıklı geldiği için uygulama çözemedi; ham cevaplar dosyada duruyor. Build-14 ile düzeltildi (tarama öncesi adaptör sıfırlama).
- 23:50: İlk gerçek sürüş kaydı (açıklama "kısa sürüş yurttan misbaşa"): 235 satır, 4 dk 49 sn, saniyede ~0.8 satır, hızlı okuma eki (`21xx1`) çalıştı, yeniden bağlanma yok. Su 42 → 57 °C, en yüksek hız 34 km/h, en yüksek devir 2848.
  - Turbo: istenen basınç tam gazda 2108-2151 mbar, ölçülen en fazla 938 mbar (atmosfer 895). Neredeyse hiç basınç oluşmuyor.
  - Turbo konum kopyası bütün sürüş boyunca sabit %10.54; istenen konum %68-100 arasında değişiyor.
  - Hava akışı en fazla ~496 mg/strok, enjekte edilen yakıt en fazla ~30 mg/strok (düşük hava nedeniyle sınırlanmış görünüyor).
  - Ray basıncı istenen ile ölçülen birbirini takip ediyor (en fazla ~949 bar).
  - Yorum (kesin değil): P0299 ve P2562 kodlarıyla uyumlu. Turbo aktüatörüne vakum gelip gelmediği ve aktüatör çubuğunun hareket edip etmediği kontrol edilmeli.
- Ham dosyalar: `kayitlar/2026-12-17/`


## 18.12.2026 11:45 — K-line adres taraması ve CAN testi

Kontak açık, motor kapalı, akü 12,0 V. 15 adres denendi; **iki beyin** cevap verdi:

| Adres | Ne | 21 80 kimliği | Arıza kodları (17 FF 00) |
|---|---|---|---|
| 0x10 | Motor beyni, Siemens SID803 | parça 9655041480, tedarikçi 0x04 = Siemens | 8 kod, öncekilerle aynı |
| 0xA4 | **Otomatik şanzıman beyni, ZF** | parça 9643926680, tedarikçi 0x07 = Z.F., ek referans 9648339980 | **P1828** marşa engel (Start Lock) çıkışı, **P1706** tek dokunuş (sıralı vites) sensörü, **P1768** vites kilidi (Shift Lock) çıkışı; durum 0x12 |

- 0xA4 PSA oturumunu (10 C0 → 50) kabul ediyor; 10 81 ve 1A 80 desteklenmiyor (7F 12).
- Tedarikçi kodu ve üç kodun üçü de PSA-RE'deki BVA_ZF tanımlarıyla örtüşüyor. Yani araç **ZF otomatik şanzımanlı**. PSA-RE bu beyni sadece CAN'de (6A9/689) tanımlıyor; bu araçta K-line 0xA4'ten de erişiliyor.
- BVA_ZF'nin PSA-RE'de okunabilir blokları: 80, 82, A0, C0 (motor devri, şanzıman giriş ve çıkış devri, motor torku, pedal, **şanzıman yağ sıcaklığı**), C1, C2, FE.
- Diğer adresler (0x11-0x13, 0x17-0x19, 0x28-0x2A, 0x40, 0x58, 0x60, 0xD0): başlatma yok.

CAN testi (6/14 pinleri, kablosuz): 500 ve 250 kbit/s'de 6'şar sn dinlemede **hiç mesaj yok**, 9 beyne istek CAN ERROR. Soketin 6/14 pinlerinde CAN yok ya da bağlı değil.

Tiz ses açısından önemli: ses vites geçişlerinde ve gaza basışta değişiyor, ilk ~10 dk sürüyor; araç otomatik olduğu için şanzıman yağ sıcaklığı ve şanzıman giriş/çıkış devirleri sesle karşılaştırılacak ilk veri.


## 2026-12-18 11:57 Soğuk kontak tam tarama (şanzımanla birlikte)

- Su 1 °C, yakıt 1 °C, akü 12.09 V. Motor kodları: önceki 8 kod + U1118 (konfor CAN), P1693 (uzaktan uyandırma), durum 28.
- ZF şanzıman (0xA4): kodlama A0 → motor DW10BTED4, araç 407, shift lock var, keylock yok, ESP var. Kol P, program Eco. FE: üretim/programlama 27.07.2004, NB 1, yazılım 566154 → hiç yeniden yazılmamış.
- Şanzıman 21xx taraması: 11 blok (80, 8A, A0, C0, C1, C2, CA, F0, F1, FE, FF). 8A ve CA PSA-RE'de yok.

## 2026-12-18 12:03 S17 soğuk marş + tiz ses (3 elcik), 21.8 dk, ses kaydıyla

- Marş: su 1 °C. Marşa basılması 15.2. sn, motor 17.5. sn'de 1056 rpm → yaklaşık 2 sn'de çalıştı. Akü marşta 10.06 V'a indi, sonra 14.4 V şarj.
- Ray basıncı ilk ateşlemede 760 bar (istenen 470) kısa sıçrama, sonra istenen değeri takip ediyor (medyan fark 8 bar).
- Rölanti: soğukta 896 rpm → 864 → 832 → sıcakta 768 rpm. Normal ısınma davranışı.
- Isınma: 10. dk su 63 °C / yakıt 32 °C; 17. dk 80 °C. Termostat baypas oranı %96 → %3.9.
- C7 b15: marşla birlikte 1 oldu, 181.6 sn sonra (su 17 °C) 0'a döndü. Sıcak marşta (61 °C) 62 sn idi → süre sıcaklığa bağlı, ~3 dk üst sınır. Ard ısıtma (post-heating) yorumu güçlendi.
- Vites kolu testi: motor beyni vites=1'i 113-125. sn arasında gördü; aynı anda C7 b6 8 → 14 (tork konvertörü yükü) → b6 rölanti tork düzeltmesi yorumu güçlendi.
- Turbo (üçüncü kez aynı): tam gazda istenen ~2150 mbar, ölçülen 875-980 mbar (atmosfer 895-916). Turbo basınç solenoidi tam gazda %98.8 → beyin tam basınç istiyor, basınç oluşmuyor. P0299 ile uyumlu. Sıradaki adım: kaput açıkken turbo vakum valfi testi (aktüatör çubuğu oynuyor mu).
- Enjektör düzeltmeleri: 1. silindir ortalama %98.5 (en az 95.2), diğerleri %99.9-100.2.
- En yüksek hız 107 km/h, devir 3104, pedal %93. Telefon: GPS ve ivme var, barometre yok (rakım 824-1038 m).
- Şanzıman verisi bu kayıtta yok: motor oturumu açıkken 0xA4 kendi hızlı başlatması (ATFI) olmadan cevap vermedi (21C0, 81, 10C0 → NO DATA).
- Ses analizi (telefon mikrofonu): ilk 10 dk'da belirgin, sonra kaybolan sürekli bir tiz ton bulunamadı. 1-16 kHz bant seviyeleri aynı devir/hızda erken ve geç dönemde benzer. Zayıf bir aday: ~810 Hz sabit frekanslı ton (devirle değişmiyor), yalnızca ilk ~5 dk'da (su < 31 °C) görülüyor; elektrik motoru (kalorifer fanı vb.) da olabilir. 47. sn'de 3468 Hz kısa bip (uyarı sesi).
- Grafik: belgeler/s17_ozet.png

## 2026-12-18 13:00 Uygulama: şanzıman kaydı modu (build-35)

- Sürüşte şanzıman okunamadığı için ayrı mod eklendi: sadece 0xA4 ile bağlanır, motor okunmaz. Hesaplanan kolonlar: konvertör kayması, giriş/çıkış oranı. Rehber S18.
- Rapor: raporlar/Peugeot_407_soguk_tarama_ve_S17_2026-12-18.pdf (13 sayfa).
- Şanzıman büyük ihtimalle ZF 4HP20 (4 ileri): ZF beyni 2004, MV1/MV2 + 4 regülatör; plakadan doğrulanacak.

## 2026-12-19 14:01 Soğuk tam tarama (kontak açık, motor kapalı)

- Su 2 °C, yakıt 3 °C, emme havası 5 °C, atmosfer 915.9 mbar. Akü 11.98 V (kontak açık, motor kapalı; 18.12'de 12.09 V idi → biraz zayıf, soğuk sabah için sınırda).
- Motor kodları değişmedi: P1644, P1614, P1351, P1598, P0102, P0113, P2562, P0299, U1118, P1693. P0102 ve P0113 durum 12, diğerleri 28.
- Turbo konum kopyası yine %10.54 (kontak açıkta da sabit).
- ZF kodları aynı üç kod (P1828, P1706, P1768), durum baytı bu kez 0x11 (18.12'de 0x12).
- Not: 0100 / 0101 sorgularına iki beyin cevap veriyor (`4100983B0011` motor, `410080000010` ikinci beyin, büyük ihtimalle ZF).

## 2026-12-19 14:04 S18 ilk şanzıman kaydı (build-36, sadece 0xA4), 9 dk 15 sn, ses kaydıyla

- Bağlantı sağlam: 1455 satır (saniyede ~2.6), hiç yeniden bağlanma yok. Motor verisi bu modda yok.
- Şanzıman yağı 4-5 °C → 38 °C (9 dk). Kayıt başında motor 887 rpm (marştan ~20 sn sonra).
- Vites oranları 4HP20 ile uyumlu: 1. vites ~2.7, 2. ~1.45, 3. ~1.0 (4. vitese çıkmadı, en yüksek 54 km/h). Geçişler: 1→2 ~1770 rpm (pedal %44), 2→3 ~1910 rpm / 53 km/h; kickdown 3 kez, 100 pedalde 2→1.
- Tork konvertörü: P'de rölantide türbin motorun ~%92'si (783 → ~715 rpm), D'de duran araçta türbin 0 (normal). Kilitleme (motor = giriş devri) yağ 15 °C'de bile 2./3. viteste devreye girdi.
- Kol P/R/N/D hepsi doğru okundu. MV1/MV2: 1. viteste 1/1, 2.-3. viteste 1/0.
- Anormal bir şanzıman davranışı görülmedi.
- Ses (kullanıcı: ilk sürüşte gaza basınca ve vites geçişlerinde artan tiz ses, rölanti beklemesinden sonra kesildi): ölçümle doğrulandı. Aynı devir (±100), pedal (±12) ve hızda (±8 km/h) 1. sürüş − 2. sürüş: 1-2,5 kHz +4…+6 dB, 4,5-8 kHz +3…+8 dB (devirle artıyor); 100-300 Hz kontrol bandında fark yok. Tek tonlu dişli çizgisi yok, geniş bantlı tıslama/ıslık karakteri. Şanzıman verisi o sırada normal. Adaylar: egzoz flanşı/manifold sızıntısı (soğukta açık), hava hortumu kaçağı, kayışla dönen yardımcılar, soğuk yağda şanzıman pompası.
- 308-397. sn arası P'de rölanti beklemesi (tüm bantlarda sessiz dönem; parça kapanması değil).
- İŞARET: 433.6. sn (14:11:36).
- Grafik: belgeler/s18_ozet.png. Rapor: raporlar/Peugeot_407_ilk_sanziman_kaydi_S18_2026-12-19.pdf (7 sayfa).
