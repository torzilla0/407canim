# OBD Kayit (Peugeot 407 2.0 HDi)

Android uygulamasi. Klasik Bluetooth ELM327 ile araçtan alabildigi her veriyi okur, dosyaya yazar, dosyalari Claude'a paylasmani saglar. **Sadece okuma yapar**: ariza kodu silme, beyne yazma, kodlama ve guvenlik erisimi komutlari kodda engellidir.

## APK'yi derlemek (bilgisayar gerekmez)

1. GitHub'da yeni bir repo ac, bu klasordeki her seyi (gizli `.github` klasoru dahil) yukle.
2. Repo'da **Actions** sekmesine gir. "APK derle" otomatik calisir (calismazsa "Run workflow" de).
3. Yesil tik gelince calismaya tikla, en altta **Artifacts > OBDKayit-apk** dosyasini indir.
4. Zip'in icindeki `app-debug.apk`'yi telefona kur ("bilinmeyen kaynaklar" izni isteyecek).

Derleme hata verirse kirmizi adimdaki log'u kopyalayip Claude'a gonder.

## Kullanim

1. Telefon Ayarlar > Bluetooth'tan ELM327'yi eslestir (PIN genelde `1234` ya da `0000`).
2. ELM327'yi araca tak, **kontagi ac** (tarama icin motor calismasa da olur).
3. Uygulamada: **Cihaz sec > Baglan**
4. **Tam tarama**: 3-6 dk surer. Desteklenen tum standart veriler, arac kimligi, ariza kodlari, donmus kare ve PSA'ya ozel KWP okuma taramasi (`21 00..FF`, `1A`, `18`). Sonuc: `rapor_*.txt`
5. **Kaydi baslat**: Surus boyunca desteklenen tum PID'leri `surus_*.csv`'ye yazar. Tam taramadan sonra "PSA verilerini de oku" kutusunu isaretlersen bulunan PSA tanimlayicilarini da ham olarak kaydeder (kayit yavaslar).
6. **Dosyalari paylas**: Dosyalari sec, paylas menusunden Claude'u sec.

## PSA'ya ozel veriler (Siemens SID803)

Uygulama SID803 motor beyninin 179 parametresini isimleri, birimleri ve formulleriyle okur: enjektor debi duzeltmeleri, istenen/olculen turbo basinci, istenen/olculen rail basinci, istenen/olculen hava debisi, FAP is yuku ve fark basinci, katki miktari, klima basinci, fan, termostat bypass vb. Ariza kodlari (`17 FF 00`) SID803'e ozel aciklamalariyla cozulur.

Tanimlar [prototux/PSA-RE](https://github.com/prototux/PSA-RE) projesinden (Apache License 2.0, `diag/AEE2004.full/CMM/HDI_SID803`) uretilmistir: `Sid803Data.java`.

## Olusan dosyalar

| Dosya | Icerik |
|---|---|
| `rapor_*.txt` | Tam tarama sonucu |
| `surus_*.csv` | Surus kaydi |
| `iletisim_*.txt` | ELM327 ile giden/gelen her komut (hata ayiklama ve tersine muhendislik icin) |

## Iyi bir kayit icin

- Motor soguk: rolantide 2-3 dk
- Isindiktan sonra: 3. viteste dusuk devirden tam gaza birkac cekis
- Sabit hizda birkac dakika

## Konsol

Elle komut gondermek icin (ornek: `ATRV`, `0105`, `ATSH8110F1`, `10C0`, `21A0`). Engelli servisler: `04`, `14` (kod silme), `11` (reset), `27` (guvenlik), `2E`, `2F`, `30`, `31`, `34`-`37`, `3B`, `3D` (yazma/kontrol), `1002` (programlama), `ATPP`.


## Aktüatör testi (tek istisna)

Uygulama sadece okuma yapar; tek istisna "Turbo vakum valfi testi" düğmesidir. Bu düğme onay alındıktan sonra, araç dururken ve motor kapalıyken ya da rölantideyken, motor beynine `30 70 07` (turbo basınç valfi, kısa süreli ayar) gönderir, 15 sn boyunca turbo verilerini kaydeder ve her durumda `30 70 00` ile kontrolü beyne geri verir. Sonuçlar `turbo_testi_*.csv` dosyasına yazılır. Konsoldan `30` ile başlayan komutlar hâlâ engellidir.

## Telefon sensörleri (build-20)
"Kayda telefon sensörlerini ekle" işaretliyse sürüş CSV'sinin sonuna şu kolonlar eklenir:
`gps_enlem, gps_boylam, gps_hiz_kmh, gps_rakim_m, gps_yon_derece, gps_dogruluk_m, gps_yas_sn` (GPS, konum izni gerekir),
`ivme_x, ivme_y, ivme_z, ivme_ort_ms2, ivme_max_ms2` (iki satır arasındaki ortalama, yerçekimi çıkarılmış ivme; telefonun eksenleri),
`telefon_basinc_hpa` (telefonda barometre varsa). İzin verilmezse GPS kolonları boş kalır, kayıt yine çalışır.

## Rehberli senaryolar (build-20)
"Rehberli senaryo seç" ile senaryolar.md'deki S1–S8, S11, S13 adım adım ekranda gösterilir. Bağlan / tarama / kayıt
adımlarında tek düğme ilgili işi yapar. Açıklama penceresine senaryo adı (ör. "S8 3 vites tam gaz") hazır yazılır.

## K-line adres taraması (build-24)
"K-line adres taraması" düğmesi soketin K-line hattında (pin 7) motor beyni dışında cevap veren beyin arar. 15 adres sırayla denenir (0x10-0x13, 0x17-0x19, 0x28-0x2A, 0x40, 0x58, 0x60, 0xA4, 0xD0). Her adrese sadece hızlı başlatma ve okuma servisleri gider: `10 C0`, `10 81`, `21 80`, `1A 80`, `17 FF 00`. Sonuç `adresler_*.txt` dosyasına yazılır. Yaklaşık 3 dakika sürer. Kontak açık, motor kapalı yapılması önerilir.

## CAN testi (build-26)
"CAN testi" düğmesi adaptörün CAN pinlerinde (6/14) ne varsa onu dener. Önce 500 ve 250 kbit/s'de 6'şar saniye sadece dinler (`ATMA`), sonra PSA-RE'deki CAN kimlikleriyle 9 beyne okuma isteği gönderir (motor 6A8/688, BSI 752/652, ABS 6AD/68D, şanzıman 6A9/689, hava yastığı 744/644, klima 76D/66D, ekran 765/665, park sensörü 75D/65D, direksiyon pompası 6B5/695). Gönderilenler: `10 C0`, `81`, `21 80`, `17 FF 00`, motor için `21 C0`. Sonuç `can_testi_*.txt` dosyasına yazılır. Aracın 3/8 pinlerindeki DIAG CAN için pin değiştiren kabloyla kullanılır (araç 3 → adaptör 6, araç 8 → adaptör 14).

## İşaret düğmesi ve ses kaydı (build-28)
Kayıt sırasında "İŞARET KOY" düğmesi CSV'deki `isaret` kolonuna sıra numarası yazar. "Motor sesini de kaydet" işaretliyse kayıtla birlikte `surus_…_ses.m4a` dosyası tutulur; `ses_kaydi_sn` kolonu her satırın ses dosyasındaki saniyesini verir. S17 rehberli senaryosu sabah soğuk marş ve tiz ses testi için.

## Otomatik şanzıman (ZF, K-line 0xA4) (build-33)
- Tam taramanın sonunda şanzıman bölümü: oturum, arıza kodları (adlarıyla), 80/82/A0/C0/C1/C2/FE blokları ve 21 00..FF taraması. Tanımlar PSA-RE `BVA_ZF`'den `araclar/zf_uret.py` ile üretilen `ZfData.java`'da.
- Sürüş kaydı: motor oturumu açıkken şanzıman da okunmaya çalışılır (önce doğrudan, olmazsa 81 + 10 C0). Başarırsa `SANZ_C0_…` (motor/giriş/çıkış devri, tork, pedal, yağ sıcaklığı), `SANZ_C2_…` (vites kolu, program, kickdown, kilitler, valfler) ve 5 satırda bir `SANZ_C1_…` (basınç regülatörü akımları) kolonları eklenir. 6 satır üst üste cevap yoksa şanzıman okuması o kayıtta durur, motor kaydı sürer. Şanzımana komut gönderilmez.

## Şanzıman kaydı modu (build-35)

- Yeni düğme: **Sanziman kaydi baslat (sadece 0xA4, sadece okuma)**. Motor okunmaz; uygulama sadece ZF şanzıman beyniyle (K-line 0xA4) kendi hızlı başlatmasıyla bağlanır. Sebep: motor oturumu açıkken şanzıman cevap vermiyor (18.12 S17 kaydı).
- Dosya: `sanziman_*.csv` (+ `_ses.m4a`). Her satırda C0 (motor / giriş / çıkış devri, tork, pedal, yağ sıcaklığı) ve C2 (kol, program, kickdown, +/−, kilitler, MV1/MV2); 3 satırda bir C1 (regülatör 3-6 akımları).
- Hesaplanan kolonlar: `SANZ_KONVERTOR_KAYMASI_rpm` (motor − giriş), `SANZ_GIRIS_CIKIS_ORANI` (giriş ÷ çıkış → hangi vites), `SANZ_KOL` (P/R/N/D).
- Belgelenmemiş baytlar için ham hex: C0 ve C2 her satır, CA 10 satırda bir, 8A 30 satırda bir.
- Telefon sensörleri, ses kaydı, İŞARET KOY ve rehber adımı işaretleri aynen çalışır. 4 satır cevap gelmezse şanzıman bağlantısı yeniden kurulur.
- Şanzımana sadece okuma istekleri (10C0, 21xx) gider; aktüatör testi yoktur.
- Yeni rehber: **S18 Sabah soğuk marş: SANZIMAN kaydı + tiz ses** (S17'ye ek olarak D'de 15 sn bekleme adımı var).
- Kayıttan sonra yapılan ilk tarama/kayıt adaptörü otomatik olarak sıfırlar ve motora döner.

## Yeni arayüz (build-36)

İşlevler değişmedi; sadece görünüm:
- Sabit üst şerit: başlık, durum satırı ve renkli durum etiketi (BAĞLI DEĞİL / BAĞLI / KAYIT / ŞANZIMAN KAYDI).
- Kartlar: Bağlantı, Kayıt (büyük başlat/durdur düğmesi + seçenekler), Canlı veri, Tarama, Dosyalar, Gelişmiş (kapalı başlar: adres taraması, CAN testi, turbo testi, konsol, iletişim kaydı).
- İŞARET KOY yalnızca kayıt sırasında ekranın altında sabit ve büyük.
- Rehber paneli vurgulu kart, "Adım x/y" ilerlemesi.
- Koyu tema, Türkçe karakterli ekran metinleri. Dosya adları ve CSV kolonları aynı.

## Tasarım iyileştirmesi (build-37)

impeccable tasarım rehberiyle (Operate modu, Android) yapılan inceltme. İşlevler, buton eylemleri, dosya adları, CSV kolonları ve güvenlik engelleri aynı.

- Kontrast: butonlardaki yazılar artık en az 4,5:1 (yeşil, kırmızı ve mavi koyulaştırıldı; amber butonlarda koyu yazı).
- Buton hiyerarşisi: her kartta tek dolu birincil buton; ikincil eylemler tonlu, yardımcı/uyarı eylemleri çerçeveli (turbo testi amber çerçeveli).
- Dokunma geri bildirimi: tüm butonlarda dalga (ripple) efekti; daha önce basınca hiçbir şey olmuyordu.
- Simgeler: ▸ ▾ ● ■ karakterleri kaldırıldı; durum etiketinde çizilmiş nokta, Gelişmiş bölümünde çizilmiş ok.
- Erişilebilirlik: Gelişmiş başlığı, onay kutuları ve konsol en az 48 dp; durum satırı ve etiketi ekran okuyucuya otomatik söyleniyor; kart başlıkları başlık olarak işaretli.
- Düzen: tek tip ve boşluk ölçeği; tablette ve yatay ekranda içerik 640 dp genişlikte ortalanıyor; klavye açılınca ekran yeniden boyutlanıyor; gezinme çubuğu koyu.
