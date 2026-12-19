# Veri toplama senaryoları

Amaç: motorun her çalışma koşulunda ne veri verdiğini kayda geçirmek. Her senaryo bir kez yapıldıktan sonra "Durum" sütununu güncelliyorum. Senaryo sonunda uygulamanın sorduğu açıklamaya tablodaki **Açıklama** metnini yaz; dosyalar o adla kaydedilir ve hangi senaryoya ait oldukları anlaşılır.

**Genel kurallar**
- Telefon tutucuda olsun. Sürerken telefona dokunma; kaydı park halindeyken başlat ve bitir.
- Tam gaz ve hızlanma senaryolarını sadece yasal ve güvenli bir yolda, trafik yokken yap.
- Kapalı garajda motoru çalışır bırakma.
- Soğuk motoru yüksek devre çıkarma; devir senaryoları sıcak motorla.
- PSA kutusu her zaman işaretli olsun.

**Kaynaklar:** PSA test koşulları (sıcak motor, tam yük, vitesleri 3. vitese kadar çıkarma) Citroën/PSA servis dokümanından; marşta ray basıncı ve kontak açıkken turbo konumu değerleri frenchcarforum.co.uk tartışmalarından; soğuk beklemeden sonra sıcaklık sensörlerinin birbirine yakın olması ve kontak açıkken manifold basıncının atmosfer basıncına eşit olması genel teşhis kuralı.

## Öncelik 1: bu hafta

| # | Senaryo | Ne zaman | Nasıl | Mod | Açıklama | Ne öğreniriz | Durum |
|---|---|---|---|---|---|---|---|
| S0 | CAN bağlantı testi | Bir kez, herhangi bir zaman | Bağlan, konsola sırayla: `ATSP6`, `ATH1`, `ATSH6A8`, `ATCRA688`, `ATFCSH6A8`, `ATFCSD300000`, `ATFCSM1`, `10C0`, `21C0`. Ekran görüntüsü al. | Konsol | - | Sokette CAN var mı. Varsa kayıt birkaç kat hızlanır, diğer beyinler okunur. | 17.12: 500 kbit/s 11 bit (ATSP6) → `CAN ERROR`. 250 kbit/s (ATSP8) denenmedi. |
| S0b | CAN dinleme (sadece S0'da CAN çıkarsa) | Motor çalışırken, park halinde | Bağlan, konsola: `ATSP6`, `ATH1`, `ATS1`, `ATMA`. 20 sn bekle, sonra herhangi bir komut yazıp durdur. Ekran görüntüsü + iletisim dosyası. | Konsol | - | Sokette yayınlanan CAN mesajları var mı. Varsa hiçbir beyne soru sormadan saniyede çok sayıda değer (devir, hız, km, sıcaklık, tüketim) kaydedilebilir. Çözüm için autowp.github.io. | S0'da CAN çıkmadığı için beklemede. |
| S1 | Soğuk kontak, motor kapalı | Sabah, araç gece boyu beklemişken | Kontağı aç, motoru çalıştırma. Bağlan, Tam tarama. | Tam tarama | soguk kontak | Bütün sıcaklık sensörleri (su, yakıt, emme, MAF) dış sıcaklığa yakın olmalı. Turbo basıncı atmosfer basıncına eşit olmalı. Turbo konum kopyasının dinlenme değeri. Sensör besleme 5 V. Akünün dinlenme voltajı. | |
| S2 | Soğuk marş ve ısınma | S1'in hemen ardından | Kontak açıkken Kaydı başlat. Motoru çalıştır. 10-15 dk rölantide bekle (su 80 °C'yi geçene ya da fan dönene kadar). Durdur. | Kayıt | soguk mars isinma | Marş devri ve marşta ray basıncı (forumlarda ~200 bar). Marşta akü düşüşü. Isınma eğrisi, termostatın açıldığı sıcaklık, soğutma by-pass valfi (P1598), enjektör düzeltmelerinin sıcaklıkla değişimi. | |
| S3 | Sıcak rölanti taraması | Motor 80 °C üstündeyken, sürüş sonrası | Rölantide Tam tarama. | Tam tarama | sicak rolanti | Asıl referans: enjektör düzeltmeleri, ray, hava, turbo, EGR sıcak motorda. Haftada bir tekrar → zaman içindeki eğilim. | |
| S5 | Pedal ve anahtar testi | Motor kapalı, kontak açık | Kaydı başlat. 10 sn bekle. Gaz pedalına 5 saniyede yavaşça sonuna kadar bas, en sonda "sert noktayı" geçip tabana bas, 3 sn tut, yavaşça bırak. 3 kez. Sonra debriyaja 3 kez, frene 3 kez bas. Durdur. | Kayıt | pedal testi | Pedal sensörünün doğrusallığı. Sert nokta anahtarı çalışıyor mu (P1614/P1644). Debriyaj ve fren anahtarları. | |
| S8 | Tam yük hızlanma | Motor sıcak, güvenli düz yol | Kaydı park halindeyken başlat. 3. viteste ~1300 devirden ~4000 devire tam gaz, 2-3 kez. Arada 30 sn normal sür. Durdur. | Kayıt | 3 vites tam gaz | Asıl turbo testi: istenen ve ölçülen turbo basıncı (P0299), istenen ve ölçülen turbo konumu (P2562), hava akışı (P0102), ray basıncı, enjekte edilen yakıt. | |
| S16 | Turbo vakum valfi testi | Önce motor kapalı (kontak açık), sonra rölantide; araç duruyor, el freni çekili | Bağlan, "Turbo vakum valfi testi"ne bas, onayla. 15 sn bekle; motor kapağı açıksa turbo aktüatör çubuğuna bak (oynuyor mu). İki durumda da ayrı yap. | Aktüatör testi | turbo testi kapali / turbo testi rolanti | Beyin valfi çalıştırınca turbo konum kopyası (%10.54'te sabit) değişiyor mu. Değişmezse vakum hattı, valf veya sıkışmış kanat. | |

## Öncelik 2: önümüzdeki iki hafta

| # | Senaryo | Ne zaman | Nasıl | Mod | Açıklama | Ne öğreniriz | Durum |
|---|---|---|---|---|---|---|---|
| S4 | Sıcak rölanti, yükler | Motor sıcak, park halinde | Kaydı başlat. 1 dk hiçbir şey yapma. Klimayı aç, 1 dk. Kapat. Farlar + arka cam rezistansı + kalorifer fanı en yüksek, 1 dk. Kapat. Direksiyonu sonuna kadar çevir, 5 sn tut, bırak. 1 dk bekle. Durdur. | Kayıt | rolanti yukler | Rölanti kararlılığı, yükte enjektör düzeltmeleri, klima gaz basıncı açık/kapalı, şarj voltajı. | |
| S6 | Boşta devir basamakları | Motor sıcak, park halinde, el freni çekili | Kaydı başlat. 1500, 2000, 2500, 3000 devirde 10'ar sn tut. Sonra rölantiden 3000'e hızlı bas-bırak, 3 kez. Durdur. | Kayıt | bosta devir | Yüksüz ray basıncı takibi, EGR'nin devirle kapanması, hava akışı-devir ilişkisi. | |
| S7 | Sabit hız seyir | Motor sıcak | Kaydı başlat. 50 km/h (3. vites), 90 km/h (5. vites), 110-120 km/h her biri 1 dk sabit. Durdur. | Kayıt | sabit hiz 50 90 110 | Kısmi yükte EGR çalışırken istenen ve ölçülen hava akışı, seyir turbo basıncı, enjekte edilen yakıt (tüketim). | |
| S11 | Motor freni | Motor sıcak, boş yol | Kayıt açıkken 4. viteste 100'den 40 km/h'ye pedala basmadan yavaşla. 2 kez. | Kayıt | motor freni | Yakıt kesme (enjeksiyon 0), ray basıncının düşüşü, turbo basıncının boşalması. | |
| S13 | Sıcak motor yeniden çalıştırma | Bir sürüşten hemen sonra | Motoru durdur, 5 dk bekle. Kontak açıkken Kaydı başlat, çalıştır, 1 dk rölanti, Durdur. | Kayıt | sicak mars | Sıcak marş davranışı: marş süresi, marşta ray basıncı. S2 ile karşılaştırma. | |

## Öncelik 3: zamana yay

| # | Senaryo | Ne zaman | Nasıl | Mod | Açıklama | Ne öğreniriz | Durum |
|---|---|---|---|---|---|---|---|
| S9 | Uzun yokuş | Yokuşlu bir yol bulduğunda | Kayıt açıkken uzun bir yokuşu 4. ya da 5. viteste, gazı fazla basarak 30 sn+ çık. | Kayıt | yokus | Uzun süreli yükte turbo basıncı ve konumu. Forumlarda P2562 en çok yokuşta görülüyor. | |
| S10 | Uzun otoyol | 20 dk+ otoyol sürüşü | Baştan sona kayıt. | Kayıt | otoyol uzun | Isıl denge, fan, yakıt sıcaklığı, sürekli yükte enjektörler. | |
| S12 | Şehir içi ve sıcakta bekleme | Trafikli bir sürüş | Baştan sona kayıt; sonunda motor çalışırken 5 dk bekle. | Kayıt | sehir ici | Dur-kalkta sıcaklıklar, fanın devreye girdiği sıcaklık (C5 bloğu). | |
| S14 | Haftalık tekrar | Her hafta | S3 (sıcak rölanti taraması). Her sürüşte kayıt. | Tarama + kayıt | sicak rolanti / serbest | Zaman içindeki değişim (enjektörler, ray, hava, kodlar). | |
| S15 | Mevsim / hava farkı | Çok soğuk sabah (0 °C altı) ve ılık bir gün | S1 + S2'yi tekrarla. | Tarama + kayıt | soguk kontak eksi / soguk mars eksi | Soğuğun marşa, kızdırmaya (P1351) ve ısınmaya etkisi. | |

## Notlar

- S1 ve S2 aynı sabah arka arkaya yapılır; S3 ve S8 aynı sürüşte yapılabilir (önce S8, sonra park edip S3).
- Kayıtta motor marşa basılırken voltaj düşer; ELM327 kısa süre kopabilir. Uygulama kendi kendine yeniden bağlanır, sütun `yeniden_baglanma` bunu gösterir.
- Senaryo bitince dosyaları ve `aciklamalar.txt`'yi gönder; sonuçları `arac_gecmisi.md`'ye işliyorum.


## S17 Sabah soğuk marş + tiz ses testi (uygulamada rehberli)

Ne zaman: araç gece boyunca bekledikten sonra, sabahki ilk çalıştırma. Mod: kayıt, PSA + telefon sensörleri + ses kaydı.
Adımlar: elcikle hava basma, kontak açık 10 sn kayıt, marş (her denemede İŞARET), tiz ses başlayınca İŞARET, boşta debriyaj bas-bırak, boşta 2000 devir, direksiyon sağ-sol, 10-15 dk normal sürüş (ses değiştikçe İŞARET), ses kesilince İŞARET.
Açıklama: kaç kez elcik basıldı, marş kaç denemede tuttu, işaretlerin sırası.
Amaç: yakıt beslemesi (marşta ray basıncı), son ısıtma süresi (C7 bayt 15), tiz sesin kaynağı (motor / debriyaj / şanzıman / direksiyon pompası) ve sesin kaybolduğu sıcaklık.
Durum: henüz yapılmadı.


- 2026-12-18: S17 yapıldı (su 1 °C, 3 elcik). Motor verisi ve ses tamam; şanzıman kolonları gelmedi (0xA4 ayrı başlatma istiyor). Tiz ses mikrofonda belirgin çıkmadı; tekrarında telefonu motor tarafına yakın koy ve sesi duyduğun anlarda İŞARET KOY.

## S18 Sabah soğuk marş: şanzıman kaydı + tiz ses (build-35)

S17'nin şanzıman versiyonu. Uygulamada **Rehberli senaryo sec > S18**. Sadece şanzıman beyni okunur (yağ sıcaklığı, motor/giriş/çıkış devri, konvertör kayması, vites oranı, kol, regülatör akımları); motor verisi bu kayıtta yok.
Adımlar: elcik → kontak aç → bağlan → şanzıman kaydını başlat → marş → rölanti 30 sn → P-R-N-D → D'de frenle 15 sn bekle → P'de 2000 rpm → sürüş (ses duyulunca/kesilince İŞARET KOY) → durdur → açıklama.
Amaç: tiz sesin şanzıman yağ sıcaklığı, konvertör kayması ve vites ile ilişkisini görmek.
Durum: 19.12 14:04'te yapıldı (kayitlar/2026-12-19). Şanzıman normal; ses için kesin sonuç yok. Tekrarında ses duyulunca bir İŞARET, kesilince ikinci İŞARET koy.
