package com.obdkayit.app;

/**
 * Rehberli senaryolar (senaryolar.md ile ayni numaralar). Her adim bir talimat ve istege bagli bir eylem:
 * BAGLAN, TARAMA, KAYIT_BASLAT, KAYIT_DURDUR. Eylemsiz adimlar "Yaptim, devam" ile gecilir.
 */
final class Guide {

    enum Act { NONE, CONNECT, SCAN, LOG_START, LOG_STOP, GEAR_LOG_START }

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
                    s("Arac gece boyunca beklemis olmali. 'Telefon sensorleri' ve 'motor sesini de kaydet' kutularini isaretle. Telefonu torpidonun ustune ya da tutucuya koy, kayit boyunca yerini degistirme. Kayit basladiktan sonra bu dugmeye her basisin kayitta otomatik isaretlenir; ayrica ISARET KOY'a basman gerekmez."),
                    s("Yakit pompasi icin her zamanki gibi elcikle hava bas. Kac kez bastigini aklinda tut."),
                    s("Kontagi ac, motoru CALISTIRMA. Gosterge isiklari yansin."),
                    CONNECT,
                    s("Kaydi baslat ve 10 saniye hicbir seye dokunma.", Act.LOG_START),
                    s("Simdi mars bas. Motor calisinca bu dugmeye bas."),
                    s("Rolantide 30 sn bekle, sesi dinle. Sonra bu dugmeye bas."),
                    s("VITES KOLU TESTI: once bu dugmeye bas. Sonra frene basili tut ve kolu sirayla P > R > N > D'ye al, her konumda 5 sn bekle, sonra P'ye don. Ses hangi konumda degisiyor dinle."),
                    s("DEVIR TESTI: once bu dugmeye bas, sonra kol P'deyken devri yavasca 2000'e cikar, 5 sn tut, birak."),
                    s("DIREKSIYON TESTI: once bu dugmeye bas, sonra kol P'deyken direksiyonu bir saga bir sola sonuna kadar cevir."),
                    s("SURUS: bu dugmeye basip yola cik. Surerken telefona dokunma; sesin ne zaman degisip kesildigini ses kaydindan ben cikaracagim. Isteyen icin ISARET KOY yine calisir."),
                    s("Vardiginda guvenli bir yerde dur ve kaydi durdur.", Act.LOG_STOP),
                    s("Aciklamaya yaz: kac kez elcik bastin, mars kac denemede tuttu, testlerde sesin degisip degismedigi (or. D'de artti, devirle incelesti).")),

            new Scenario("S18 Sabah soguk mars: SANZIMAN kaydi + tiz ses", "S18 sanziman kaydi soguk mars tiz ses",
                    s("Bu senaryoda sadece sanziman beyni okunur (yag sicakligi, devirler, konvertor kaymasi, kol). Motor verisi bu kayitta olmaz. 'Telefon sensorleri' ve 'motor sesini de kaydet' kutularini isaretle. Telefonu orta konsola, vites koluna yakin koy ve kayit boyunca yerini degistirme. Bu dugmeye her basisin kayitta otomatik isaretlenir."),
                    s("Yakit pompasi icin her zamanki gibi elcikle hava bas."),
                    s("Kontagi ac, motoru CALISTIRMA. Gosterge isiklari yansin."),
                    CONNECT,
                    s("Sanziman kaydini baslat. Baglanti ~10 sn surer; ekranda 'Yag: .. C' gorununce 10 saniye dokunma.", Act.GEAR_LOG_START),
                    s("Simdi mars bas. Motor calisinca bu dugmeye bas."),
                    s("Rolantide (kol P) 30 sn bekle, sesi dinle. Sonra bu dugmeye bas."),
                    s("VITES KOLU TESTI: once bu dugmeye bas. Sonra frene basili tut ve kolu sirayla P > R > N > D'ye al, her konumda 5 sn bekle, sonra P'ye don."),
                    s("D'DE BEKLEME: once bu dugmeye bas. Frene basili tutarak kol D'de 15 sn bekle (konvertor kaymasi en yuksek burada). Sonra P'ye al."),
                    s("DEVIR TESTI: once bu dugmeye bas, sonra kol P'deyken devri yavasca 2000'e cikar, 5 sn tut, birak."),
                    s("SURUS: bu dugmeye basip yola cik. Sesi duydugun ve kesildigini fark ettigin anlarda ISARET KOY'a bas (guvenliyse)."),
                    s("Vardiginda guvenli bir yerde dur ve kaydi durdur.", Act.LOG_STOP),
                    s("Aciklamaya yaz: kac kez elcik bastin, ses var miydi, ne zaman kesildi, hangi testte degisti.")),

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
