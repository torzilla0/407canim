# PSA-RE'den neler kullanılıyor

Kaynak: [prototux/PSA-RE](https://github.com/prototux/PSA-RE) (Apache 2.0), incelenen sürüm b4f092c (10 Aralık 2026).

## Uygulamada kullanılanlar

| PSA-RE dosyası | Ne var | Uygulamada nerede |
|---|---|---|
| `diag/AEE2004.full/CMM/HDI_SID803/lids/*.yml` (17 blok) | Her `21 xx` cevabının bayt bayt anlamı, çarpan, birim | `Sid803Data.java` (179 parametre), canlı ekran, CSV kolonları, `veri_sozlugu.md` |
| `diag/AEE2004.full/CMM/HDI_SID803/dtcs.yml` (228 kod) | PSA arıza kodlarının adları | Tam taramada `17 FF 00` cevabının çözümü |
| `diag/AEE2004.full/CMM/HDI_SID803/ioctls/70_LID.yml` | Turbo basınç elektrovalfi aktüatör testi ve cevap kodları | Turbo valf testi (`30 70 07` / `30 70 00`), cevaptaki durum baytlarının çözümü |
| `diag/AEE2004.full/CMM/HDI_SID803/ecu.yml` | Desteklenen servisler, oturum, tester present, CAN adresi 6A8/688 | Oturum açma (`10 C0`), CAN denemesi |
| `diag/protocols/KWP-PSA2000.yml`, `KWP2000.yml` | Servis listesi, oturumlar, negatif cevap kodları | Konsoldaki güvenlik listesi, red kodlarının Türkçe açıklaması |
| `cars/D2.yml` | 407'nin mimarisi (AEE2004 full CAN) ve hangi beyin modellerinin olabileceği | CAN testi fikri, adres taraması fikri |

## Kullanılmayanlar ve neden

| PSA-RE kısmı | Ne var | Durum |
|---|---|---|
| `HDI_SID803/ioctls` (turbo dışındaki 13 test) | Kızdırma rölesi, fan, EGR, yakıt debi/basınç regülatörü vb. | Bilerek eklenmedi: sadece turbo testi istisna |
| `HDI_SID803/routines/B0`, `B7` | Aktüatör test rutinleri (31 B0 / 31 B7) | Eklenmedi (yazma/çalıştırma) |
| `HDI_SID803A` | SID803'ün sonraki sürümü, aynı 17 blok | Bizim beyin SID803 (9655041480) |
| Diğer beyinler (`ABS`, `BSI`, `BVA`, `CMB`, `CLIM_AV`...) | Her birinin blokları ve kodları | Bu beyinlere soketten ulaşamıyoruz (CAN hatları pin 3/8'de olabilir) |
| `buses/AEE2004.full/HS.IS`, `LS.CONF`, `LS.CAR` | Beyinler arası CAN mesajları (devir, hız, yakıt seviyesi, km...) | CAN hattına erişim olursa dinleme için |
| `sandbox/` (seed/key algoritmaları) | Kilit açma | Bilerek kullanılmıyor |

## Bizim araç için dikkat çekenler

- `cars/D2.yml`: 407'de ABS/ESP beyni için `ESP_EBC_440_K` adında bir model var (parça 9660067280). Adındaki "K" K-line olabilir; adres taraması bunu deneyecek.
- `ioctls/70_LID.yml`: turbo testinin cevabı iki bayt: test durumu (01 sürüyor, 02 tamam, 04 sorun var, 11 durduruldu) ve aktüatör durumu (01 sıkışmış/ayrık, 02 sıkışmış/bağlı, 03 koruma devrede).
- `lids/D1.yml`: D1 bloğunun sadece sonundaki 2 bayt tanımlı (FAP katkı maddesi toplam miktarı); geri kalanı bilinmiyor, bu yüzden ham kaydediliyor.
- PSA-RE, beyinlerin K-line adreslerini vermiyor; sadece CAN kimliklerini veriyor. Bu yüzden adres taraması deneme yanılmayla yapılıyor.
