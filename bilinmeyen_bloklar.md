# PSA-RE'de tanımı olmayan bloklar: çözüm denemesi (18 Aralık 2026)

Kaynak veri: iki sürüş kaydı (`kayitlar/2026-12-17/…misbasaka.csv`, `kayitlar/2026-12-18/…dominos_yurt_sicak.csv`), motor çalışırken 525 satır, ve 5 tam taramadaki tek okumalar. Yöntem: her baytın sürüş boyunca nasıl değiştiğine bakıp PSA-RE ile çözülen bilinen değerlerle (devir, hız, pedal, voltaj, ray, EGR...) karşılaştırmak. Analiz betikleri: `araclar/cozum/`.

Güven seviyesi: **kesin** = bilinen bir değerle birebir aynı; **güçlü** = davranışı açık, ölçeği ya da adı tahmin; **zayıf** = sadece bir şeyle birlikte değişiyor.

## C7 (canlı, 16 bayt)

| Bayt | Aralık | Tahmin | Güven | Dayanak |
|---|---|---|---|---|
| 1 | 0-92 | Devir ÷ 32 | kesin | C0 bayt 1 ile aynı ölçek; ×32 = devir (Şekil) |
| 2 | 98-127 | Akü voltajı × 0,113 | kesin | Rölantide 0x7E = 14,24 V, C0 akü alanıyla aynı bayt |
| 3 | 154-191 | Pedalla ilgili (ham) | zayıf | Pedalla r = 0,87; bayt 5 ile r = 0,79 |
| 4 | 90-118 | Kontak beslemesi (+APC) × 0,113 | kesin | 0x75 = 13,22 V, C6'daki kontak voltajıyla aynı; bayt 2'den hep 8-10 adım düşük |
| 5 | 122-173 | Pedalla ilgili (ham), muhtemelen pedal sensörünün ikinci izi ya da tork isteği | güçlü | Pedalla r = 0,93 |
| 6 | 0-15 | Rölanti regülatörü düzeltmesi (?) | zayıf | Çoğunlukla araç dururken ve pedal bırakılmışken sıfırdan farklı |
| 7 | 35-60 | Ray basıncıyla ilgili (adım başına ~26 bar) | zayıf | Ray basıncıyla r = 0,72 |
| 8 | 18-255 | Bilinmiyor; rölantide 255, sürüşte 25-31 | zayıf | 255 muhtemelen "geçersiz / kullanılmıyor" işareti |
| 9 | hep 0 | | | |
| 10 | 0-59 | Araç hızı, km/h | kesin | C4 hızıyla r = 0,999, eğim 1,00 |
| 11 | 1 / 4 / 8 | Motor durumu: 1 = motor duruyor, 4 = yüksüz (rölanti, pedal bırakılmış), 8 = yüklü (pedala basılıyor) | güçlü | Kontak açık motor kapalıyken 1, marşla 4, pedala basınca 8 |
| 12 | 0 / 1 | Rölanti regülasyonu devrede | güçlü | Sadece pedal sıfırken 1; marştan ~13 sn sonra devreye giriyor |
| 13 | 0 / 1 | Bayt 12'nin ikizi | güçlü | Okumaların %99,4'ünde bayt 12 ile aynı |
| 14 | 0-154 | EGR ile ilgili (?) | zayıf | EGR istenen konumla r = 0,63 |
| 15 | 0 / 1 | Marş sonrası faz (muhtemelen son ısıtma: kızdırma bujilerinin marştan sonra da çalışması) | güçlü | Marş anında 1 oluyor, ~62 sn sonra 0'a dönüyor (su 61 °C). Motor zaten çalışırken başlayan Sürüş 1'de hiç 1 olmadı |
| 16 | hep 1 | | | |

![C7 marş anı](belgeler/c7_mars.png)

Uygulamada (build-27 ve sonrası) bu tahminler kayıt dosyasında `C7_TAHMIN_…` kolonları olarak çözülüyor; ham `C7_ham_hex` kolonu da duruyor.

**Doğrulamak için:** Soğuk marşta (S1 + S2) bayt 15'in daha uzun süre 1 kalması gerekir; son ısıtma süresi su sıcaklığı düştükçe uzar. Bu doğru çıkarsa kızdırma rölesi arızasıyla (P1351) da bağlantılı bir veri elde etmiş oluruz.

## FE ve F0: yazılım güncellemesi izi

FE bloğu PSA-RE'de "tedarikçi kimliği" olarak tanımlı. PSA-RE 7-9. baytları tek bir sayı olarak çözüyor (854532), ama baytlar `0D 0A 04` = **13.10.2004** tarihi gibi okunuyor. Aynı yapıda iki tarih ve iki yazılım numarası var:

| Blok | Tarih 1 (bayt 7-9) | Tarih 2 | Sayaç | Yazılım no |
|---|---|---|---|---|
| F0 | 13.10.2004 | 13.10.2004 | 1 | 568149 |
| FE | 13.10.2004 | **22.11.2006** (bayt 14-16: `16 0B 06`) | 2 | **636108** |
| F1 | boş (hepsi FF) | | | |

Yorum (internet kaynaklarıyla büyük ölçüde doğrulandı, aşağıya bakın): beyin 13 Ekim 2004'te fabrikada 568149 yazılımıyla programlanmış, **22 Kasım 2006'da bir kez yeniden programlanmış** ve 636108 yazılımına geçmiş (sayaç 1 → 2). Bu muhtemelen bir servis kampanyası ya da yazılım güncellemesi. F0 ilk kaydı, FE güncel kaydı tutuyor; F1 üçüncü kayıt için ayrılmış ve boş.

## Değişmeyen bloklar

| Blok | İçerik | Tahmin |
|---|---|---|
| 8A | `00 27 00 00 FF FF FF FF 00…` | Bilinmiyor. 0x27 = 39 bir sayaç olabilir; 5 okumada hiç değişmedi |
| D1 | `01 01 00…` sonra 5 kez `199A / 1999`, sonra sıfırlar | `0x199A ÷ 0x10000 ≈ 0,1`: beş tane 0,1 değerinde katsayı, muhtemelen varsayılan değerde öğrenme/uyarlama katsayıları. PSA-RE'deki D1 tanımı (66 bayt, FAP katkı maddesi) bu beynin cevabına (36 bayt) uymuyor |
| E1 | boş cevap (`61 E1`) | Blok var ama içeriği yok |

## İnternet kaynaklarıyla kontrol (18.12.2026)

C7, 8A ve D1 için internette yayımlanmış bir tanım bulunamadı; PSA-RE dışında SID803 blok yapısını açan herkese açık bir kaynak yok. Diğerleri:

**FE / F0 (doğrulandı):**
- frenchcarforum'daki "[2006] Peugeot 407 SW 2.0 HDi Cutting Out on Motorway" başlığında başka bir 407'nin SID803A beyninin FE cevabı var: `61FE 00000000 0430 010206 0289010A 010206 FE 00000001 622734`. Aynı yapı: 7-9. baytlarda tarih (01.02.2006), ikinci tarih aynı gün, sayaç 01, son 3 bayt yazılım numarası (araç programı onu "Reference 1: 622734" diye gösteriyor). O araç hiç yeniden programlanmamış: iki tarih aynı, sayaç 1. Bizimkinde ikinci tarih 22.11.2006 ve sayaç 2.
- ludwig-v/arduino-psa-diag: KWP'de FE "ZI (tanımlama) bölgesi", son 6 karakter güncel kalibrasyon.
- PSA'nın EP0939355 patenti: beynin belleğinde "güncelleme işlemlerinin geçmişini" tutan bir bölge tarif ediyor. F0 / F1'in bu geçmiş kayıtları olduğu yorumuyla uyumlu.
- O dönemde 407'ler için motor beyni yazılımı güncelleyen geri çağırmalar vardı (ör. Avustralya PRA 2006/8484: 2005-2006 407, zor çalışma / stop etme / motor ışığı). Bizim aracın 2006 güncellemesinin hangi kampanya olduğu bilinmiyor.

**C7 bayt 12 (rölanti regülasyonu):** Renault teşhis belgelerinde "Régulation ralenti ACTIVE" durumu ve marştan belli bir süre sonra devreye giren rölanti düzeltmesi tarif ediliyor; PSA HDi belgelerinde de rölanti regülasyonu ayrı bir fonksiyon. Bayrağın marştan ~13 sn sonra 1 olması bu yapıya uyuyor. Ad hâlâ tahmin.

**C7 bayt 15 (marş sonrası faz):** Son ısıtma tahmini zayıfladı. Citroën'in SID803 eğitim belgesi dört kızdırma durumu sayıyor (marştan önce, marş sırasında, marştan sonra, düşük yükte veya dış istekle), ama başka üreticilerin belgelerinde son ısıtma genelde su 40-60 °C'nin altında çalışıyor; bizim marşta su 61 °C idi. Diğer aday: süreye bağlı bir "marş sonrası faz". Ayırt etme yolu: S17 soğuk marşında bayrak çok daha uzun (dakikalarca) 1 kalırsa son ısıtma, yine ~60 sn sürerse süreye bağlı faz.


### 18.12 S17 soğuk marş sonrası güncelleme

- C7 b15: soğuk marşta (1 °C) 181.6 sn, sıcak marşta (61 °C) 62 sn → süre sıcaklığa bağlı, ~180 sn tavan. Ard ısıtma (post-heating) en güçlü aday.
- C7 b6: vites D/R'ye alınınca 8 → 14 → rölanti tork düzeltmesi yorumu güçlendi.
- ZF FE: `61FEF5FCFFFF07861B0704050306121B0704FE00000001566154` → tarih 27.07.04 (iki kez), NB 1, yazılım 566154; yeniden programlama yok.

## ZF 0xA4 — S18 sürüş kaydından (2026-12-19)

- C0 düzeni: `61 C0 | motor(2B)/8 | giriş(2B)/8 | çıkış(2B)/8 | b6 | b7 | b8 | b9 | b10`.
  - b6: PSA-RE "ENGINE_TORQUE = b6-100 Nm" → rölantide -73, tam gazda -37 çıkıyor; formül yanlış görünüyor. Ham değer 13-64, pedalla güçlü artıyor (r=0.86). Gerçek ölçek bilinmiyor.
  - b7: 0-255, çıkış devriyle ilişkili (r=0.6), anlamı bilinmiyor.
  - b8: 12-64, pedalla r=0.94 (tork isteği olabilir).
  - b9: pedal ×2 (pedal % = b9/2, r=1.00).
  - b10: yağ sıcaklığı + 55.
- C2 b1 = kol: 00 P, 04 D, 05 N, 06 R (PSA-RE çözümü her zaman 0 veriyor, yanlış).
- C2 b4: C0/C1 sadece 2. ve 3. viteste (konvertör kilitlemesi / kavrama olabilir). b5: 78 = 1. vites/duruş, 38 = 2.-3. vites, 58 = MV2 tek açık.
- CA (`61CA02000000000000`) ve 8A tüm kayıt boyunca sabit.
