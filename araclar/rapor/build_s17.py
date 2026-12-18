exec(open('/home/claude/rapor/hdr.py').read())
D='fig2'
def fig(n,w=1.0,cap=None):
    im=PI.open(f'{D}/{n}.png'); ww=W*w; h=ww*im.height/im.width
    out=[Image(f'{D}/{n}.png',width=ww,height=h,hAlign='LEFT')]
    if cap: out.append(P(cap,CAP))
    return KeepTogether(out)
MONO=st('mono',fontName='Courier',fontSize=8,leading=10)
def code(t): return KeepTogether([P(t.replace('\n','<br/>'),MONO)])
def tagrows(rows):
    t=Table([[tag(k),P(x,TB)] for k,x in rows],colWidths=[2.4*cm,W-2.4*cm])
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LINEBELOW',(0,0),(-1,-1),0.4,LINE),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    return t
def h2(t,first): return [P(t,H2)]+([first] if first is not None else [])

def footer(c,d):
    c.saveState(); c.setFont('C',8.5); c.setFillColor(TXT2)
    c.drawString(1.8*cm,1.1*cm,'Peugeot 407 2.0 HDi: 18 Aralık 2026 soğuk tarama ve S17 sürüşü')
    c.drawRightString(A4[0]-1.8*cm,1.1*cm,f'Sayfa {d.page}'); c.restoreState()
OUT='/home/claude/rapor/Peugeot_407_soguk_tarama_ve_S17_2026-12-18.pdf'
doc=BaseDocTemplate(OUT,pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,
    title='Peugeot 407 2.0 HDi: soğuk tam tarama ve S17 soğuk marş sürüşü',author='Erdem Ömer Bender (veri), Claude (analiz)')
doc.addPageTemplates([PageTemplate(frames=[Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='f')],onPage=footer)])
s=[]
A=s.append

# ---------- Kapak / özet
A(P('Soğuk tam tarama ve S17 soğuk marş sürüşü',H1))
A(P('18 Aralık 2026, 11:45-12:25. Adres taraması, CAN testi, şanzıman dahil tam tarama (su 1 °C) ve 21,8 dakikalık ses kayıtlı sürüş. Veriler OBDKayit build-33 ile motor beyninden (Siemens SID803, K-line 0x10) ve otomatik şanzıman beyninden (ZF, K-line 0xA4) okundu.',SM))
A(Spacer(1,10))
A(tiles([('1 °C','marş öncesi su ve<br/>yakıt sıcaklığı'),('~2 sn','marşa basıştan<br/>çalışmaya'),('11','cevap veren şanzıman<br/>bloğu (0xA4)'),('895 / 2150','mbar: tam gazda ölçülen /<br/>istenen turbo basıncı')]))
A(P('Yönetici özeti',H2))
A(P('Bu oturumun en önemli yeniliği şanzıman beyninin bulunması. Araç ZF otomatik şanzımanlı ve beyni K-line üzerinden 0xA4 adresinde cevap veriyor. Tam taramada kimlik, kodlama, canlı veri, yazılım geçmişi ve arıza kodları okundu. Sürüş kaydında ise şanzıman okunamadı, çünkü motor oturumu açıkken şanzıman beyni kendi başlatması olmadan cevap vermiyor. Motor tarafında soğuk marş sorunsuz, ısınma normal; turbo ise üçüncü kayıtta da hiç basınç üretmiyor.',B))
A(tagrows([
 ('onemli','<b>Turbo basınç üretmiyor (3. kez doğrulandı).</b> Tam gazda istenen ~2150 mbar, ölçülen 875-980 mbar (atmosfer 895-916). Beyin turbo solenoidini %99 sürüyor; yani komut var, basınç yok.'),
 ('izle','<b>Şanzımanda 3 kayıtlı kod</b> (durum 12): P1828 marş engeli sinyali, P1706 sıralı vites (+/-) sensörü, P1768 vites kilidi çıkışı. Üçü de vites kolu bölgesindeki devrelerle ilgili.'),
 ('izle','<b>Motorda 10 kayıtlı kod.</b> Önceki 8 koda U1118 (konfor CAN haberleşmesi) ve P1693 (uzaktan uyandırma) eklendi. Kodlar hiç silinmediği için bir kısmı eski olabilir.'),
 ('normal','<b>Soğuk marş iyi.</b> 3 elcik pompalamasıyla motor 1 °C\'de ~2 sn\'de çalıştı. Akü 10,1 V\'a indi, sonra 14,4 V şarj. Ray basıncı istenen değeri takip ediyor.'),
 ('normal','<b>Isınma normal.</b> 10. dakikada su 63 °C, 17. dakikada 80 °C. Rölanti 896 → 768 rpm.'),
 ('bilgi','<b>C7 b15 çözüldü sayılır:</b> soğukta 182 sn, sıcakta 62 sn açık kalıyor. Kızdırma bujilerinin marş sonrası ısıtması (ard ısıtma) en güçlü aday.'),
 ('bilgi','<b>Tiz ses mikrofonda belirgin çıkmadı.</b> İlk 10 dakikada olup sonra kaybolan sürekli bir ton bulunamadı. Tek zayıf aday ~810 Hz, ilk 5 dakikada.'),
]))
A(Spacer(1,6))
A(P('Bu rapor ölçüm verisinin yorumudur, usta teşhisi yerine geçmez. "Muhtemel" ya da "aday" diye yazılan her yorum aracı görmeden yapılmış bir tahmindir.',SM))

# ---------- 1 Oturumlar
A(PageBreak())
A(P('1. Oturumlar',H2))
A(table([['Saat','Oturum','Durum','Sonuç'],
 ['11:45','K-line adres taraması (15 adres)','Kontak açık, motor kapalı, akü 12,0 V','Sadece 0x10 (motor) ve 0xA4 (şanzıman) cevap verdi'],
 ['11:47','CAN testi (6/14 pinleri, 500k ve 250k)','Kontak açık','Hiç mesaj yok; 9 beynin hiçbiri CAN\'dan cevap vermedi'],
 ['11:57','Tam tarama "soğuk kontak şanzımanla beraber"','Su 1 °C, yakıt 1 °C','Motor 19 blok, şanzıman 11 blok, 10 + 3 arıza kodu'],
 ['12:03','S17 rehberli kayıt "soğuk marş tiz ses 3 kez elcik"','Su 1 → 82 °C','1095 satır, 21,8 dk, 13,9 km; ses kaydı 21,8 dk'],
 ],[1.3*cm,5.2*cm,4.2*cm,W-10.7*cm]))
A(P('Adres taraması',H3))
A(P('Uygulama her adres için ayrı K-line hızlı başlatma yaptı (ATPC, 6 sn bekleme, ATSP5, ATSH81xxF1, ATFI) ve cevap verirse 10C0, 1081, 2180, 1A80, 17FF00 sordu. Denenen adresler: 10, 11, 12, 13, 17, 18, 19, 28, 29, 2A, 40, 58, 60, A4, D0. 0x10 ve 0xA4 dışındaki adreslerin hepsi "BUS INIT: ERROR" verdi. Yani bu araçta K-line hattında sadece motor ve şanzıman beyni var; ABS, airbag, BSI ve diğerleri CAN üzerinden erişiliyor.',B))
A(table([['Adres','Beyin','2180 kimlik','Not'],
 ['0x10','Motor (Siemens SID803)','Parça 9655041480, tedarikçi 04 = Siemens','10C0 → 50C0'],
 ['0xA4','Otomatik şanzıman (ZF)','Parça 9643926680, tedarikçi 07 = Z.F., ek ref. 9648339980','10C0 → 50; 1081 ve 1A80 → 7F 12 (desteklenmiyor)'],
 ],[1.4*cm,4*cm,6.4*cm,W-11.8*cm]))
A(P('CAN testi',H3))
A(P('OBD soketinin 6 ve 14 numaralı pinleri (standart CAN) 500 ve 250 kbit/s\'de 6\'şar saniye dinlendi, hiç mesaj görülmedi. Motor, BSI, ABS, şanzıman, airbag, klima, ekran, park sensörü ve direksiyon modülü CAN kimlikleriyle sorulduğunda hepsi "CAN ERROR" verdi. Bu araçta 6/14 pinlerinde CAN yok; PSA\'nın teşhis CAN\'ı 3 ve 8 numaralı pinlerde. Donanım konusu şimdilik askıda.',B))

# ---------- 2 Motor tam tarama
A(P('2. Tam tarama: motor beyni (su 1 °C, kontak açık)',H2))
A(P('Standart OBD',H3))
A(table([['PID','Değer','Yorum'],
 ['05 su sıcaklığı','1 °C','PSA bloğuyla aynı. Gece boyunca tam soğumuş motor.'],
 ['0B emme basıncı','90 kPa','Atmosfer basıncı (PSA bloğunda 894,6 mbar). Motor kapalıyken doğru.'],
 ['0F emme havası','4 °C','Dış hava.'],
 ['10 MAF','0,19 g/s','Motor kapalı; sıfıra yakın, sensör sinyal veriyor.'],
 ['23 ray basıncı','420 kPa (4,2 bar)','Motor kapalıyken kalan basınç; marş için pompalama gerekiyor.'],
 ['09 04 kalibrasyon kimliği','"9655770099"','Motor parça numarasından (9655041480) farklı bir kalibrasyon numarası.'],
 ],[3.6*cm,3.4*cm,W-7*cm]))
A(P('Arıza kodları (17 FF 00)',H3))
A(table([['Kod','Anlamı (PSA-RE)','Durum','Değişim'],
 ['P0299','Turbo basınç sinyali (yetersiz basınç)','28','Önceki taramalarda da var'],
 ['P2562','Turbo konum kopya sinyali','28','Önceki taramalarda da var'],
 ['P0102','Hava akış ölçeri sinyali','13','Önceki taramalarda da var'],
 ['P0113','Emme havası sıcaklığı (hava akış ölçeri içinde)','13','Önceki taramalarda da var'],
 ['P1351','Ön/son ısıtma (kızdırma) rölesi devresi','28','Önceki taramalarda da var'],
 ['P1598','Soğutma devresi by-pass elektrovalfi','28','Önceki taramalarda da var'],
 ['P1614 / P1644','Hız sınırlayıcı sert nokta anahtarı','28','Önceki taramalarda da var'],
 ['<b>U1118</b>','Konfor CAN haberleşmesi','28','<b>Yeni</b>'],
 ['<b>P1693</b>','Beynin uzaktan uyandırılması','28','<b>Yeni</b>'],
 ],[2.3*cm,6.5*cm,1.4*cm,W-10.2*cm]))
A(P('Yeni iki kod haberleşme ve uyandırmayla ilgili. Bu tarama öncesi uygulama kontak açıkken uzun süre tarama ve CAN testi yaptı; CAN testi sırasında adaptör beyinlere CAN üzerinden istek gönderdi. Kodlar o sırada oluşmuş olabilir. Bir sonraki taramada kayıtlı kalıp kalmadıklarına bakılacak. Dondurulmuş kare P1351 içindir: su 29 °C, motor dururken, emme basıncı 90 kPa.',B))
A(P('Soğuk durumda PSA blokları',H3))
A(table([['Değer','Okunan','Anlamı'],
 ['Akü / kontak +','12,09 V / 11,19 V','Gece bekleme sonrası akü iyi durumda.'],
 ['Sensör beslemeleri 1 / 2','4,95 V / 4,99 V','Normal (5 V).'],
 ['Su / yakıt / MAF havası / manifold havası','1 / 1 / 4 / 2 °C','Hepsi dış hava sıcaklığında: sensörler birbiriyle tutarlı.'],
 ['Atmosfer basıncı','894,6 mbar','Ankara rakımına (~850-1000 m) uygun.'],
 ['Turbo basıncı alanı','127,85 mbar','Motor kapalıyken gerçek basınç değil; başka bir 407 SID803 raporunda da aynı. Motor çalışınca anlamlı.'],
 ['Turbo konum kopyası','%10,54','Bütün kayıtlarda aynı; donuk geri bildirim (P2562 ile uyumlu).'],
 ['EGR konum istenen / kopya','%0 / %0,35','Kapalı, geri bildirim tutarlı.'],
 ['Enjektör voltajı','73,3 V','Kontak açıkken enjektör sürücü kondansatörü dolu.'],
 ['Soğutma by-pass oranı','%3,92','Motor kapalı.'],
 ['Klima gaz basıncı','3,04 bar','Kompresör çalışmıyorken soğuk havada normal düzey.'],
 ['İmmobilizer (B0)','durum 4, APP 1','Önceki taramalarla aynı.'],
 ['FAP (CA) bloğu','is %0, mesafeler 0, ortalama 3000 km','Değerler değişmiyor; varsayılan değer gibi, güvenilmez.'],
 ],[4.6*cm,3.6*cm,W-8.2*cm]))
A(P('Yazılım geçmişi (F0 / FE)',H3))
A(P('F0 bloğu fabrika yazılımını, FE bloğu şu anki yazılımı tutuyor. Motor beyni 13.10.2004\'te 568149 yazılımıyla programlanmış, 22.11.2006\'da 636108\'e güncellenmiş (programlama sayacı 1 → 2). Bu muhtemelen bir servis güncellemesi.',B))

# ---------- 3 Şanzıman
A(PageBreak())
A(P('3. Tam tarama: şanzıman beyni (0xA4)',H2))
A(P('Bu bölüm şanzımanda neyin okunabildiğini gösteriyor. Okumalar PSA-RE projesinin BVA_ZF tanımlarıyla çözüldü. PSA-RE bu beyni sadece CAN üzerinde (istek 6A9, cevap 689) listeliyor; bu araçta aynı veri K-line 0xA4\'ten geliyor. Bağlantı: ATSP5, ATSH81A4F1, ATFI → "BUS INIT: OK", ardından 10C0 → 50. Her okuma ~0,3 sn sürüyor.',B))
A(P('Hangi şanzıman?',H3))
A(P('Beyin tedarikçisi ZF, beyin yazılımı Temmuz 2004 tarihli. Kodlamada iki solenoid valf (MV1, MV2) ve dört basınç regülatörü (3-6) var. Bu yapı ve 2005 model 407 2.0 HDi otomatikler için forumlarda geçen bilgi, şanzımanın <b>büyük ihtimalle ZF 4HP20 (4 ileri)</b> olduğunu gösteriyor. Kesin bilgi için şanzıman üstündeki ZF plakasına bakılabilir (hava kutusu sökülünce görünüyor).',B))
A(P('Cevap veren bloklar (21 00..FF taraması)',H3))
A(table([['Blok','Ham cevap','İçerik','Durum'],
 ['80','6180 9643926680 0007 9648339980 FFFFFFFF 07 01 FFFFFFFF','Kimlik','Çözüldü'],
 ['82','7F 21 12','Ek kimlik (INFTYP)','Desteklenmiyor'],
 ['8A','618A 0018 0000…00','Bilinmiyor; motorda da var (0027…)','Belgelenmemiş'],
 ['A0','61A0 00 8FFF 9FFE 00 00 BFFF DFFF 05 E8 05 020000 01','Kodlama (telekodlama)','Çözüldü'],
 ['C0','61C0 0000 0000 0000 00 CE 00 00 37','Canlı: devirler, tork, pedal, yağ sıcaklığı','Çözüldü (2 bayt hariç)'],
 ['C1','61C1 29 29 29 29','Canlı: 4 basınç regülatörü akımı','Çözüldü'],
 ['C2','61C2 00 00 00 CC 18','Canlı: vites kolu, program, düğmeler, kilitler, valfler','Çözüldü (bazı bitler hariç)'],
 ['CA','61CA 02 00 00 00 00 00 00','Bilinmiyor','Belgelenmemiş'],
 ['F0','FE ile birebir aynı','Fabrika yazılımı','Çözüldü'],
 ['F1, FF','hepsi FF','Boş','-'],
 ['FE','61FE F5FCFFFF 07 86 1B0704 050306 12 1B0704 FE 000000 01 566154','Yazılım ve tarih','Çözüldü'],
 ],[1.1*cm,6.6*cm,5.3*cm,W-13*cm]))
A(P('Kimlik (80) ve yazılım geçmişi (FE / F0)',H3))
A(table([['Alan','Değer','Anlamı'],
 ['PSA parça no','9643926680','Şanzıman beyninin PSA numarası'],
 ['Tedarikçi','7 = Z.F.','Beyni ZF üretmiş'],
 ['Ek referans','9648339980','Yazılım/donanım ek referansı'],
 ['Mesajlaşma indeksi','07','Haberleşme sürümü'],
 ['Programlama tarihi','27.07.2004 (FE bayt 7-9)','Fabrikada programlanmış; tarih iki kez yazılı'],
 ['Programlama sayısı (NB)','1','Hiç yeniden yazılmamış'],
 ['Yazılım','566154','F0 (fabrika) ile FE (şu an) aynı; güncelleme yok'],
 ],[4*cm,4.6*cm,W-8.6*cm]))
A(P('Kodlama (A0): şanzıman beyni araçla ilgili ne biliyor',H3))
A(table([['Alan','Bayt / bit','Değer','Anlamı'],
 ['Motor tipi','8-9','49151','DW10BTED4 (bu motor)'],
 ['Araç','10-11','57343','407'],
 ['Vites kilidi (shift lock)','12 bit 1','0','Var: fren basılmadan kol P\'den çıkmaz'],
 ['Anahtar kilidi (key lock)','12 bit 2','1','Yok'],
 ['ESP','12 bit 4 / 5','0 / 0','Var'],
 ['Spor/kar düğmesi','12 bit 7','0','Multiplex (CAN üzerinden)'],
 ['Son dişli oranı','13 bit 0','0','Sedan (saloon)'],
 ['Şehirde kalkış performansı','13 bit 1','0','Etkin'],
 ['Dururken kavrama bırakma','13 bit 2','0','Etkin (durunca tork konvertörü yükü azaltılır)'],
 ['CAN hızı','13 bit 4','0','500 kbit/s'],
 ['Yapılandırma yeri / imza / sayı','14 / 15-17 / 18','5 / 131072 / 1','Kodlamayı yapan aracın izi; motor beyniyle aynı imza'],
 ['MPO, opsiyon maskesi','2-3 / 4-5','36863 / 40958','PSA-RE\'de anlamı yok'],
 ],[4.6*cm,2.2*cm,2.2*cm,W-9*cm]))
A(P('Motor beyninin kodlamasında da otomatik şanzıman bağlantısı (CONNECTION_AUTOMATIC_GEARBOX = 2) var; iki beyin birbiriyle tutarlı. Tek uyumsuzluk ESP: şanzıman "var" diyor, motor beyninin ESP opsiyon alanı 0. Bu alanların kodlaması farklı olabilir; arıza belirtisi değil.',B))

A(P('Canlı veri blokları: sürüşte okunabilecekler',H3))
A(P('Şanzıman modunda kaydedilecek veriler bunlar. "Kontakta" sütunu motor kapalı, kol P iken okunan değer.',B))
A(table([['Blok','Parametre','Bayt','Ölçek','Kontakta','Sürüşte ne söyler'],
 ['C0','Motor devri','1-2','×0,125 rpm','0','Şanzımanın gördüğü motor devri'],
 ['C0','Şanzıman giriş devri','3-4','×0,125 rpm','0','Tork konvertörü çıkışı. Motor devri − giriş = konvertör kayması'],
 ['C0','Şanzıman çıkış devri','5-6','×0,125 rpm','0','Tekerlek tarafı. Giriş ÷ çıkış = dişli oranı → hangi viteste'],
 ['C0','Motor torku','7','−100 N·m','−100','Motor beyninden gelen tork bilgisi'],
 ['C0','?','8-9','-','CE 00','Belgelenmemiş; sürüşte değişip değişmediğine bakılacak'],
 ['C0','Pedal','10','×0,5 %','0','Gaz pedalı'],
 ['C0','Yağ sıcaklığı','11','−55 °C','0 °C','ATF sıcaklığı; tiz ses için en önemli değer'],
 ['C1','Regülatör 3, 4, 5, 6','1-4','×3,6 mA','147,6 mA','Basınç regülatörlerine giden akım; vites geçişlerinde değişir'],
 ['C2','Vites kolu','1','enum','P','P / R / N / D / 1 / 2 / 3'],
 ['C2','Program','2 bit 0-1','enum','Eco','Eco / Spor / Kar / Manuel'],
 ['C2','Kickdown','4 bit 1','0/1','pasif','Pedal sonuna basıldı mı'],
 ['C2','+ / − düğmeleri','4 bit 2-3','0/1','1 / 1','Sıralı vites; boştayken 1 görünmesi ters mantık olabilir (doğrulanacak)'],
 ['C2','Vites kilidi, anahtar kilidi','5 bit 3-4','0/1','1 / 1','Kilit solenoid durumu'],
 ['C2','MV1, MV2 solenoid valfleri','5 bit 5-6','0/1','0 / 0','Vites değiştirme valfleri; hangi viteste olunduğunu da ele verir'],
 ],[1.0*cm,3.4*cm,1.6*cm,1.9*cm,1.7*cm,W-9.6*cm]))
A(P('Okunamayanlar',H3))
A(P('PSA-RE tanımlarında hat basıncı, kavrama durumları, adaptasyon değerleri, vites değiştirme sayaçları veya yağ yaşlanma bilgisi yok. Diagbox bunları muhtemelen belgelenmemiş bloklardan (8A, CA gibi) veya başka servislerden okuyor. "Kaçıncı viteste" bilgisi de doğrudan yok; giriş/çıkış devir oranından hesaplanacak. Beynin desteklediği servisler: 11, 12, 14, 17, 21, 27, 30, 34, 81, 82.',B))
A(P('Şanzıman arıza kodları',H3))
A(table([['Kod','Anlamı (PSA-RE)','Durum','Ne olabilir'],
 ['P1828','Marş engeli sinyali (start lock)','12','Şanzıman beyni sadece P/N\'de marşa izin veren sinyali veriyor. Marş sorunsuz olduğuna göre geçmişte oluşmuş ya da kesik kesik bir devre arızası olabilir.'],
 ['P1706','Tek dokunuş (sıralı +/−) sensörü','12','Vites kolunun manuel kanalındaki +/− sensörü.'],
 ['P1768','Vites kilidi (shift lock) çıkışı','12','Fren basılmadan kolun P\'den çıkmasını engelleyen solenoid devresi.'],
 ],[1.4*cm,4.4*cm,1.3*cm,W-7.1*cm]))
A(P('Üç kodun da ortak noktası vites kolu modülü ve kablo demeti. Bunlar ortak bir soket veya besleme sorununa işaret ediyor olabilir (muhtemel). Durum baytı 12, motor kodlarındaki 13 ve 28\'den farklı; PSA\'daki kesin anlamı bilinmiyor. Kodlar silinmedi.',B))
A(P('PSA-RE\'de var ama kullanmadığımız: aktüatör testleri',H3))
A(P('Şanzıman beyni için 9 aktüatör testi tanımlı: MV1 ve MV2 solenoid valfleri, 3-6 numaralı basınç regülatörleri, vites kilidi, anahtar kilidi ve gösterge paneli. Bunlar şanzımana komut gönderiyor. Güvenlik kuralımız gereği uygulamaya eklenmedi; şanzımana sadece okuma isteği gidiyor.',B))

# ---------- 4 S17
A(PageBreak())
A(P('4. S17 sürüşü: soğuk marş ve tiz ses testi',H2))
A(tiles([('21,8 dk','kayıt süresi<br/>1095 satır (0,84 satır/sn)'),('13,9 km','mesafe (beyin ve GPS<br/>aynı: 13,87 / 13,84)'),('107 km/h','en yüksek hız<br/>(devir en fazla 3104)'),('4,2 dk','duruş süresi')]))
A(Spacer(1,6))
A(P('Rehber adımları uygulamada otomatik işaretlendi. Adım zamanları kayıt başından:',B))
A(table([['Adım','Saniye','İçerik','Veride görülen'],
 ['5','0,0','Kayıt başladı (kontak açık, motor kapalı)','Su 1 °C, akü 12,09 V'],
 ['6','24,4','Marş (marşa 15,2. sn\'de basılmış)','17,5. sn\'de 1056 rpm'],
 ['7','80,0','Rölanti 30 sn','896 → 864 rpm'],
 ['8','121,2','Vites kolu P-R-N-D','Motor beyni vites=1\'i 113-125 sn arasında gördü'],
 ['9','162,3','P\'de 2000 rpm (bu adım butondan önce yapılmış: 142-160 sn)','1730-2370 rpm, 18 sn'],
 ['10','183,0','Direksiyon sağa sola','Devirde değişim yok'],
 ['11','204,8','Sürüş başladı','212. sn\'de araç hareket etti'],
 ],[1.2*cm,1.6*cm,6.6*cm,W-9.4*cm]))
A(P('Vites kolu ve 2000 rpm adımları butona basılmadan biraz önce yapılmış. Otomatik işaret, butona basılan anı gösteriyor; analizde veriye bakarak gerçek zamanları kullandım.',SM))
A(P('4.1 Marş',H3))
A(fig('mars',0.7,'Şekil 1. Marş anı. Gri bant: marş motoru dönüyor. Akü 12,09 → 10,06 V\'a düştü, 2 sn sonra 14,4 V\'a çıktı.'))
A(P('3 elcik pompalamasından sonra marşa basıldı; motor ilk saniyede 192 rpm, ikinci saniyede 1056 rpm. Yakıt pompası arızası elcikle telafi edilmiş görünüyor. Ray basıncı ilk ateşlemede istenen 470 bar\'ın üstüne çıkıp 760 bar\'ı gördü, bir saniye sonra istenen değere oturdu. Bu kısa sıçrama soğuk marşta basınç kontrolünün yetişememesi olabilir; sonrasında takip düzgün. Akünün marşta 10 V civarında kalması 1 °C için iyi bir değer.',B))
A(P('4.2 Rölanti ve ısınma',H3))
A(fig('isinma',0.66,'Şekil 2. Üstte sıcaklıklar, altta araç dururken rölanti devri. Gri bant: C7 b15 işaretinin açık kaldığı süre.'))
A(P('Rölanti soğukta 896 rpm, su 10 °C civarında 864, 17 °C\'de 832, sıcakta 768 rpm. Su 10. dakikada 63 °C, 17. dakikada 80 °C. Yakıt sıcaklığı 45-50 °C\'de dengeleniyor. Termostat by-pass valfi komutu %96 (soğuk) → %3,9 (sıcak). Emme manifoldu havası 13 °C\'yi geçmedi (dış hava soğuk, turbo basınç yapmadığı için sıkıştırma ısısı da yok).',B))
A(P('<b>C7 b15:</b> marşa basıldığı anda 1 oldu, 181,6 sn sonra su 17 °C iken 0\'a döndü. Önceki sıcak marşta (su 61 °C) 62 sn açık kalmıştı. Süre sıcaklıkla uzuyor ve 3 dakikada kesiliyor gibi. Bu, dizel motorlarda kızdırma bujilerinin marştan sonra bir süre daha çalışmasına (ard ısıtma) çok benziyor. Kayıtlı P1351 (kızdırma rölesi devresi) kodu da aynı sistemle ilgili.',B))
A(P('4.3 Vites kolu, 2000 rpm ve direksiyon adımları',H3))
A(fig('testler',0.64,'Şekil 3. Noktalı çizgiler rehber butonuna basılan anlar.'))
A(P('Motor beyninin "vites" alanı (C3) P ve N\'de 0, R ve D\'de 1 gösteriyor; hangi vites olduğunu söylemiyor. Kol D/R\'ye alınınca C7 b6 değeri 8 → 14\'e çıktı ve enjekte edilen yakıt 9 → 14 mg/strok oldu. Tork konvertörü motoru yükleyince beyin rölanti yakıtını artırıyor; b6 bu rölanti tork düzeltmesi olmalı. 97-104 sn arasında vites değişmeden b6\'nın 13 olması başka bir yükten (klima, fan, elektrik tüketicisi) olabilir. 2000 rpm\'de b6 = 0 (rölanti regülasyonu devre dışı). Direksiyon çevirmek devirde ve yakıtta fark yaratmadı.',B))
A(P('4.4 Sürüş profili',H3))
A(fig('surus',0.6,'Şekil 4. Hız, devir ve pedal. Ortalama hareket hızı 47 km/h.'))

A(P('4.5 Turbo',H3))
A(fig('turbo',0.85,'Şekil 5. İstenen ve ölçülen turbo basıncı (mutlak). Kesikli çizgi atmosfer basıncı.'))
A(fig('turbo_pedal',0.85,'Şekil 6. Pedal aralıklarına göre ortanca değerler. Sağda: beynin turbo basınç solenoidine verdiği komut.'))
A(P('Bu üçüncü kayıt da aynı tabloyu gösteriyor. Tam gazda beyin 2150 mbar istiyor ve solenoidi %99 açık sürüyor; ölçülen basınç 895 mbar civarında, yani atmosfer. En yüksek ölçülen 980 mbar (atmosferin 65-85 mbar üstü). Turbo konum geri bildirimi bütün sürüş boyunca %10,54. Hava akışı en fazla 507 mg/strok. Beyin isteyip solenoidi tam sürdüğüne göre sorun komutun kendisinde değil, komutu turboya ileten yolda (vakum hattı, solenoid valf, aktüatör diyaframı, değişken kanatlar) ya da oluşan basıncın kaçtığı yerde (intercooler hortumları). Hangisi olduğunu veri ayırt edemiyor.',B))
A(P('<b>Sıradaki adım:</b> kaput açıkken uygulamadaki "Turbo vakum valfi testi"ni çalıştırmak. Test sırasında turbonun yanındaki aktüatör çubuğu oynuyorsa vakum yolu ve aktüatör çalışıyordur; oynamıyorsa sorun vakum/solenoid/aktüatör tarafındadır.',B))
A(P('4.6 Yakıt sistemi',H3))
A(fig('ray',0.72,'Şekil 7. Ray basıncı takibi. Noktalar köşegene yakın: pompa ve regülatör istenen basıncı sağlıyor.'))
A(P('Ray basıncı farkının ortancası 7,8 bar, %95\'i 23,5 bar\'ın altında. Büyük farklar sadece ani gaz verme/kesme anlarında (en fazla +290 bar, marş anında). Yüksek basınç tarafı sağlıklı görünüyor. Düşük basınç tarafındaki pompa arızası sürüş sırasında ray basıncına yansımamış.',B))
A(fig('enj',0.75,'Şekil 8. Enjektör debi düzeltmeleri. Değerler küçük adımlarla (kademeli) değişiyor.'))
A(P('Dört silindirin düzeltmesi %95-102 aralığında. 1. silindir diğerlerinden sürekli biraz düşük (ortalama %98,5, en düşük %95,2): beyin bu enjektöre biraz daha az yakıt veriyor. Önceki kayıtlarla aynı düzen; ani bir değişim yok. Tek başına arıza işareti değil.',B))
A(P('4.7 Diğer sistemler',H3))
A(table([['Sistem','Gözlem','Değerlendirme'],
 ['Şarj','Motor çalışırken 14,35-14,58 V','Normal'],
 ['Hava akışı','Ölçülen satırların %39\'unda istenenle birebir aynı, kalanında çok yakın; rölantide 439 / 441 mg/strok','Hava akış ölçeri çalışıyor; P0102/P0113 eski kayıt olabilir'],
 ['EGR','İstenen ve konum kopyası birbirini takip ediyor (en fazla %59 / %66)','Normal'],
 ['Enjektör voltajı','58,6-74,1 V','Normal'],
 ['Soğutma fanı','Hiç çalışmadı (%0)','Su 82 °C\'yi geçmediği için beklenen'],
 ['Klima gaz basıncı','3,0-3,9 bar','Kompresör çalışmamış görünüyor'],
 ['FAP blokları','Sabit değerler','Güvenilmez (önceki raporla aynı)'],
 ],[3.2*cm,7.4*cm,W-10.6*cm]))
A(P('4.8 Telefon sensörleri',H3))
A(fig('gps',0.6,'Şekil 9. GPS rakımı ve hız karşılaştırması.'))
A(P('GPS hızı motor beyninin hızıyla neredeyse aynı (oran 1,003). Rakım 824-1038 m arasında; en alçak ve en yüksek nokta arasında 214 m fark var. GPS doğruluğu ortanca 4,9 m. İvmeölçer en fazla 17 m/s² gördü (tümsek ya da telefon hareketi). Telefonda barometre yok.',B))

A(P('4.9 Ses analizi: tiz ses',H3))
A(P('Ses kaydı (AAC, 44,1 kHz, 21,8 dk) sürüş verisiyle aynı zaman çizgisine oturtuldu. Üç yöntem kullanıldı: (1) spektrogram, (2) rölanti ve sürüş dilimlerinde ortalama spektrumda tonal tepeler ve bunların motor devrine oranı, (3) 1-20 kHz bantlarında ses seviyesinin aynı devir/hızda ilk ve son dakikalar arasında karşılaştırılması.',B))
A(fig('spek',0.7,'Şekil 10. Spektrogram. Dikey çizgiler kısa sesler (kapı, tümsek, bip). Sürüş boyunca sürekli, belirgin bir yatay tiz çizgi görünmüyor.'))
A(fig('ses',0.8,'Şekil 11. 1-2,5 kHz bant seviyesi. Seviye hıza bağlı; ilk 10 dakikada sonradan kaybolan bir fazlalık yok.'))
A(table([['Bulgu','Ayrıntı','Yorum'],
 ['47. sn\'de 3468 Hz','0,3 sn süren yüksek bip ve 10,4 kHz harmoniği','Uyarı sesi; tiz sesle ilgisi yok'],
 ['~810 Hz ton','Devirle değişmiyor (896 ve 864 rpm\'de aynı frekans); 75-330 sn arasında, su 31 °C\'yi geçince kayboluyor; zayıf','Tek aday. Devirden bağımsız olduğu için motor ya da şanzıman pompasından çok elektrik motoru (kalorifer fanı gibi) olabilir'],
 ['Motor harmonikleri','Rölantide 12, 14, 16, 18. harmonikler (182-260 Hz)','Normal yanma sesi'],
 ['Bant seviyeleri','Aynı devir aralığında erken ve geç dönem farkı 1-2 dB','Belirgin bir sıcaklık etkisi yok'],
 ],[3*cm,7*cm,W-10*cm]))
A(P('Sonuç: bu kayıtta tarif edilen tiz ses (ilk 10 dakika, vites ve gazla değişen, sonra kaybolan) mikrofonda belirgin bir iz bırakmadı. Olası nedenler: telefonun yeri (kabin içinde ses zayıflıyor), sesin o sabah daha hafif olması ya da sesin geniş bantlı olup ton gibi görünmemesi. Sesin vites geçişleri ve gazla değişmesi, şanzıman yağ pompası veya tork konvertörü için tipik; bu yüzden şanzıman yağ sıcaklığı ve devirleri kritik.',B))
A(P('4.10 Şanzıman sürüşte neden okunamadı',H3))
A(P('Uygulama motor oturumu açıkken başlığı şanzımana çevirip istek gönderdi; şanzıman hiç cevap vermedi:',B))
A(code('12:03:32.281 > ATSH81A4F1   < OK\n12:03:32.613 > 21C01        < NO DATA\n12:03:32.942 > 81           < NO DATA\n12:03:33.270 > 10C0         < NO DATA\n12:03:33.597 > 21C01        < NO DATA\n12:03:33.622 > ATSH8110F1   < OK\n12:03:33.801 > 21C01        < 61C0006BC332...   (motor normal)'))
A(Spacer(1,4))
A(P('K-line\'da her beyin kendi hızlı başlatmasını (ATFI) bekliyor. Tam taramada şanzımana ayrı başlatma yapıldığı için orada çalıştı. Sürüş sırasında her geçişte yeniden başlatma 6-7 sn sürer ve motor verisinde boşluk bırakır. Çözüm olarak uygulamaya sadece şanzımanla bağlı kalan ayrı bir kayıt modu ekleniyor (Bölüm 5).',B))

# ---------- 5 Sonuç
A(P('5. Sonuçlar ve sıradaki adımlar',H2))
A(table([['#','Ne yapılacak','Neden'],
 ['1','Yarın sabah soğuk marşta <b>Şanzıman kaydı</b> modunu kullan; sesi duyduğun anlarda İŞARET KOY','Yağ sıcaklığı, konvertör kayması ve vites oranı ile ses aynı zaman çizgisinde'],
 ['2','Telefonu orta konsola, vites koluna yakın koy','Mikrofon sesi daha iyi alır'],
 ['3','Kaput açıkken turbo vakum valfi testi; aktüatör çubuğuna bak','Turbo sorununun komut yolunda mı, turboda mı olduğunu ayırır'],
 ['4','Bir sonraki tam taramada U1118 ve P1693\'e bak','Yeni kodlar CAN testinden mi oluştu, kalıcı mı'],
 ['5','Şanzıman kodları (P1828, P1706, P1768) için vites kolu soketini gözle kontrol ettir','Üç kod aynı bölgeyi gösteriyor'],
 ],[0.8*cm,8.6*cm,W-9.4*cm]))
A(P('Kaynak dosyalar',H3))
A(P('Hepsi GitHub deposunda (torzilla0/407canim) kayitlar/2026-12-18 klasöründe: adresler_20261218_114533.txt, can_testi_20261218_114758.txt, rapor_20261218_115732_sogukkontak_sanzimanla_beraber.txt, iletisim_20261218_115727.txt, surus_20261218_120320_s17_soguk_mars_tiz_ses_3_kezelcik.csv ve aynı adlı _ses.mp4. Veri tanımları: PSA-RE (prototux/PSA-RE, Apache 2.0), SID803 ve BVA_ZF.',SM))
def merge(lst):
    out=[];i=0
    while i<len(lst):
        x=lst[i]
        if isinstance(x,Paragraph) and x.style.name in ('h2','h3') and i+1<len(lst) and not isinstance(lst[i+1],PageBreak):
            nx=lst[i+1]; i+=2
            grp=[x]+(list(nx._content) if isinstance(nx,KeepTogether) else [nx])
            if isinstance(nx,Paragraph) and nx.style.name in ('h2','h3') and i<len(lst):
                n2=lst[i]; grp+= (list(n2._content) if isinstance(n2,KeepTogether) else [n2]); i+=1
            out.append(KeepTogether(grp))
        else: out.append(x); i+=1
    return out
doc.build(merge(s))
print('ok')
