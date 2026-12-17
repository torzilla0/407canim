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

Yorum (güçlü tahmin): beyin 13 Ekim 2004'te fabrikada 568149 yazılımıyla programlanmış, **22 Kasım 2006'da bir kez yeniden programlanmış** ve 636108 yazılımına geçmiş (sayaç 1 → 2). Bu muhtemelen bir servis kampanyası ya da yazılım güncellemesi. F0 ilk kaydı, FE güncel kaydı tutuyor; F1 üçüncü kayıt için ayrılmış ve boş.

## Değişmeyen bloklar

| Blok | İçerik | Tahmin |
|---|---|---|
| 8A | `00 27 00 00 FF FF FF FF 00…` | Bilinmiyor. 0x27 = 39 bir sayaç olabilir; 5 okumada hiç değişmedi |
| D1 | `01 01 00…` sonra 5 kez `199A / 1999`, sonra sıfırlar | `0x199A ÷ 0x10000 ≈ 0,1`: beş tane 0,1 değerinde katsayı, muhtemelen varsayılan değerde öğrenme/uyarlama katsayıları. PSA-RE'deki D1 tanımı (66 bayt, FAP katkı maddesi) bu beynin cevabına (36 bayt) uymuyor |
| E1 | boş cevap (`61 E1`) | Blok var ama içeriği yok |
