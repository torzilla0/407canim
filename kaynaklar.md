# Veri kaynakları

PSA-RE benzeri, bu araç için veri çıkarılabilecek kaynaklar. Hepsi okuma amaçlı kullanılıyor; yazma, kodlama, kilit açma (seed/key) içeren araçlar bilerek dışarıda bırakıldı.

## Doğrudan işimize yarayanlar

| Kaynak | Ne var | Nasıl kullanıyoruz / kullanacağız |
|---|---|---|
| [PSA-RE](https://github.com/prototux/PSA-RE) ([Discord](https://discord.gg/DPthrN2cbS), [wiki](https://github.com/prototux/PSA-RE/wiki)) | SID803 blokları, arıza kodları, 407'nin beyin listesi ve CAN adresleri | Uygulamanın çözümleme tablosu ve veri sözlüğü buradan. Tanımsız bloklarımızı (C7, 8A, F0, F1) Discord'a sorabiliriz. |
| [ScanDoc raporları](https://scandoc.online) | Başka araçlardan paylaşılmış gerçek teşhis raporları. Aralarında bizimkiyle aynı ek numaralı (96 55 04 14 80) bir 407 RHR SID803 raporu var. | Kendi değerlerimizi başka araçlarla karşılaştırmak ve parametre adlarını doğrulamak için. Sayfalar tarayıcı doğrulaması istiyor; telefondan açılıyor, buradan okunamıyor. |
| [autowp.github.io](https://autowp.github.io/) | 407 (2006) dahil PSA CAN mesajlarının çözümü: devir, hız, kilometre, su sıcaklığı, tüketim, gösterge mesajları | Sokette CAN hattı varsa ELM327 ile sadece dinleyerek (hiçbir beyne soru sormadan) çok hızlı kayıt alınabilir. Senaryo S0b. |
| [frenchcarforum.co.uk](https://frenchcarforum.co.uk/forum/) | Aynı motorla ilgili Diagbox ekran görüntüleri, arıza kodu açıklamaları, örnek değerler | Kodların PSA açıklamaları ve karşılaştırma değerleri. |
| DW10BTED4 / SID803 arıza kodu tablosu (Google Sheets, aramada bulundu) | Kod, açıklama, motor kodu | Arıza kodlarının ayrıntılı açıklaması. |

## Dolaylı / ileride

| Kaynak | Ne var | Not |
|---|---|---|
| [ludwig-v/arduino-psa-diag](https://github.com/ludwig-v/arduino-psa-diag) | CAN üzerinden UDS/KWP teşhis çerçeveleri gönderen Arduino programı | CAN'li araçlar için. Okuma komut listesi referans olabilir; yazma komutları kullanılmayacak. |
| [morcibacsi/PSACANBridge](https://github.com/morcibacsi/PSACANBridge), [rhaamo/simhub-esp32-peugeot-407](https://github.com/rhaamo/simhub-esp32-peugeot-407) | 407 dahil PSA araçlarda CAN mesajlarıyla çalışan projeler | CAN mesaj çözümleri için ikinci kaynak. |
| [iDoka/awesome-automotive-can-id](https://github.com/iDoka/awesome-automotive-can-id) | Markalara göre CAN veritabanı listesi (PSA bölümü var) | Başka PSA CAN kaynaklarına giden liste. |
| [blue-van blogu](https://blue-van.blogspot.com/2020/12/finding-peugeot-expert-extended-pids.html) | Diagbox'ın kayıt dosyalarından PSA komutlarını çıkarma yöntemi | Diagbox + Lexia gerekiyor; şu an yok. |
| [OBDb](https://github.com/OBDb) | Marka/model bazında topluluk OBD parametre veritabanı | 407 için kayıt bulamadım; ileride bizim verimizle katkı yapılabilir. |
| [klavkarr](https://www.klavkarr.com/compatible/peugeot-407-45000121) | Model/yıl bazında protokol bilgisi | 2004-2006 2.0 HDi için KWP FAST yazıyor; bizim gözlemimizle aynı. |

## Bilerek kullanılmayanlar

Seed/key algoritmaları, telekodlama ve ECU programlama araçları: beyne yazar veya kilit açar. Bu projenin kuralı sadece okuma.
