import yaml, glob, os, re, sys
LIDS = '/home/claude/prototux/psa-re/diag/AEE2004.full/CMM/HDI_SID803/lids'
RAPOR = '/home/claude/407canim/kayitlar/2026-12-17/rapor_20261217_192231.txt'
OUT = '/home/claude/407canim/veri_sozlugu.md'

TR = {
 'C0': {'ENGINE_SPEED':'Motor devri','BATTERY_VOLTAGE':'Akü voltajı','TURBO_PRESSURE_REFERENCE_VALUE':'Beynin istediği turbo (emme manifoldu) basıncı',
        'INLET_MANIFOLD_AIR_TEMPERATURE':'Emme manifoldu hava sıcaklığı','COOLANT_TEMPERATURE':'Motor suyu sıcaklığı',
        'TEMPERATURE_AIR_CORRIGEE':'Düzeltilmiş hava sıcaklığı (beynin hesapta kullandığı)','TURBO_PRESSURE':'Ölçülen turbo (manifold) basıncı, mutlak',
        'INJECTOR_PROGRAMMING_2':'Enjektör programlama durumu (anlamı belirsiz)'},
 'C3': {'ENGINE_SPEED':'Motor devri','V_1_SENSORS_SUPPLY_VOLTAGE':'Sensör besleme voltajı 1 (5 V olmalı)','V_2_SENSORS_SUPPLY_VOLTAGE':'Sensör besleme voltajı 2 (5 V olmalı)',
        'EXHAUST_GAS_RECYCLING_VALVE_POSITION_SETTING':'EGR valfi istenen konum','EXHAUST_GAS_RECYCLING_VALVE_POSITION_COPY':'EGR valfi ölçülen konum (kopya)',
        'AIR_CONDITIONING_AUTHORISATION':'Klimaya izin durumu','AIR_CONDITIONING_THERMOSTAT_INPUT':'Klima termostat girişi','GEAR':'Vites bilgisi',
        'REFRIGERANT_CIRCUIT_PRESSURE':'Klima gaz basıncı','OPENING_CYCLIC_RATIO_TURBO_PRESSURE_SOLENOID':'Turbo vakum valfine giden sinyal (açma oranı)',
        'OPENING_CYCLIC_RATIO_INLET_AIR_HEATER_THROTTLE':'Emme havası ısıtıcı kelebeği valf sinyali','TURBO_POSITION_REFERENCE_VALUE':'Turbo kanat konumu, istenen',
        'TURBO_POSITION_REPEAT':'Turbo kanat konumu, ölçülen (kopya; ölçeği farklı, -100..+100)','COOLING_CIRCUIT_DEGAS_SOLENOID_VALVE':'Soğutma devresi hava alma valfi',
        'OPENING_CYCLIC_RATIO_COOLING_CIRCUIT_BYPASS':'Soğutma by-pass valfi açma oranı (P1598 ile ilgili)','CLUTCH_PEDAL_2':'Debriyaj pedalı'},
 'C4': {'ENGINE_SPEED':'Motor devri','SUPPLY_RELAY_CONTROL':'Ana besleme rölesi','VEHICLE_SPEED':'Araç hızı','GEARBOX_RATIO':'Vites oranı / takılı vites',
        'VEHICLE_SPEED_CURBING':'Hız sınırlayıcı durumu'},
 'C5': {'COOLING_FAN_RELAY':'Fan rölesi','COOLING_FAN_SPEED':'Fan hızı'},
 'C6': {'IGNITION_POSITIVE_VOLTAGE':'Kontak (+) voltajı','ENGINE_COOLANT_TEMPERATURE':'Motor suyu sıcaklığı','AIR_TEMPERATURE_AIR_FLOW_SENSOR':'MAF sensöründeki hava sıcaklığı (P0113 bunu ölçer)',
        'FUEL_TEMPERATURE':'Yakıt sıcaklığı','ATMOSPHERIC_PRESSURE':'Atmosfer basıncı (rakıma bağlı)','ACCELERATOR_PEDAL_POSITION':'Gaz pedalı konumu','STIFF_SPOT':'Pedalda sert nokta (hız sınırlayıcı; P1614/P1644)'},
 'C8': {'MEASURED_INJECTED_FLOW':'Enjekte edilen yakıt miktarı (strok başına)','PRE_INJECTION_ADVANCE':'Ön enjeksiyon avansı','MAIN_INJECTION_ADVANCE':'Ana enjeksiyon avansı',
        'INJECTOR_VOLTAGE':'Enjektör sürme voltajı','CYLINDER_INJECTOR_4_FLOW_CORRECTION':'4. silindir enjektör düzeltmesi','CYLINDER_INJECTOR_2_FLOW_CORRECTION':'2. silindir enjektör düzeltmesi',
        'CYLINDER_INJECTOR_1_FLOW_CORRECTION':'1. silindir enjektör düzeltmesi','CYLINDER_INJECTOR_3_FLOW_CORRECTION':'3. silindir enjektör düzeltmesi',
        'PRESSURE_REGULATOR_OCR':'Ray basınç regülatörü sinyali (açma oranı)','FLOW_REGULATOR_OCR':'Yakıt pompası debi regülatörü sinyali',
        'OPENING_CYCLIC_RATIO_EXHAUST_GAS_RECIRCULATION':'EGR kelebek valfi sinyali'},
 'CC': {'RPM_ENGINE_B':'Motor devri (ikinci kaynak)','REFERENCE_FUEL_PRESSURE':'Ray yakıt basıncı, istenen','MEASURED_FUEL_PRESSURE':'Ray yakıt basıncı, ölçülen',
        'AIR_FLOW_REFERENCE_VALUE':'Hava akışı, istenen (strok başına)','MEASURED_AIR_FLOW':'Hava akışı, MAF ile ölçülen (strok başına; P0102 ile ilgili)',
        'INJECTION_TIME':'Enjeksiyon süresi','CAMSHAFT_CRANKSHAFT_SYNCHRONISATION':'Eksantrik-krank senkronu (1 = tamam)'},
 'CA': {'ENGINE_SPEED':'Motor devri','PARTICLE_FILTER_SOOT_LOAD':'Partikül filtresi is yükü','STATUS_REGENERATION':'Rejenerasyon durumu','TEMPERATURE_UPSTREAM_CATALYST':'Katalizör öncesi sıcaklık',
        'CAT_CONVERTER_DOWNSTREAM_TEMPERATURE':'Katalizör sonrası sıcaklık','EXHAUST_DIFFERENTIAL_PRESSURE':'Egzoz fark basıncı (filtre önü-arkası)','AIR_TEMPERATURE_AIR_FLOW_SENSOR':'MAF hava sıcaklığı',
        'TOTAL_QUANTITY_ADDITIVE':'Toplam katkı (Eolys) miktarı','ACTIVATION_POWER_CONSUMING_EQUIPMENT':'Yük bindiren tüketicilerin devreye alınması','AIR_FLOW_VOLUME':'Hava hacim debisi',
        'STYLE_OF_DRIVING':'Sürüş tarzı sınıfı','DISTANCE_TRAVELLED_SINCE_LAST_REGENERATION':'Son rejenerasyondan beri yol'},
 '80': {'PSA_PART_NUMBER':'PSA parça numarası','SUPPLIER':'Üretici kodu','ADDITIONAL_REFERENCE':'Ek referans','MESSAGING_INDEX':'Mesajlaşma indeksi'},
 'B0': {'CONTROL_UNIT_CONDITION':'Beyin durumu','STATUS_CODED_ENGINE_IMMOBILISER_PROGRAMMING':'İmmobilizer programlama durumu','PROBLEMS_DETECTED_DURING_TRANSMISSION_UNLOCKING':'Kilit açma kodu iletim hataları','APP':'(anlamı belirsiz)'},
 'FE': {'MP_DATE_FAB':'Üretim tarihi kodu','SOFTWARE_EDITION':'Yazılım sürümü','NB':'(anlamı belirsiz)','SOFTWARE_REFERENCE':'Yazılım referansı'},
 'FF': {'PRINCIPAL_BRAKE_PEDAL':'Fren pedalı ana kontak','REDUNDANT_BRAKE_PEDAL':'Fren pedalı yedek kontak','OPENING_CYCLIC_RATIO_EXHAUST_GAS_RECIRCULATION':'EGR valf sinyali',
        'PRE_POST_HEATING_RELAY':'Kızdırma rölesi','AIR_CONDITIONING_CUT_REQUEST':'Klima kesme isteği'},
 'D1': {'TOTAL_QUANTITY_ADDITIVE_INJECTED_INTO_PARTICLE':'Filtreye enjekte edilen toplam katkı'},
}
for k in ['PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_TOWN','PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_TOWN_2','PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_TOWN_3',
          'PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_MAIN','PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_MOTORWAY','POURCENT_DRIVING_MOTORWAY_SEV_LAST_HOUR',
          'PERCENTAGE_DRIVING_DONE_TOWN_SEVERE','PERCENTAGE_DRIVING_DONE_TOWN_AVERAGE','PERCENTAGE_DRIVING_DONE_TOWN_FAST','PERCENTAGE_DRIVING_DONE_MAIN_ROAD',
          'PERCENTAGE_DRIVING_DONE_MOTORWAY','PERCENTAGE_MOTORWAY_DRIVING_DURING_LAST_6_HOURS']:
    TR['CA'][k] = 'Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi)'
for k in ['DISTANCE_TRAVELLED_SINCE_PARTICLE_FILTER_WAS','DEGREE_PARTICLE_FILTER_SOOT_CLOGGING','DISTANCE_REMAINING_UNTIL_PARTICLE_FILTER',
          'THEORETICAL_DISTANCE_REMAINING_BEFORE','AVERAGE_MILEAGE_5_LAST_REGENERATION_MANOEUVRES','PARTICLE_FILTER_LOAD_STATE','PARTICLE_FILTER_REGENERATION_POSSIBILITY']:
    TR['CA'][k] = 'Partikül filtresi bakım/rejenerasyon bilgisi'

NOTE = {
 ('C0','ENGINE_SPEED'):'Doğrulandı: standart PID 0C ile aynı',
 ('C0','BATTERY_VOLTAGE'):'Doğrulandı: ATRV ile aynı',
 ('C0','COOLANT_TEMPERATURE'):'Doğrulandı: standart PID 05 ile aynı',
 ('C6','ATMOSPHERIC_PRESSURE'):'Doğrulandı: Ankara rakımına uyuyor',
 ('CC','MEASURED_FUEL_PRESSURE'):'Doğrulandı: standart PID 23 ile yakın',
 ('CC','MEASURED_AIR_FLOW'):'Doğrulandı: standart PID 10 (g/s) ile tutarlı',
 ('C8','CYLINDER_INJECTOR_1_FLOW_CORRECTION'):'FAPLite ile tutarlı',
 ('C3','TURBO_POSITION_REPEAT'):'İstenenle aynı ölçekte değil, doğrudan karşılaştırma yapma',
 ('C3','REFRIGERANT_CIRCUIT_PRESSURE'):'FAPLite formülüyle aynı',
}
DUBIOUS_LIDS = {'FF':'Bütün baytlar FF geliyor; değerler anlamsız', 'CA':'Araçta partikül filtresi olmayabilir; filtre ve sürüş yüzdesi alanları şüpheli (hepsi aynı ham değer). Katalizör sonrası 100.4 °C ve egzoz fark basıncı ~1108 mbar, internetteki başka bir SID803A raporunda da birebir aynı; bunlar büyük ihtimalle sabit varsayılan değer',
                'A0':'Konfigürasyon bitleri; ham kod olarak tutuluyor, anlamları doğrulanmadı', 'D1':'Çoğu alan tanımsız'}

# rapor ornek degerleri
sample = {}
cur = None
for line in open(RAPOR, encoding='utf-8'):
    m = re.match(r'\[21 ([0-9A-F]{2})\]', line)
    if m: cur = m.group(1); continue
    m = re.match(r'\s+([A-Z0-9_]+) = (.*)$', line)
    if m and cur: sample[(cur, m.group(1))] = m.group(2).strip()

CADENCE = {'C0':'her satır','CC':'her satır','C3':'her satır','C6':'her satır','C4':'her satır','C8':'3 satırda bir','CA':'20 satırda bir','C5':'20 satırda bir','B0':'20 satırda bir','FF':'20 satırda bir'}
TITLE = {'C0':'Motor temel değerleri ve turbo basıncı','C3':'EGR, turbo konumu, klima, sensör beslemesi','C4':'Hız ve vites','C5':'Fan','C6':'Sıcaklıklar, atmosfer, gaz pedalı',
         'C8':'Enjeksiyon ve enjektör düzeltmeleri','CC':'Ray basıncı ve hava akışı','CA':'Partikül filtresi ve sürüş istatistiği','80':'Beyin kimliği','A0':'Araç konfigürasyonu',
         'B0':'İmmobilizer','FE':'Yazılım bilgisi','FF':'Fren, kızdırma, klima kesme','D1':'Katkı/filtre ham verisi','87':'Arıza anı kaydı (bu araçta cevap yok)','82':'(bu araçta cevap yok)','CF':'Servis geçmişi (bu araçta cevap yok)'}
ORDER = ['C0','CC','C3','C6','C4','C8','C5','CA','FF','B0','80','FE','A0','D1','87','82','CF']

def formula(v):
    t = v.get('type'); f = v.get('factor'); o = v.get('offset')
    if t in ('bool','enum','bytes','bcd'): return t
    s = 'ham'
    if f not in (None,1): s += f' × {f}'
    if o: s += f' {"+" if o>0 else "−"} {abs(o)}'
    return s

out = []
w = out.append
w('# Veri sözlüğü: Peugeot 407 2.0 HDi, Siemens SID803')
w('')
w('Aracın verdiği her değerin ne olduğu, nasıl hesaplandığı ve bizim araçta ilk okunan değeri. Kaynak: PSA-RE (prototux/PSA-RE, Apache 2.0) ve 17 Aralık 2026 ölçümleri. Örnek değerler rölantide, motor 66 °C iken (rapor_20261217_192231).')
w('')
w('**Okuma:** `21 <blok>` isteği, cevap `61 <blok> ...`. "Bayt" numarası blok kodundan sonraki ilk bayt 1 olacak şekilde sayılır. Uygulamadaki CSV sütun adı `<blok>_<parametre>_<birim>` biçiminde.')
w('')
w('**Durum işaretleri:** "Doğrulandı" = başka bir kaynakla (standart PID, ATRV, FAPLite) karşılaştırıldı ve tuttu. İşaretsiz = formül PSA-RE\'den, makul görünüyor ama ayrıca doğrulanmadı.')
w('')
w('## Standart OBD (mod 01)')
w('')
w('| PID | Anlamı | Birim | Örnek | Not |')
w('|---|---|---|---|---|')
for row in [('04','Hesaplanan motor yükü','%','16.08',''),('05','Motor suyu sıcaklığı','°C','65',''),('0B','Emme manifoldu mutlak basıncı','kPa','88',''),
            ('0C','Motor devri','rpm','782',''),('0D','Araç hızı','km/h','0',''),('0F','Emme havası sıcaklığı','°C','30',''),('10','Hava akışı (MAF)','g/s','11.48',''),
            ('1C','Aracın OBD standardı','kod','06','6 = EOBD (Avrupa)'),('21','Arıza lambası yanarken gidilen yol','km','0',''),('23','Ray yakıt basıncı','kPa','25330','253 bar'),
            ('01','Arıza lambası ve hazırlık testleri','ham','06068000','6 kayıtlı kod, lamba sönük')]:
    w('| ' + ' | '.join(row) + ' |')
w('')
w('PSA kaydında (K-line) standart PID\'ler okunmuyor; aynı bilgiler PSA bloklarında daha ayrıntılı var.')
w('')
w('## PSA blokları (21 xx)')
for lid in ORDER:
    f = os.path.join(LIDS, lid + '.yml')
    if not os.path.exists(f): continue
    d = yaml.safe_load(open(f)); params = d.get('params') or {}
    w('')
    w(f'### {lid}: {TITLE.get(lid, "")}')
    w('')
    meta = []
    if lid in CADENCE: meta.append(f'Kayıtta okuma sıklığı: {CADENCE[lid]}.')
    if lid in DUBIOUS_LIDS: meta.append(DUBIOUS_LIDS[lid] + '.')
    if meta: w(' '.join(meta)); w('')
    w('| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |')
    w('|---|---|---|---|---|---|---|')
    for k, v in params.items():
        tr = TR.get(lid, {}).get(k) or (v.get('comment') or {}).get('en', '') or '(tanımsız)'
        ex = sample.get((lid, k), '')
        unit = v.get('units', '') or ''
        if unit and ex.endswith(unit): ex = ex[: -len(unit)].strip()
        note = NOTE.get((lid, k), '')
        if lid == 'C8' and 'FLOW_CORRECTION' in k and not note: note = 'FAPLite ile tutarlı'
        w(f'| `{k}` | {tr} | {v.get("bits")} | {formula(v)} | {unit} | {ex} | {note} |')
w('')
w('## Tanımı olmayan bloklar (ham hex kaydediliyor)')
w('')
w('Bu bloklar bizim araçta cevap veriyor ama PSA-RE\'de anlamları yok. Kayıtta `<blok>_ham_hex` sütunu olarak tutuluyor; farklı durumlarda nasıl değiştiklerine bakarak çözülebilirler.')
w('')
w('| Blok | Örnek cevap | Gözlem |')
w('|---|---|---|')
for lid, ex, obs in [('C7','61C7187D9D757D0530FF0000040000000001','Canlı değişiyor; ilk bayt 18 = devir (C0 ile aynı başlangıç). Her satırda kaydediliyor.'),
                     ('8A','618A00270000FFFFFFFF00000000FFFFFFFFFFFFFFFF','Sabit görünüyor'),
                     ('E1','61E1','Boş cevap'),
                     ('F0','61F000000000042E0D0A04014B03000D0A04FEFFFFFF01568149','Kimlik/tarih benzeri; FE ile ortak baytlar var'),
                     ('F1','61F1FFFF...5C5C26','Büyük kısmı FF')]:
    w(f'| {lid} | `{ex}` | {obs} |')
w('')
w('## Arıza kodu durum baytı')
w('')
w('`17 FF 00` cevabında her kodun ardından bir durum baytı geliyor (bizde 13 ve 28). PSA\'daki anlamı doğrulanmadı; ham değer kaydediliyor.')
open(OUT, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out), 'satir')
