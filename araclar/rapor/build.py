from reportlab.lib.pagesizes import A4
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Image, Table, TableStyle,
                                PageBreak, KeepTogether)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image as PI
F='/usr/share/fonts/truetype/crosextra/'
pdfmetrics.registerFont(TTFont('C',F+'Carlito-Regular.ttf')); pdfmetrics.registerFont(TTFont('CB',F+'Carlito-Bold.ttf'))
pdfmetrics.registerFont(TTFont('CI',F+'Carlito-Italic.ttf'))
from reportlab.lib.fonts import addMapping
addMapping('C',0,0,'C'); addMapping('C',1,0,'CB'); addMapping('C',0,1,'CI'); addMapping('C',1,1,'CB')
TXT=colors.HexColor('#191919'); TXT2=colors.HexColor('#666666'); LINE=colors.HexColor('#dddddd'); BG=colors.HexColor('#f5f6f8')
BLUE=colors.HexColor('#257de0')
st=lambda n,**k: ParagraphStyle(n,**{'fontName':'C','textColor':TXT,**k})
H1=st('h1',fontSize=21,leading=25,spaceAfter=4,fontName='CB')
H2=st('h2',fontSize=14.5,leading=18,spaceBefore=12,spaceAfter=5,fontName='CB',keepWithNext=1)
H3=st('h3',fontSize=11.5,leading=14,spaceBefore=8,spaceAfter=3,fontName='CB',keepWithNext=1)
B=st('b',fontSize=11,leading=14.6,spaceAfter=5)
SM=st('sm',fontSize=9.5,leading=12,textColor=TXT2)
CAP=st('cap',fontSize=9.5,leading=12,textColor=TXT2,spaceBefore=2,spaceAfter=8)
TB=st('tb',fontSize=9.5,leading=11.8); TBB=st('tbb',fontSize=9.5,leading=11.8,fontName='CB')
BUL=st('bul',fontSize=11,leading=14.4,leftIndent=12,bulletIndent=0,spaceAfter=3)
W=A4[0]-3.6*cm
def P(t,s=B): return Paragraph(t,s)
def bullets(items): return [Paragraph(i,BUL,bulletText='•') for i in items]
def fig(n,w=1.0,cap=None):
    im=PI.open(f'fig/{n}.png'); ww=W*w; h=ww*im.height/im.width
    out=[Image(f'fig/{n}.png',width=ww,height=h,hAlign='LEFT')]
    if cap: out.append(P(cap,CAP))
    return KeepTogether(out)
def side(n,cap,w=0.55):
    im=PI.open(f'fig/{n}.png'); ww=W*w; h=ww*im.height/im.width
    t=Table([[Image(f'fig/{n}.png',width=ww,height=h),P(cap,CAP)]],colWidths=[ww+0.3*cm,W-ww-0.3*cm])
    t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LEFTPADDING',(0,0),(-1,-1),0)]))
    return t
def table(rows,widths,head=True,zebra=True):
    data=[[P(c,TBB if (head and i==0) else TB) if isinstance(c,str) else c for c in r] for i,r in enumerate(rows)]
    t=Table(data,colWidths=widths,repeatRows=1 if head else 0)
    s=[('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,-1),0.4,LINE),('TOPPADDING',(0,0),(-1,-1),3.5),('BOTTOMPADDING',(0,0),(-1,-1),3.5),
       ('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4)]
    if head: s+= [('LINEBELOW',(0,0),(-1,0),0.9,TXT2)]
    t.setStyle(TableStyle(s)); return t
TAG={'onemli':('ÖNEMLİ','#b42318','#fde8e7'),'izle':('İZLENMELİ','#8a5a00','#fdf1d8'),'normal':('NORMAL','#1b6e2a','#e3f4e6'),'bilgi':('BİLGİ','#3a3a3a','#ececec')}
def tag(k):
    l,fg,bg=TAG[k]
    t=Table([[P(f'<font name="CB" color="{fg}">{l}</font>',st('t',fontSize=8.5,leading=10,alignment=1))]],colWidths=[2.1*cm])
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor(bg)),('TOPPADDING',(0,0),(-1,-1),2),('BOTTOMPADDING',(0,0),(-1,-1),2)]))
    return t
def tiles(items):
    cells=[]
    for v,l in items:
        cells.append([P(f'<font name="CB" size="19">{v}</font>',st('tv',fontSize=19,leading=22)),P(l,SM)])
    t=Table([[Table([[c[0]],[c[1]]],colWidths=[W/len(items)-0.3*cm]) for c in cells]],colWidths=[W/len(items)]*len(items))
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),BG),('LINEAFTER',(0,0),(-2,0),2,colors.white),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('VALIGN',(0,0),(-1,-1),'TOP')]))
    return t

def footer(c,d):
    c.saveState(); c.setFont('C',8.5); c.setFillColor(TXT2)
    c.drawString(1.8*cm,1.1*cm,'Peugeot 407 2.0 HDi: araç veri raporu (17-18 Aralık 2026)')
    c.drawRightString(A4[0]-1.8*cm,1.1*cm,f'Sayfa {d.page}'); c.restoreState()
doc=BaseDocTemplate('/home/claude/rapor/Peugeot_407_veri_raporu_2026-12-18.pdf',pagesize=A4,leftMargin=1.8*cm,rightMargin=1.8*cm,topMargin=1.6*cm,bottomMargin=1.8*cm,
    title='Peugeot 407 2.0 HDi araç veri raporu',author='Erdem Ömer Bender (veri), Claude (analiz)')
doc.addPageTemplates([PageTemplate(frames=[Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id='f')],onPage=footer)])
s=[]
s.append(P('Peugeot 407 2.0 HDi: araç veri raporu',H1))
s.append(P('17-18 Aralık 2026 tarihli 4 tarama ve 2 sürüş kaydının değerlendirmesi. Veriler OBDKayit uygulamasıyla motor beyninden (Siemens SID803) okundu.',SM))
s.append(Spacer(1,10))
s.append(tiles([('6','ölçüm oturumu<br/>(4 tarama, 2 sürüş)'),('11 dk','sürüş kaydı<br/>537 satır'),('8','kayıtlı arıza kodu<br/>(3 taramada aynı)'),('959 / 2236','mbar: en yüksek ölçülen /<br/>istenen turbo basıncı')]))
s.append(P('Yönetici özeti',H2))
s.append(P('Verilerin en net söylediği şey turboyla ilgili. Motor beyni gaz verildiğinde 2,1-2,2 bar turbo basıncı istiyor, ama ölçülen basınç atmosferin (0,895 bar) ancak 40-60 mbar üstüne çıkıyor. Hava akış ölçeri de aynı şeyi söylüyor: motorun aldığı hava turbosuz bir motorun alabileceği kadar. Turbo kanadının konum geri bildirimi bütün kayıtlarda sabit %10,54 duruyor. Bu tablo kayıtlı P0299 (düşük turbo basıncı) ve P2562 (turbo konum kopya sinyali) kodlarıyla uyumlu. Yakıt sistemi (ray basıncı, enjektörler), marş, şarj ve EGR ise düzgün çalışıyor görünüyor.',B))
rows=[[tag('onemli'),P('<b>Turbo basınç yapmıyor.</b> Tam gazda istenen 2151-2236 mbar, ölçülen en fazla 938-959 mbar. Hava akışı en fazla ~496 mg/strok ile sınırlı.',TB)],
      [tag('onemli'),P('<b>Turbo konum geri bildirimi donuk.</b> İstenen konum %0-100 arasında değişirken geri bildirim her koşulda %10,54, motor kapalıyken de.',TB)],
      [tag('izle'),P('<b>8 arıza kodu kayıtlı ve değişmiyor:</b> turbo (2), hava akış ölçeri (2), kızdırma rölesi, soğutma by-pass valfi, hız sınırlayıcı anahtarı (2). Hiçbiri silinmedi.',TB)],
      [tag('izle'),P('<b>Enjektör düzeltmeleri</b> silindirler arasında %90-107 aralığında ama beş ölçümde de aynı düzende; ani bir değişim yok.',TB)],
      [tag('normal'),P('<b>Yakıt rayı</b> istenen basıncı yakından takip ediyor (ortanca fark 8 bar). <b>Marş</b> 1 saniyede, <b>şarj</b> 14,0-14,5 V, <b>EGR</b> komutu takip ediyor.',TB)],
      [tag('bilgi'),P('<b>Partikül filtresi (FAP) bloğu güvenilmez:</b> değerler hiç değişmiyor ve başka bir araçla birebir aynı; varsayılan değer gibi duruyor.',TB)]]
t=Table(rows,colWidths=[2.4*cm,W-2.4*cm]); t.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'MIDDLE'),('LINEBELOW',(0,0),(-1,-1),0.4,LINE),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
s.append(t)
s.append(Spacer(1,6))
s.append(P('Bu rapor ölçüm verisinin yorumudur, usta teşhisi yerine geçmez. "Muhtemel" diye yazılan her yorum, aracı görmeden yapılmış bir tahmindir.',SM))

s.append(PageBreak())
s.append(P('1. Araç ve veri kaynağı',H2))
s.append(table([['Bilgi','Değer','Ne işe yarar'],
 ['Araç','Peugeot 407 2.0 HDi 136, 2005 (motor RHR / DW10BTED4)','Hangi veri tanımlarının geçerli olduğunu belirler'],
 ['Motor beyni','Siemens SID803, PSA parça no 9655041480, yazılım 636108','Okunan blokların anlamı bu beyne göre çözülüyor (PSA-RE)'],
 ['Bağlantı','K-line, ISO 14230-4 KWP hızlı başlatma, adres 0x10, PSA oturumu 10 C0','Standart OBD\'nin göremediği PSA verilerine erişim'],
 ['Adaptör','ELM327 mini v1.5 klonu (Bluetooth)','Saniyede ~0,8 satır okuyabiliyor'],
 ['Okunan veri','Standart OBD (mod 01/02/03/09), PSA blokları 21 80…21 FF, PSA arıza kodları 17 FF 00','Toplam 19 blok, 179 tanımlı parametre']],
 [2.6*cm,7.6*cm,W-10.2*cm]))
s.append(P('Bu rapordaki her sayı ya standart OBD cevabından ya da PSA-RE veri tanımlarıyla çözülen PSA bloklarından geliyor. Sürüş kaydında hızlı değişen bloklar (devir, hız, turbo, hava, ray, pedal) her satırda, enjektör bloğu her 3 satırda bir okunuyor.',B))
s.append(P('2. Ölçüm oturumları',H2))
s.append(fig('01_zaman',1.0,'Şekil 1. 17 ve 18 Aralık\'taki tüm denemeler. Çarpı işaretli olanlar veri üretmeyen denemeler; bunlar uygulamadaki hatalardı ve sonraki sürümlerde düzeltildi.'))
s.append(table([['Tarih, saat','Oturum','Motor durumu','Sonuç'],
 ['17.12 18:51','Tarama 1 (standart OBD)','Rölanti, su 56 °C','6 standart kod; PSA bağlantısı kurulamadı'],
 ['17.12 19:22','Tarama 2 (ilk tam PSA)','Rölanti, su 66 °C','8 PSA kodu, 19 blok; referans rölanti değerleri'],
 ['17.12 23:44','CAN testi','Kontak açık','500 kbit/s CAN cevap yok: beyin sadece K-line\'dan erişilebilir'],
 ['17.12 23:47','Tarama 3 "rölanti"','Soğuk rölanti, su 34 °C','Standart kısım boş; PSA blokları sonradan elle çözüldü'],
 ['17.12 23:50','Sürüş 1 (yurt → Mısbaşak)','Su 42 → 57 °C','235 satır, 4 dk 49 sn; bir kez tam gaz'],
 ['18.12 00:00','Tarama 4 "deneme"','Sıcak rölanti, su 58 °C','Tam başarılı tarama'],
 ['18.12 00:20','Sürüş 2 (sıcak marş, Domino\'s → yurt)','Su 61 → 80 °C','302 satır, 6 dk 7 sn; marş anı dahil'],
 ['18.12 00:35','Turbo valf testi','Kontak açık','Uygulama hatası: komut araca gitmedi (build-21\'de düzeltildi)']],
 [2.3*cm,4.6*cm,3.5*cm,W-10.4*cm]))


s.append(P('3. Arıza kodları',H2))
s.append(P('Üç PSA taramasında (19:22, 23:47, 00:00) aynı 8 kod okundu. Standart OBD bunlardan 6\'sını gösteriyor; P1614 ve P1644 sadece PSA okumasında çıkıyor. Kodlar hiç silinmediği için bir kısmı eski olabilir. Durum baytının (13 ya da 28) PSA\'daki tam anlamı bilinmiyor; iki grup arasında fark olduğu kesin.',B))
s.append(table([['Kod','Anlamı','Sistem','Durum','Neye işaret ediyor'],
 ['P0299','Turbo basınç sinyali (yetersiz basınç)','Turbo','28','İstenen basınca ulaşılamıyor. Sürüş verisi bunu doğruluyor (Bölüm 4).'],
 ['P2562','Turbo konum kopya sinyali','Turbo','28','Konum geri bildirimi beklenen gibi değişmiyor. Veride sabit %10,54.'],
 ['P0102','Hava akış ölçeri sinyali','Emme','13','Sensör sinyali bir ara sınır dışına çıkmış. Sürüşlerde ani kopma görülmedi.'],
 ['P0113','Emme havası sıcaklığı (ölçer içinde)','Emme','13','Aynı sensör gövdesi; P0102 ile birlikte bir soket/kablo sorunu ihtimali.'],
 ['P1351','Ön/son ısıtma (kızdırma) rölesi devresi','Marş','28','Dondurulmuş kare: su 29 °C, motor dururken. Soğuk marşta kızdırma etkilenebilir.'],
 ['P1598','Soğutma devresi by-pass elektrovalfi','Soğutma','28','Valf komutu sürüşte %96 → %4 değişiyor; devresinde geçmiş bir arıza kaydı.'],
 ['P1614','Hız sınırlayıcı sert nokta anahtarı','Pedal','28','Gaz pedalı sonundaki anahtar. Sürüşlerde bu sinyal hiç 1 olmadı.'],
 ['P1644','Hız sınırlayıcı sert nokta anahtarı','Pedal','28','P1614 ile aynı bileşen.']],
 [1.4*cm,4.2*cm,1.7*cm,1.2*cm,W-8.5*cm]))

s.append(P('4. Turbo: istenen ve gerçekleşen',H2))
s.append(fig('04_turbo_zaman',0.9,'Şekil 2. Turuncu çizgi beynin istediği, mavi çizgi ölçülen manifold basıncı. Kesikli çizgi atmosfer basıncı (Ankara rakımında 895 mbar). İki sürüşte de istenen basınç 2 barın üstüne çıkarken ölçülen basınç atmosferin hemen üstünde kalıyor.'))
s.append(side('05_turbo_dagilim','Şekil 3. Sağlıklı bir turboda noktalar kesikli çizginin üstünde olurdu (istenen = ölçülen). Bizde istenen değer ne olursa olsun ölçülen 830-960 mbar bandında yatay bir sıra oluşturuyor.'))
s.append(fig('06_turbo_konum',1.0,'Şekil 4. Beyin turbo kanadına sürekli konum komutu gönderiyor (turuncu), ama konum sensörünün geri bildirimi (mavi) hiç değişmiyor; motor kapalıyken de %10,54.'))
s.append(P('Ne anlama geliyor',H3))
s.extend(bullets(['Beyin turboyu kullanmak istiyor ve komut veriyor; sorun komutun gerçekleşmemesinde. Bu, P0299 ve P2562 kodlarıyla aynı yönü gösteriyor.',
 'Konum geri bildiriminin hiç değişmemesi iki şekilde açıklanabilir: turbo kanadını hareket ettiren vakum aktüatörü ve çubuğu hareket etmiyor, ya da konum sensörü/kablosu arızalı. İkisi birden de olabilir.',
 'Usta için ilk kontrol listesi: turbo vakum hortumları ve vakum pompası, turbo basınç elektrovalfi, aktüatör çubuğunun elle hareketi, konum sensörü soketi, intercooler ve hortumlarda kaçak.']))
s.append(P('Ölçümün güvenilirliği',H3))
s.append(P('Bu sonuç C0 bloğundaki basınç alanına dayanıyor; o yüzden alanı iki ayrı yoldan kontrol ettik. Birincisi, rölantide bu alan standart OBD\'nin manifold basıncıyla (PID 0B) 5-6 mbar içinde örtüşüyor (Şekil 7). İkincisi, hava akış ölçeri bağımsız bir sensör ve o da turbosuz motor seviyesinde hava gösteriyor (Bölüm 5). Tek açık nokta: motor kapalıyken bu alan 128 mbar gösteriyor; beyin motor dururken bu alanı güncellemiyor olabilir. Yük altında PID 0B ile ayrıca karşılaştırma bir sonraki adım.',B))


s.append(P('5. Emme havası ve sensör uyumu',H2))
s.append(fig('07_hava',1.0,'Şekil 5. Solda: devir arttıkça ölçülen hava artıyor, ama gri bantta (turbosuz motorun bu rakımda alabileceği hava) duruyor. Sağda: her okumada ölçülen hava, gösterilen manifold basıncında silindirlerin alabileceği en fazla havanın %45-86\'sı. Renkler soldaki grafikle aynı (mavi Sürüş 1, turuncu Sürüş 2).'))
s.append(P('Sağdaki grafik önemli bir çapraz kontrol. Gerçekte turbo basıncı olsaydı ama basınç sensörü bunu göstermeseydi, motor gösterilen basınçla açıklanamayacak kadar hava alırdı ve oran %100\'ü geçerdi. Hiçbir okuma %86\'yı geçmiyor. Yani iki bağımsız sensör, basınç ve hava akışı, aynı şeyi söylüyor: turbo basınç oluşturmuyor.',B))
s.append(fig('12_rolanti_hava',0.68,'Şekil 6. Üç rölanti ölçümü. EGR kapalıyken (%0) beyin 561-572 mg istiyor, ölçülen 436-447 mg. EGR %31 açıkken istenen ve ölçülen birbirine yakın (278 / 289).'))
s.append(P('Rölantideki fark ilk bakışta hava akış ölçerinin düşük okuduğunu düşündürebilir. Ama 2.0 litrelik bir motor bu rakımda rölantide yaklaşık 460-510 mg/strok alabilir; ölçülen 436-447 buna yakın. EGR kapalıyken istenen değer ulaşılabilecek bir hedef değil, bir üst sınır gibi davranıyor. Bu yüzden rölantideki farkı tek başına arıza saymıyoruz. P0102 ve P0113 kodlarının kaynağı (soket, kablo ya da sensör) ayrıca bakılmalı.',B))
s.append(side('13_map_dogrulama','Şekil 7. Rölantide manifold basıncı: PSA bloğu C0 ile standart PID 0B. PID 0B 10 mbar adımlarla ölçüyor; fark bu adımın içinde.',0.5))

s.append(P('6. Yakıt sistemi',H2))
s.append(side('08_ray','Şekil 8. Ray basıncı, iki sürüşteki bütün okumalar. Noktalar kesikli çizgi üzerinde: yüksek basınç pompası ve regülatör istenen basıncı 260-950 bar aralığında sağlıyor (ortanca fark 8 bar, okumaların %95\'inde fark 27 barın altında).'))
s.append(fig('11_enjektor',1.0,'Şekil 9. Her enjektör için beynin uyguladığı debi düzeltmesi. 100 düzeltme yok demek. Rölanti ölçümleri tek okuma, sürüş değerleri çalışan motordaki ortalama.'))
s.extend(bullets(['Enjektör 2 ve 3 rölantide %103-107 (beyin daha fazla yakıt veriyor), enjektör 1 ve 4 %90-97 (daha az). Bu düzen önceki uygulamadan bugüne aynı kalmış.',
 'Sürüşte düzeltmeler 100\'e yaklaşıyor (%94-104). Bu silindirler arası farkın daha çok rölantide belirgin olduğunu gösteriyor.',
 'Düzeltmenin tek başına "iyi / kötü" sınırını PSA-RE vermiyor. Değerli olan eğilim: düzeni aynı kalıyor, büyümüyor. Haftalık sıcak rölanti taramasıyla izlenebilir.']))


s.append(P('7. Marş ve elektrik',H2))
s.append(fig('09_mars',0.9,'Şekil 10. Sürüş 2\'nin ilk 45 saniyesi. Motor kapalıyken akü 12,43 V. Marş anında kontak beslemesi 9,49 V\'a düşüyor, ray basıncı 39 bardan bir sonraki okumada 282 bara çıkıyor ve motor çalışıyor. Çalıştıktan 2 saniye sonra şarj 14,0-14,1 V.'))
s.extend(bullets(['Sıcak motorda marş hızlı ve temiz. 9,49 V\'luk düşüş marş anı için normal aralıkta.',
 'Akünün dinlenme gerilimi 12,43 V: dolu bir akü için biraz düşük (tam dolu ~12,6 V). ELM327 adaptörü takılı kaldığında akım çektiği için araç uzun süre beklerken adaptörü çıkarmak iyi olur.',
 'Kızdırma rölesi kodu (P1351) olduğu için asıl test soğuk marş: araç bir gece bekledikten sonra S1 + S2 senaryoları.']))
s.append(P('8. Isınma, soğutma ve EGR',H2))
s.append(fig('10_isinma',0.9,'Şekil 11. Sürüş 2 boyunca su sıcaklığı, soğutma by-pass valfi komutu ve EGR valfi (istenen / ölçülen konum).'))
s.extend(bullets(['Su 6 dakikada 58 °C\'den 80 °C\'ye çıktı; fan hiç çalışmadı (fan genelde 95-100 °C civarında devreye girer). Normal.',
 'Soğutma by-pass valfi komutu motor ısındıkça %96\'dan %4\'e iniyor: beyin valfi düzgün yönetiyor. P1598 kodu valfin elektrik devresiyle ilgili; komut normal, valfin gerçekten hareket edip etmediğini bu veri göstermiyor.',
 'EGR istenen ve ölçülen konum birbirini yakından takip ediyor (en fazla %90 / %72). EGR valfi çalışıyor.']))
s.append(P('9. Sürüş özetleri',H2))
s.append(fig('02_surus1',0.72,'Şekil 12. Sürüş 1. Motor ısınırken kısa şehir içi sürüş. 2,7. dakikada pedal %100, devir 2848.'))
s.append(fig('03_surus2',0.72,'Şekil 13. Sürüş 2. İlk 14 saniye motor kapalı (kontak açık), sonra marş. En yüksek hız 59 km/h, pedal en fazla %68.'))


s.append(PageBreak())
s.append(P('10. Güvenilmeyen ya da çözülemeyen veriler',H2))
s.append(table([['Veri','Gözlem','Ne yapıyoruz'],
 ['CA bloğu (partikül filtresi)','İs yükü %0, son 5 rejenerasyon ortalaması 3000,33 km, katalizör sonrası 100,4 °C, fark basıncı ~1108 mbar: hiç değişmiyor ve başka bir 407 raporunda birebir aynı.','Varsayılan değer kabul edildi; yorumda kullanılmıyor.'],
 ['FF bloğu','Bütün baytlar FF (fren pedalı, kızdırma rölesi alanları hep 1).','Gerçek sinyal değil; kullanılmıyor.'],
 ['Turbo valf sinyali ve istenen turbo konumu','İki alan her okumada birebir aynı; PSA-RE\'de muhtemelen aynı bayta tanımlı.','Tek değer olarak yorumlandı.'],
 ['C0 turbo basıncı, motor kapalı','128 mbar (başka bir araçta da aynı).','Sadece motor çalışırken kullanıldı.'],
 ['C7, 8A, D1, F0, F1 blokları','Cevap veriyor ama PSA-RE\'de tanımı yok.','Ham hex olarak kaydediliyor; ileride çözmek için.'],
 ['0xA4 adresi','Standart OBD sorgusuna motor beyninin yanında ikinci bir cevap veriyor.','Henüz tanımlanmadı; adres taraması önerildi.']],
 [3.6*cm,7.6*cm,W-11.2*cm]))
s.append(P('11. Sıradaki adımlar',H2))
s.append(table([['Öncelik','Adım','Neyi netleştirecek'],
 ['1','Turbo valf testi (build-21): önce kontak açık motor kapalı, sonra rölantide','Beyin komutu kabul ediyor mu, konum geri bildirimi oynuyor mu, valften tık sesi geliyor mu'],
 ['2','S8: sıcak motorla 3. viteste 1300 → 4000 devir tam gaz, 2-3 kez','Turbo bulgusunun tekrarı; yüksek devirde basınç ve hava'],
 ['3','PSA kutusu boş bir kayıtta 2-3 sert hızlanma','Yük altında PID 0B ile C0 basınç alanının karşılaştırılması'],
 ['4','S1 + S2: bir gece bekledikten sonra soğuk kontak ve soğuk marş','Kızdırma (P1351), soğuk marş gerilimi, ısınma stratejisi'],
 ['5','Haftalık S3 sıcak rölanti taraması','Enjektör düzeltmeleri ve kodlarda değişim'],
 ['Usta','Turbo vakum hattı, elektrovalf, aktüatör çubuğu ve konum sensörü kontrolü; MAF soketi','Ölçümlerin işaret ettiği bileşenlerin fiziksel kontrolü']],
 [1.6*cm,8.2*cm,W-9.8*cm]))
s.append(P('Ek: Bu rapordaki değerler ne anlama geliyor',H2))
s.append(table([['Değer (blok)','Ne ölçüyor','Bu araçta görülen'],
 ['Turbo basıncı istenen (C0)','Beynin o anda hedeflediği manifold basıncı','Rölantide ~1000, tam gazda 2236 mbar\'a kadar'],
 ['Turbo basıncı (C0)','Manifolddaki mutlak basınç (atmosfer dahil)','830-960 mbar; atmosfer 895'],
 ['Turbo konum istenen / kopya (C3)','Değişken kanatlı turbonun hedef konumu / konum sensörü geri bildirimi','İstenen %0-100, kopya sabit %10,54'],
 ['Hava akışı istenen / ölçülen (CC)','Her silindirin bir emme zamanında aldığı taze hava','Rölanti 280-450, en fazla ~496 mg/strok'],
 ['Ray basıncı istenen / ölçülen (CC)','Common-rail yakıt hattı basıncı','260-950 bar, istenene çok yakın'],
 ['Enjekte edilen yakıt (C8)','Her enjeksiyonda verilen yakıt','Rölanti ~5-7, en fazla 34 mg/strok'],
 ['Enjektör debi düzeltmesi (C8)','Beynin her enjektöre uyguladığı yüzde düzeltme (100 = düzeltme yok)','%90-107'],
 ['EGR istenen / kopya (C3)','Egzoz gazı geri dönüş valfinin hedef ve ölçülen açıklığı','Birbirini takip ediyor'],
 ['By-pass valfi (C3)','Soğutma devresindeki by-pass valfine verilen açma oranı','Soğukta %96, sıcakta %4'],
 ['Akü (C0) / kontak beslemesi (C6)','Beynin gördüğü akü ve kontak gerilimi','Dinlenme 12,43 V, şarj 14,0-14,5 V'],
 ['Atmosfer basıncı (C6)','Beynin içindeki basınç sensörü','894,6 mbar (Ankara rakımı)'],
 ['Pedal (C6)','Gaz pedalı konumu','%0-100']],
 [4.2*cm,6.6*cm,W-10.8*cm]))
s.append(Spacer(1,8))
s.append(P('Kaynaklar: veri tanımları prototux/PSA-RE (SID803, KWP-PSA2000); ham veriler ve bloklar github.com/torzilla0/407canim deposundaki kayitlar/ klasöründe, değerlerin tam listesi veri_sozlugu.md dosyasında.',SM))
merged=[]
i=0
while i<len(s):
    x=s[i]
    if isinstance(x,Paragraph) and x.style.name in ('h2','h3') and i+1<len(s):
        grp=[x]; j=i+1
        while j<len(s) and isinstance(s[j],Paragraph) and s[j].style.name in ('h2','h3'):
            grp.append(s[j]); j+=1
        if j<len(s): grp.append(s[j]); j+=1
        merged.append(KeepTogether(grp)); i=j
    else:
        merged.append(x); i+=1
doc.build(merged)
print('ok')
