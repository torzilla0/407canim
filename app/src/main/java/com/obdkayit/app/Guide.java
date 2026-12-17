package com.obdkayit.app;

/**
 * Rehberli senaryolar (senaryolar.md ile ayni numaralar). Her adim bir talimat ve istege bagli bir eylem:
 * BAGLAN, TARAMA, KAYIT_BASLAT, KAYIT_DURDUR. Eylemsiz adimlar "Yaptim, devam" ile gecilir.
 */
final class Guide {

    enum Act { NONE, CONNECT, SCAN, LOG_START, LOG_STOP }

    static final class Step {
        final String text;
        final Act act;
        Step(String text, Act act) { this.text = text; this.act = act; }
    }

    static final class Scenario {
        final String title;
        final String tag;      // aciklama penceresine otomatik yazilan metin
        final Step[] steps;
        Scenario(String title, String tag, Step... steps) { this.title = title; this.tag = tag; this.steps = steps; }
    }

    private static Step s(String t) { return new Step(t, Act.NONE); }
    private static Step s(String t, Act a) { return new Step(t, a); }

    private static final Step CONNECT = s("Adaptor takili, kontak acik olsun. Cihaz secmediysen once yukaridaki 'Cihaz sec' dugmesini kullan, sonra buradan baglan.", Act.CONNECT);

    static final Scenario[] ALL = {
            new Scenario("S1 Soguk kontak (motor kapali)", "S1 soguk kontak",
                    s("Arac en az 6 saat beklemis olmali (tercihen sabah). Motoru CALISTIRMA. Anahtari sadece kontak konumuna getir, gosterge isiklari yansin."),
                    CONNECT,
                    s("Tam taramayi baslat. 2-3 dakika surer; bu sirada motoru calistirma, kontagi kapatma.", Act.SCAN),
                    s("S1 bitti. Simdi soguk marsi kaydetmek icin S2'yi baslatabilirsin (motoru hala calistirma).")),

            new Scenario("S2 Soguk mars ve isinma", "S2 soguk mars isinma",
                    s("Motor kapali, kontak acik. Arac park halinde, el freni cekili, vites bosta."),
                    CONNECT,
                    s("Kaydi baslat. Ekranda degerlerin geldigini gor (devir 0 gorunecek).", Act.LOG_START),
                    s("Simdi motoru calistir. Gaza dokunma."),
                    s("Motoru 10-15 dakika rolantide beklet. Su 80 C'yi gecince ya da fan donunce kaydi durdur.", Act.LOG_STOP)),

            new Scenario("S17 Sabah soguk mars + tiz ses testi", "S17 soguk mars tiz ses",
                    s("Arac gece boyunca beklemis olmali. 'Kayda telefon sensorlerini ekle' ve 'motor sesini de kaydet' kutularini isaretle. Telefonu torpidonun ustune ya da tutucuya koy, kayit boyunca yerini degistirme."),
                    s("Yakit pompasi icin her zamanki gibi elcikle hava bas. Kac kez bastigini aciklamaya yazarsin."),
                    s("Kontagi ac, motoru CALISTIRMA. Gosterge isiklari yansin."),
                    CONNECT,
                    s("Kaydi baslat. 10 saniye hicbir seye dokunma.", Act.LOG_START),
                    s("Simdi mars bas. Motor calisinca ISARET KOY'a bas. Calismazsa birakip tekrar dene, her denemede ISARET KOY'a bas."),
                    s("Tiz sesi duydugun an ISARET KOY'a bas. Sonra 30 sn rolantide bekle."),
                    s("Vites bosta, debriyaja bas ve 5 sn tut, birak. Basarken ve birakirken birer kez ISARET KOY'a bas. Ses degisiyor mu dikkat et."),
                    s("Vites bosta, gaza yavasca basip devri 2000'de 5 sn tut, birak. Baslarken ISARET KOY'a bas. Ses devirle degisiyor mu?"),
                    s("Direksiyonu sonuna kadar bir saga bir sola cevir. Baslarken ISARET KOY'a bas. Ses degisiyor mu?"),
                    s("Simdi normal sur (ilk 10-15 dk). Ses degistigini fark ettigin her an (vites atarken, gaza basinca, ses kesilince) guvenli bir anda ISARET KOY'a bas. Telefonla ugrasma; isaretleri unutursan sorun degil."),
                    s("Ses tamamen kesildiginde ISARET KOY'a bas. Bitince guvenli bir yerde dur ve kaydi durdur.", Act.LOG_STOP),
                    s("Aciklamaya yaz: kac kez elcik bastin, mars kac denemede tuttu, isaretler sirasiyla neydi (ornek: 1 mars, 2 ses basladi, 3 debriyaj bas...).")),

            new Scenario("S3 Sicak rolanti taramasi", "S3 sicak rolanti",
                    s("Motor sicak olmali (su 80 C ustu, ornegin bir surusten hemen sonra). Arac park halinde, motor rolantide."),
                    CONNECT,
                    s("Tam taramayi baslat. Bu sirada gaza dokunma.", Act.SCAN),
                    s("S3 bitti. Bu taramayi haftada bir tekrarlarsan degisimi izleyebiliriz.")),

            new Scenario("S4 Sicak rolanti, yukler", "S4 rolanti yukler",
                    s("Motor sicak, rolantide, arac park halinde, el freni cekili."),
                    CONNECT,
                    s("Kaydi baslat.", Act.LOG_START),
                    s("1 dakika hicbir seye dokunma."),
                    s("Klimayi ac, 1 dakika bekle, sonra kapat."),
                    s("Farlari, arka cam rezistansini ve kalorifer fanini en yuksekte ac. 1 dakika bekle, hepsini kapat."),
                    s("Direksiyonu sonuna kadar cevir, 5 saniye tut, birak. Sonra 1 dakika bekle."),
                    s("Kaydi durdur.", Act.LOG_STOP)),

            new Scenario("S5 Pedal ve anahtar testi", "S5 pedal testi",
                    s("Motor KAPALI, kontak acik."),
                    CONNECT,
                    s("Kaydi baslat.", Act.LOG_START),
                    s("10 saniye hicbir seye dokunma."),
                    s("Gaz pedalina 5 saniyede yavasca sonuna kadar bas, en sonda sert noktayi gecip tabana bas, 3 saniye tut, yavasca birak. 3 kez tekrarla."),
                    s("Debriyaja 3 kez, frene 3 kez bas."),
                    s("Kaydi durdur.", Act.LOG_STOP)),

            new Scenario("S6 Bosta devir basamaklari", "S6 bosta devir",
                    s("Motor SICAK olmali. Arac park halinde, el freni cekili, vites bosta."),
                    CONNECT,
                    s("Kaydi baslat.", Act.LOG_START),
                    s("Devri sirayla 1500, 2000, 2500 ve 3000'de 10'ar saniye tut."),
                    s("Rolantiden 3000 devire hizlica basip birak. 3 kez tekrarla."),
                    s("Kaydi durdur.", Act.LOG_STOP)),

            new Scenario("S7 Sabit hiz seyir", "S7 sabit hiz",
                    s("Motor sicak. Telefonu tutucuya tak. Kaydi park halindeyken baslatacagiz."),
                    CONNECT,
                    s("Kaydi baslat.", Act.LOG_START),
                    s("Simdi sur: 50 km/h (3. vites), 90 km/h (5. vites) ve uygunsa 110 km/h hizlarda 1'er dakika sabit git. Surerken telefona dokunma; bitince guvenli bir yerde dur, sonra bu dugmeye bas."),
                    s("Kaydi durdur.", Act.LOG_STOP)),

            new Scenario("S8 Tam yuk hizlanma (turbo)", "S8 3 vites tam gaz",
                    s("Motor sicak olmali (su 80 C ustu). Yasal, guvenli, bos ve duz bir yol bul. Telefonu tutucuya tak."),
                    CONNECT,
                    s("Park halindeyken kaydi baslat.", Act.LOG_START),
                    s("Simdi sur: 3. viteste yaklasik 1300 devirden 4000 devire tam gaz, 2-3 kez; arada 30 saniye normal sur. Surerken telefona dokunma; bitince guvenli bir yerde dur, sonra bu dugmeye bas."),
                    s("Kaydi durdur.", Act.LOG_STOP),
                    s("Motor sicakken bir de tam tarama yapalim (S3). Motor rolantide kalsin.", Act.SCAN)),

            new Scenario("S11 Motor freni", "S11 motor freni",
                    s("Motor sicak, bos bir yol. Telefonu tutucuya tak."),
                    CONNECT,
                    s("Park halindeyken kaydi baslat.", Act.LOG_START),
                    s("Simdi sur: 4. viteste 100 km/h'den 40 km/h'ye gaza basmadan yavasla, 2 kez. Bitince guvenli bir yerde dur, sonra bu dugmeye bas."),
                    s("Kaydi durdur.", Act.LOG_STOP)),

            new Scenario("S13 Sicak mars", "S13 sicak mars",
                    s("Bir surusten hemen sonra: motoru durdur ve 5 dakika bekle. Kontagi acik birak."),
                    CONNECT,
                    s("Kaydi baslat.", Act.LOG_START),
                    s("Motoru calistir ve 1 dakika rolantide beklet."),
                    s("Kaydi durdur.", Act.LOG_STOP)),
    };

    private Guide() { }
}
