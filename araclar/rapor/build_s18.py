exec(open('/home/claude/rapor/hdr.py').read())
D='fig3'
def fig(n,w=1.0,cap=None):
    im=PI.open(f'{D}/{n}.png'); ww=W*w; h=ww*im.height/im.width
    out=[Image(f'{D}/{n}.png',width=ww,height=h,hAlign='LEFT')]
    if cap: out.append(P(cap,CAP))
    return KeepTogether(out)
def tagrows(rows):
    t=Table([[tag(k),P(x,TB)] for k,x in rows],colWidths=[2.4*cm,W-2.4*cm])
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LINEBELOW',(0,0),(-1,-1),0.4,LINE),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
    return t
def footer(c,d):
    c.saveState(); c.setFont('C',8.5); c.setFillColor(TXT2)
    c.drawString(1.8*cm,1.1*cm,'Peugeot 407 2.0 HDi: 19 Aralık 2026 ilk şanzıman kaydı (S18)')
    c.drawRightString(A4[0]-1.8*cm,1.1*cm,f'Sayfa {d.page}'); c.restoreState()
OUT='/home/claude/rapor/Peugeot_407_ilk_sanziman_kaydi_S18_2026-12-19.pdf'
doc=BaseDocTemplate(OUT,pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,
    title='Peugeot 407 2.0 HDi: ilk şanzıman kaydı (S18) ve soğuk tarama',author='Erdem Ömer Bender (veri), Claude (analiz)')
doc.addPageTemplates([PageTemplate(frames=[Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='f')],onPage=footer)])
s=[]; A=s.append

# ---------- Kapak / özet
A(P('İlk şanzıman kaydı (S18) ve soğuk tarama',H1))
A(P('19 Aralık 2026, 14:01-14:13. Kontak açıkken tam tarama (su 2 °C), ardından soğuk marş ve 9 dk 15 sn ses kayıtlı şanzıman kaydı. Veriler OBDKayit build-36 ile okundu: tarama motor beyninden (Siemens SID803, K-line 0x10) ve şanzıman beyninden (ZF, K-line 0xA4), sürüş kaydı yalnızca şanzıman beyninden.',SM))
A(Spacer(1,10))
A(tiles([('1455','satır, 0 kopma<br/>(saniyede ~2,6)'),('5 → 38 °C','şanzıman yağı<br/>9 dakikada'),('ZF 4HP20','şanzıman tipi vites<br/>oranlarıyla doğrulandı'),('+4 … +8 dB','ilk sürüşte tiz bölge<br/>(aynı devir ve gazda)')]))
A(P('Yönetici özeti',H2))
A(P('Şanzıman sürüş sırasında ilk kez kesintisiz okundu. Devirler, vites, tork konvertörü, yağ sıcaklığı, valf ve basınç regülatörü durumları dokuz dakika boyunca saniyede yaklaşık 2,6 kez kaydedildi. Şanzımanın davranışında anormal bir şey yok. Tiz ses ise ilk kez ölçümle doğrulandı: ilk sürüşte, aynı devir, pedal ve hızda, tiz frekanslar ikinci sürüşe göre belirgin biçimde yüksek. Ses gaza basınca ve devir yükseldikçe artıyor, 2 dakikalık rölanti beklemesinden sonra büyük ölçüde azalıyor.',B))
A(tagrows([
 ('normal','<b>Şanzıman sağlıklı görünüyor.</b> Vites oranları ZF 4HP20\'nin oranlarıyla birebir aynı (1. 2,72; 2. 1,48; 3. 1,00). Geçişler düzgün, kol P-R-N-D doğru okunuyor, tork konvertörü kilitlemesi soğukta da devreye giriyor.'),
 ('onemli','<b>Tiz ses ölçüldü.</b> İlk sürüşte (şanzıman yağı 13-25 °C) 1-2,5 kHz bandı +4…+6 dB, 4,5-8 kHz bandı +3…+8 dB daha yüksek. Fark devir ve gazla büyüyor. Kontrol bandında (100-300 Hz motor uğultusu) fark yok, yani telefonun genel ses seviyesi değişmemiş.'),
 ('izle','<b>Sesin kaynağı henüz belli değil.</b> Tek bir dişli tonu gibi değil, geniş bantlı bir tıslama ya da ıslık gibi. Şanzıman verisi o sırada normal. Adaylar ve ayırt etme testleri 4. bölümde.'),
 ('izle','<b>Akü biraz zayıf:</b> kontak açık, motor kapalı 11,98 V (bir gün önce 12,09 V). Soğuk sabahlarda marş için sınırda.'),
 ('bilgi','<b>Arıza kodları değişmedi.</b> Motorda aynı 10 kod, şanzımanda aynı 3 kod. Yeni kod yok.'),
 ('bilgi','<b>Uygulamada iki yanlış çözüm bulundu:</b> şanzımanın "motor torku" alanı (rölantide -73 Nm) ve tarama raporundaki "SELECTOR_POSITION" alanı (hep 0). Kaydın geri kalanını etkilemiyor.'),
]))
A(Spacer(1,6))
A(P('Bu rapor ölçüm verisinin yorumudur, usta teşhisi yerine geçmez. "Muhtemel" ya da "aday" diye yazılan her yorum aracı görmeden yapılmış bir tahmindir. Ses ölçümleri telefon mikrofonuyla yapıldı; mutlak ses düzeyi değil, aynı kayıt içindeki farklar anlamlı.',SM))

# ---------- 1 Oturumlar
A(PageBreak())
A(P('1. Oturumlar',H2))
A(table([['Saat','Oturum','Durum','Sonuç'],
 ['14:01','Tam tarama (açıklamasız)','Kontak açık, motor kapalı, su 2 °C','Motor 19 blok, şanzıman 11 blok; 10 + 3 arıza kodu'],
 ['14:04','S18 şanzıman kaydı "soğuk motor kısa sürüş"','Marştan ~20 sn sonra başladı, yağ 5 °C','1455 satır, 9 dk 15 sn, ses kaydı 9 dk 15 sn, 1 İŞARET (7:13)'],
 ],[1.3*cm,5.2*cm,4.6*cm,W-11.1*cm]))
A(P('Kaydın akışı',H3))
A(table([['Dakika','Ne oldu','Şanzıman yağı'],
 ['0:00-0:15','P\'de rölanti (887 rpm)','5 °C'],
 ['0:15-2:50','D\'de, çoğunlukla duruyor; birkaç kısa kımıldama (1. vites)','6-14 °C'],
 ['2:50-4:50','<b>1. sürüş</b>: 1-2-3. vitesler, en yüksek 54 km/h, 2 kickdown. Tiz sesin duyulduğu bölüm.','14-25 °C'],
 ['4:50-6:50','P\'de rölanti beklemesi (783 rpm)','25-31 °C'],
 ['6:50-8:45','<b>2. sürüş</b>: aynı bölgede, benzer devir ve gaz; 2 kickdown, bir kez tam gaz. İŞARET 7:13\'te.','31-37 °C'],
 ['8:45-9:15','R, N, P; kayıt durduruldu','37-38 °C'],
 ],[2.3*cm,W-5*cm,2.7*cm]))
A(P('Kullanıcı gözlemi: ilk sürüşte gaza basınca ve vites geçişlerinde artan tiz bir ses vardı; rölanti beklemesinden sonra ses kesildi.',B))
A(fig('genel',1.0,'Şekil 1. Kaydın tamamı. Üstte motor, türbin (şanzıman girişi) ve şanzıman çıkışı devri; ortada devir oranından hesaplanan vites ve kol konumu; altta şanzıman yağı sıcaklığı. Sarı çizgi İŞARET.'))

# ---------- 2 Tarama
A(P('2. Soğuk tam tarama (14:01)',H2))
A(table([['Değer','18.12 11:57','19.12 14:01','Yorum'],
 ['Su / yakıt / emme havası','1 / 1 / 2 °C','2 / 3 / 5 °C','Gece boyunca soğumuş motor.'],
 ['Atmosfer basıncı','894,6 mbar','915,9 mbar','Hava durumuna göre değişiyor; ölçüm tutarlı.'],
 ['Akü (kontak açık, motor kapalı)','12,09 V','<b>11,98 V</b>','Biraz düşük. Tam dolu bir akü dinlenmede ~12,6 V gösterir; ölçüm kontak açıkken yapıldığı için biraz düşük çıkar, ama yine de akü yarı dolu civarında.'],
 ['Turbo konum kopyası','%10,54','%10,54','Her kayıtta aynı; donuk geri bildirim (P2562).'],
 ['Motor arıza kodları','10 kod','aynı 10 kod','P0102 ve P0113 durum 12, diğerleri 28.'],
 ['Şanzıman arıza kodları','P1828, P1706, P1768 (0x12)','aynı üç kod (0x11)','Durum baytı değişti, kodlar aynı.'],
 ],[4.2*cm,3.1*cm,3.1*cm,W-10.4*cm]))
A(P('Ek gözlem: standart OBD sorgularına (0100 ve 0101) iki beyin cevap veriyor. Birincisi motor (<font name="Courier" size="9">4100983B0011</font>), ikincisi büyük ihtimalle ZF şanzıman (<font name="Courier" size="9">410080000010</font>). Yani şanzıman beyni emisyonla ilgili temel OBD durum bilgisini de veriyor.',B))

# ---------- 3 Sanziman
A(P('3. Şanzıman kaydı: bulgular',H2))
A(P('Kayıt modu',H3))
A(P('Uygulama yalnızca şanzıman beynine bağlandı (ATSP5, ATSH81A4F1, ATFI, 10C0). Her satırda C0 (devirler, pedal, yağ) ve C2 (kol, kickdown, düğmeler, valfler) okundu; C1 (basınç regülatörü akımları) her 3 satırda, CA her 10 satırda, 8A her 30 satırda bir. 1455 satırın hiçbirinde bağlantı kopmadı. Motor verisi (su sıcaklığı, turbo vb.) bu modda yok.',B))
A(P('Vites oranları ve şanzıman tipi',H3))
A(P('Giriş devrinin çıkış devrine oranı üç keskin değerde toplanıyor: 2,72, 1,48 ve 1,00. Bunlar ZF 4HP20\'nin 1., 2. ve 3. vites oranları (2,719 / 1,487 / 1,000). Geri vites oranı 2,6 ölçüldü. Araç 54 km/h\'i geçmediği için 4. vitese (0,72) hiç çıkılmadı. Böylece şanzımanın <b>ZF 4HP20</b> olduğu ölçümle de doğrulanmış oldu.',B))
A(fig('oranlar',1.0,'Şekil 2. Araç hareket halindeyken her satırın giriş/çıkış devir oranı. Kesikli çizgiler 4HP20\'nin katalog oranları.'))
A(P('Vites geçişleri',H3))
A(table([['Dakika','Geçiş','Motor devri','Hız','Pedal','Yağ'],
 ['2:54','1 → 2','1767 rpm','kalkış','%44','14 °C'],
 ['3:27','2 → 3','1910 rpm','53 km/h','%0 (gaz bırakıldı)','16 °C'],
 ['3:45','3 → 2','836 rpm','35 km/h','%0 (yavaşlama)','17 °C'],
 ['4:02','2 → 1','1617 rpm','32 km/h','kickdown','19 °C'],
 ['6:58','1 → 2','1912 rpm','30 km/h','%40','31 °C'],
 ['7:28','1 → 2','1821 rpm','31 km/h','%0','32 °C'],
 ['8:08','2 → 1','2404 rpm','26 km/h','%100, kickdown','34 °C'],
 ],[1.6*cm,1.6*cm,2.4*cm,2.2*cm,3.6*cm,W-11.4*cm]))
A(P('Geçişler Eco programında, orta gazda 1800-1900 rpm civarında yapılıyor. Gaz bırakılınca erken büyütüyor, yavaşlarken küçültüyor; kickdown\'da 1. vitese iniyor. Hepsi normal 4HP20 davranışı. Soğukta (yağ 14-19 °C) ve ılıkta (31-34 °C) geçiş noktaları arasında belirgin fark yok.',B))
A(P('Tork konvertörü',H3))
A(fig('konvertor',1.0,'Şekil 3. Solda: D\'de giderken motor ve türbin devri; kırmızı noktalar konvertörün kilitlendiği (iki devrin eşit olduğu) anlar. Sağda: P\'de rölantide türbinin motor devrine oranı.'))
A(P('P\'de rölantide türbin motorun %88-94\'ü hızla dönüyor (783 rpm\'de ~717 rpm). Yağ ısındıkça oran hafifçe artıyor; soğuk yağın sürtünmesi azaldıkça beklenen bir durum. D\'de araç dururken türbin 0 rpm: fren tutarken konvertör kayıyor, normal. Kilitleme kavraması 2. ve 3. viteste, yağ 15 °C iken bile devreye girdi (55 satır). Kilitli anlarda motor ve türbin devri 25 rpm içinde eşit, yani kavrama kaydırmıyor.',B))
A(P('Valfler ve basınç regülatörleri',H3))
A(P('Her vites ve kol konumu, iki on/off valf (MV1, MV2) ve dört basınç regülatörü akımının (R3-R6) kendine özgü bir birleşimine karşılık geliyor. 46,8 mA "kapalı/en düşük", 799,2 mA "tam" demek. Ara değerler (ör. 3. viteste R3 340 mA) geçiş sırasında basıncın ayarlandığını gösteriyor.',B))
A(KeepTogether([table([['Durum','MV1','MV2','R3 (mA)','R4 (mA)','R5 (mA)','R6 (mA)'],
 ['P / N','1','1','46,8','799,2','46,8','799,2'],
 ['R','1','1','46,8','<b>46,8</b>','46,8','799,2'],
 ['D, duruyor','1','1','46,8','799,2','799,2','799,2'],
 ['1. vites','1','1','46,8','799,2','799,2','799,2'],
 ['2. vites','1','<b>0</b>','46,8','799,2','799,2','<b>46,8</b>'],
 ['3. vites','1','<b>0</b>','<b>340</b>','799,2','<b>46,8</b>','799,2'],
 ],[2.6*cm]+[(W-2.6*cm)/6]*6)]))
A(P('Bu tablo gelecekte uygulamanın vitesi doğrudan valf durumundan göstermesi için kullanılabilir. 4. vites henüz görülmediği için onun birleşimi bilinmiyor.',SM))
A(P('Şanzımanda ne okunabiliyor?',H3))
A(table([['Sinyal','Durum','Not'],
 ['Motor, türbin ve çıkış devri','Güvenilir','Çözünürlük 1/8 rpm.'],
 ['Şanzıman yağı sıcaklığı','Güvenilir','1 °C adım; ham bayt − 55.'],
 ['Gaz pedalı','Güvenilir','Ham bayt / 2.'],
 ['Kol (P/R/N/D)','Güvenilir','C2\'nin 1. baytı: 00 P, 04 D, 05 N, 06 R. Tarama raporundaki "SELECTOR_POSITION" alanı yanlış çözülüyor (hep 0).'],
 ['Kickdown, MV1/MV2, düğmeler','Güvenilir','Kickdown 4 satırda 1 oldu, sürüşle uyumlu.'],
 ['Basınç regülatörleri R3-R6','Güvenilir','Her 3 satırda bir okunuyor.'],
 ['Takılı vites','Hesaplanıyor','Doğrudan bir alan yok; giriş/çıkış oranından ya da valf tablosundan çıkarılıyor.'],
 ['Konvertör kilitlemesi','Hesaplanıyor','Motor devri = türbin devri.'],
 ['"Motor torku"','<b>Yanlış</b>','PSA-RE formülü (bayt − 100) rölantide -73, tam gazda -37 Nm veriyor. Ham bayt pedalla birlikte artıyor (13 → 64), ama gerçek ölçeği bilinmiyor.'],
 ['C0 7. ve 8. bayt','Bilinmiyor','8. bayt pedalla çok güçlü ilişkili (tork isteği olabilir), 7. bayt çıkış devriyle.'],
 ['CA ve 8A blokları','Sabit','Kayıt boyunca hiç değişmedi.'],
 ],[4.2*cm,2.4*cm,W-6.6*cm]))

# ---------- 4 Ses
A(P('4. Tiz ses',H2))
A(P('Yöntem',H3))
A(P('Telefonun ses kaydı şanzıman verisiyle saniye saniye eşleştirildi. İlk sürüşteki (2:50-4:50) her an için, ikinci sürüşte (6:50-8:40) <b>aynı motor devri (±100 rpm), aynı pedal (±12 puan) ve aynı hızda (±8 km/h)</b> olunan anlar bulundu ve iki ses spektrumu karşılaştırıldı. İki sürüş aynı sokaklarda geçti (GPS). Böylece fark devirden, gazdan ya da yoldan değil, aradaki 2 dakikadan kaynaklanıyor olmalı.',B))
A(P('Sonuç',H3))
A(fig('ses_karsilastirma',1.0,'Şekil 4. İlk sürüş ile ikinci sürüş arasındaki ses farkı (dB), gaz basılıyken, devir aralığına göre. Pozitif değer: ilk sürüşte daha yüksek. Her 3 dB yaklaşık iki kat ses enerjisi demek.'))
A(bullets([
 '<b>Tiz bölgede belirgin fazlalık:</b> 1-2,5 kHz bandında +4…+6 dB, 4,5-8 kHz bandında +3…+8 dB.',
 '<b>Fark devirle büyüyor:</b> 4,5-8 kHz\'deki fazlalık 1100-1500 rpm\'de +2,6 dB, 1900-2600 rpm\'de +8 dB.',
 '<b>Kontrol bandı değişmedi:</b> 100-300 Hz (motorun kendi uğultusu) ikinci sürüşte biraz daha yüksek bile. Telefon yerinden oynasaydı ya da daha uzakta olsaydı tüm bantlar birlikte düşerdi.',
 '<b>Vites geçiş anlarında</b> (±1 sn) ilk sürüşte 4,5-8 kHz bandı ikinci sürüşe göre ~10 dB yüksek. Ancak geçişler devrin en yüksek olduğu anlara denk geliyor; bu yüzden "geçişte artma" ile "yüksek devirde artma" bu veriyle ayrılamıyor.',
]))
A(fig('spektrogram',1.0,'Şekil 5. İki sürüşün spektrogramı (parlak = yüksek ses). Mavi çizgi motor devri, yeşil çizgi pedal. İlk sürüşte gaza basılan her bölümde 4,5-8 kHz bölgesinde parlak yamalar görülüyor; ikinci sürüşte aynı gazda bu bölge çok daha koyu.'))
A(P('Sesin karakteri',H3))
A(P('Spektrogramda devirle birlikte yukarı aşağı hareket eden ince, keskin bir çizgi yok. Dişli ya da pompa uğultusu genelde böyle bir çizgi bırakır, çünkü diş sayısıyla devrin çarpımı kadar tek bir frekansta çıkar. Buradaki fazlalık ise birkaç kHz\'e yayılmış: bu, hava ya da gazın dar bir yerden kaçtığı bir <b>tıslama/ıslık</b> karakterine daha yakın. Kesin bir sonuç değil; telefon mikrofonu ve araç içi ortam ince ayrımı zorlaştırıyor.',B))
A(P('Adaylar',H3))
A(table([['Aday','Neden uyuyor','Neden uymayabilir','Nasıl ayırt edilir'],
 ['<b>Egzoz tarafında soğukta açık kalan sızıntı</b> (manifold, turbo ya da EGR flanşı contası)','Soğuk metal büzülür, küçük bir aralık açılır; ısınınca kapanır. Gazla egzoz debisi artınca ses artar. Geniş bantlı tıslama yapar. Turbo sorununa da katkı yapabilir.','Ses 5 dk\'da kesildi; tam ısınmadan önce kapanması gerekir. Motor su sıcaklığı bu kayıtta yok.','Soğuk motor, kaput açık: manifold ve turbo çevresini dinle; flanşlarda siyah kurum izi ara. Sıcak parçalara dokunma.'],
 ['<b>Hava hattında kaçak</b> (hava kutusu-turbo, turbo-intercooler hortumları, kelepçeler)','Soğuk lastik hortum serttir, kelepçe tam oturmaz; ısınınca yumuşar. Su deposu tamirinde hortumlar sökülmüş olabilir.','Turbo basınç üretmediği için basınç tarafında güçlü bir tıslama beklenmez; emiş tarafında olabilir.','Hortum ve kelepçeleri elle kontrol et; çatlak, gevşek ya da yağlı bölge ara.'],
 ['<b>Kayışla dönen yardımcılar</b> (direksiyon pompası, alternatör, gergi/avara rulmanı)','Soğukta direksiyon yağı koyu, rulman gresi sert; ısınınca susabilirler. Devirle artar.','Genelde tek tonlu bir uğultu yapar, bu kayıtta öyle bir çizgi yok.','Soğukken P\'de direksiyonu sonuna kadar çevir: ses artıyorsa direksiyon pompası. Kayış bölgesini dinle.'],
 ['<b>Şanzıman içi</b> (soğuk yağda yağ pompası)','Soğuk yağda pompa zorlanır, devirle artar; yağ ısınınca azalır.','Şanzıman verisi o sırada tamamen normal; pompa sesi genelde tek tonludur.','Soğukken P\'de 2000 rpm ver: ses varsa motor tarafı daha olası (P\'de şanzıman yük taşımaz, pompa yine döner).'],
 ],[3.4*cm,4.4*cm,3.8*cm,W-11.6*cm]))
A(P('Bir önceki kayıtla (S17, 18 Aralık) karşılaştırma: orada erken ve geç dönem arasında bu kadar net bir fark bulunamamıştı. S17\'de araç baştan sona sürülmüştü, burada ise aynı yolun iki kez kullanılması ve aradaki bekleme karşılaştırmayı mümkün kıldı. Bu yüzden bu kayıt sesin gerçek olduğunu gösteren ilk ölçüm.',B))

# ---------- 5 Sonraki adimlar
A(P('5. Sonraki adımlar',H2))
A(table([['#','Ne yapılacak','Neden'],
 ['1','<b>Sabah soğuk motorda kaput açık dinleme</b> (biri gaz verirken): manifold-turbo bölgesi, kayış bölgesi, şanzıman tarafı. Sesin hangi taraftan geldiğini bulmak en hızlı ayrım.','Adayların çoğu yerinden ayrılıyor.'],
 ['2','Aynı soğuk sabahta P\'de 10 sn 2000 rpm, sonra direksiyonu iki yana sonuna kadar çevir; her birinde İŞARET koy.','P\'de ses varsa şanzıman yükü değil; direksiyonla artıyorsa pompa.'],
 ['3','Bir sonraki soğuk marşta normal (motor) kaydı yap; telefon kabinde hep aynı yerde dursun. Ses duyulunca bir İŞARET, kesilince bir İŞARET daha.','Su sıcaklığı, turbo, EGR ve kızdırma verisi sesin kesildiği anla eşleşir.'],
 ['4','Egzoz manifoldu ve turbo flanşlarında kurum izi ve gevşek somun kontrolü (ustaya da söylenebilir).','Egzoz kaçağı hem tiz sesi hem turbo performansını açıklayabilir.'],
 ['5','Akünün şarj durumunu ölçtür (motor kapalı, bir gece bekledikten sonra, kontak kapalıyken).','11,98 V soğuk marş için sınırda.'],
 ],[0.8*cm,10*cm,W-10.8*cm]))
A(P('Uygulama için olası iyileştirmeler (henüz yapılmadı; yeni APK derlemeden önce onayın alınacak): şanzıman ekranında takılı vitesi ve kilitleme durumunu canlı göstermek, yanlış "motor torku" alanını ham bayt olarak yazmak, tarama raporundaki kol alanını doğru bayttan çözmek.',SM))
A(P('Kaynak dosyalar',H3))
A(P('Hepsi GitHub deposunda (torzilla0/407canim) kayitlar/2026-12-19 klasöründe: rapor_20261219_140124.txt, iletisim_20261219_140113.txt, sanziman_20261219_140413_soguk_motor_kisa_surus_isaretten_oncesi.csv ve aynı adlı _ses.mp4, aciklamalar.txt. Veri tanımları: PSA-RE (prototux/PSA-RE, Apache 2.0), SID803 ve BVA_ZF. 4HP20 vites oranları ZF katalog değerleridir.',SM))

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
flat=[]
for x in s: flat+= x if isinstance(x,list) else [x]
doc.build(merge(flat))
print('ok')
