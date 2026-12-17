# Veri sözlüğü: Peugeot 407 2.0 HDi, Siemens SID803

Aracın verdiği her değerin ne olduğu, nasıl hesaplandığı ve bizim araçta ilk okunan değeri. Kaynak: PSA-RE (prototux/PSA-RE, Apache 2.0) ve 17 Aralık 2026 ölçümleri. Örnek değerler rölantide, motor 66 °C iken (rapor_20261217_192231).

**Okuma:** `21 <blok>` isteği, cevap `61 <blok> ...`. "Bayt" numarası blok kodundan sonraki ilk bayt 1 olacak şekilde sayılır. Uygulamadaki CSV sütun adı `<blok>_<parametre>_<birim>` biçiminde.

**Durum işaretleri:** "Doğrulandı" = başka bir kaynakla (standart PID, ATRV, FAPLite) karşılaştırıldı ve tuttu. İşaretsiz = formül PSA-RE'den, makul görünüyor ama ayrıca doğrulanmadı.

## Standart OBD (mod 01)

| PID | Anlamı | Birim | Örnek | Not |
|---|---|---|---|---|
| 04 | Hesaplanan motor yükü | % | 16.08 |  |
| 05 | Motor suyu sıcaklığı | °C | 65 |  |
| 0B | Emme manifoldu mutlak basıncı | kPa | 88 |  |
| 0C | Motor devri | rpm | 782 |  |
| 0D | Araç hızı | km/h | 0 |  |
| 0F | Emme havası sıcaklığı | °C | 30 |  |
| 10 | Hava akışı (MAF) | g/s | 11.48 |  |
| 1C | Aracın OBD standardı | kod | 06 | 6 = EOBD (Avrupa) |
| 21 | Arıza lambası yanarken gidilen yol | km | 0 |  |
| 23 | Ray yakıt basıncı | kPa | 25330 | 253 bar |
| 01 | Arıza lambası ve hazırlık testleri | ham | 06068000 | 6 kayıtlı kod, lamba sönük |

PSA kaydında (K-line) standart PID'ler okunmuyor; aynı bilgiler PSA bloklarında daha ayrıntılı var.

## PSA blokları (21 xx)

### C0: Motor temel değerleri ve turbo basıncı

Kayıtta okuma sıklığı: her satır.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `ENGINE_SPEED` | Motor devri | 1.7-1.0 | ham × 32 | rpm | 768.00 | Doğrulandı: standart PID 0C ile aynı |
| `BATTERY_VOLTAGE` | Akü voltajı | 2.7-2.0 | ham × 0.113 | V | 14.24 | Doğrulandı: ATRV ile aynı |
| `TURBO_PRESSURE_REFERENCE_VALUE` | Beynin istediği turbo (emme manifoldu) basıncı | 8.7-8.0 | ham × 21.3 | mbar | 1001.10 |  |
| `INLET_MANIFOLD_AIR_TEMPERATURE` | Emme manifoldu hava sıcaklığı | 9.7-9.0 | ham − 40 | °C | 25 |  |
| `COOLANT_TEMPERATURE` | Motor suyu sıcaklığı | 10.7-10.0 | ham − 40 | °C | 66 | Doğrulandı: standart PID 05 ile aynı |
| `TEMPERATURE_AIR_CORRIGEE` | Düzeltilmiş hava sıcaklığı (beynin hesapta kullandığı) | 12.7-12.0 | ham − 40 |  | 30 |  |
| `TURBO_PRESSURE` | Ölçülen turbo (manifold) basıncı, mutlak | 15.7-15.0 | ham × 21.309 | mbar | 873.67 |  |
| `INJECTOR_PROGRAMMING_2` | Enjektör programlama durumu (anlamı belirsiz) | 16.7-16.0 | ham |  |  |  |

### CC: Ray basıncı ve hava akışı

Kayıtta okuma sıklığı: her satır.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `RPM_ENGINE_B` | Motor devri (ikinci kaynak) | 1.7-1.0 | ham × 32 |  | 768.00 |  |
| `REFERENCE_FUEL_PRESSURE` | Ray yakıt basıncı, istenen | 5.7-5.0 | ham × 7.84 | bar | 258.72 |  |
| `MEASURED_FUEL_PRESSURE` | Ray yakıt basıncı, ölçülen | 6.7-6.0 | ham × 7.84 | bar | 258.72 | Doğrulandı: standart PID 23 ile yakın |
| `AIR_FLOW_REFERENCE_VALUE` | Hava akışı, istenen (strok başına) | 7.7-7.0 | ham × 5.45 | mg/stroke | 561.35 |  |
| `MEASURED_AIR_FLOW` | Hava akışı, MAF ile ölçülen (strok başına; P0102 ile ilgili) | 8.7-8.0 | ham × 5.45 | mg/stroke | 436.00 | Doğrulandı: standart PID 10 (g/s) ile tutarlı |
| `INJECTION_TIME` | Enjeksiyon süresi | 11.7-11.0 | ham × 1.1028 | ms | 6.62 |  |
| `CAMSHAFT_CRANKSHAFT_SYNCHRONISATION` | Eksantrik-krank senkronu (1 = tamam) | 13.4 | bool |  | 1 |  |

### C3: EGR, turbo konumu, klima, sensör beslemesi

Kayıtta okuma sıklığı: her satır.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `ENGINE_SPEED` | Motor devri | 1.7-1.0 | ham × 32 | rpm | 768.00 |  |
| `V_1_SENSORS_SUPPLY_VOLTAGE` | Sensör besleme voltajı 1 (5 V olmalı) | 6.7-6.0 | ham × 0.039 | V | 4.95 |  |
| `V_2_SENSORS_SUPPLY_VOLTAGE` | Sensör besleme voltajı 2 (5 V olmalı) | 7.7-7.0 | ham × 0.039 | V | 4.95 |  |
| `EXHAUST_GAS_RECYCLING_VALVE_POSITION_SETTING` | EGR valfi istenen konum | 16.7-16.0 | ham × 0.392 | % | 0.00 |  |
| `EXHAUST_GAS_RECYCLING_VALVE_POSITION_COPY` | EGR valfi ölçülen konum (kopya) | 17.7-17.0 | ham × 0.784 − 100 | % | 0.35 |  |
| `AIR_CONDITIONING_AUTHORISATION` | Klimaya izin durumu | 18.7-18.0 | enum |  | 0 |  |
| `AIR_CONDITIONING_THERMOSTAT_INPUT` | Klima termostat girişi | 19.0 | bool |  | 0 |  |
| `GEAR` | Vites bilgisi | 21.2-21.0 | ham |  | 0 |  |
| `REFRIGERANT_CIRCUIT_PRESSURE` | Klima gaz basıncı | 23.7-23.0 | ham × 0.1216 | bar | 4.13 | FAPLite formülüyle aynı |
| `OPENING_CYCLIC_RATIO_TURBO_PRESSURE_SOLENOID` | Turbo vakum valfine giden sinyal (açma oranı) | 26.7-26.0 | ham × 0.392 | % | 87.81 |  |
| `OPENING_CYCLIC_RATIO_INLET_AIR_HEATER_THROTTLE` | Emme havası ısıtıcı kelebeği valf sinyali | 27.7-27.0 | ham × 0.392 | % | 5.88 |  |
| `TURBO_POSITION_REFERENCE_VALUE` | Turbo kanat konumu, istenen | 28.7-28.0 | ham × 0.392 | % | 87.81 |  |
| `TURBO_POSITION_REPEAT` | Turbo kanat konumu, ölçülen (kopya; ölçeği farklı, -100..+100) | 29.7-29.0 | ham × 0.784 − 100 | % | 10.54 | İstenenle aynı ölçekte değil, doğrudan karşılaştırma yapma |
| `COOLING_CIRCUIT_DEGAS_SOLENOID_VALVE` | Soğutma devresi hava alma valfi | 30.7-30.0 | enum |  | 1 |  |
| `OPENING_CYCLIC_RATIO_COOLING_CIRCUIT_BYPASS` | Soğutma by-pass valfi açma oranı (P1598 ile ilgili) | 31.7-31.0 | ham × 0.3922 | % | 69.81 |  |
| `CLUTCH_PEDAL_2` | Debriyaj pedalı | 32.7-32.0 | ham |  |  |  |

### C6: Sıcaklıklar, atmosfer, gaz pedalı

Kayıtta okuma sıklığı: her satır.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `IGNITION_POSITIVE_VOLTAGE` | Kontak (+) voltajı | 4.7-4.0 | ham × 0.113 | V | 13.11 |  |
| `ENGINE_COOLANT_TEMPERATURE` | Motor suyu sıcaklığı | 5.7-5.0 | ham − 40 | °C | 66 |  |
| `AIR_TEMPERATURE_AIR_FLOW_SENSOR` | MAF sensöründeki hava sıcaklığı (P0113 bunu ölçer) | 6.7-6.0 | ham − 40 | °C | 30 |  |
| `FUEL_TEMPERATURE` | Yakıt sıcaklığı | 7.7-7.0 | ham − 40 | °C | 43 |  |
| `ATMOSPHERIC_PRESSURE` | Atmosfer basıncı (rakıma bağlı) | 8.7-8.0 | ham × 21.3 | mbar | 894.60 | Doğrulandı: Ankara rakımına uyuyor |
| `ACCELERATOR_PEDAL_POSITION` | Gaz pedalı konumu | 9.7-9.0 | ham × 0.3922 | % | 0.00 |  |
| `STIFF_SPOT` | Pedalda sert nokta (hız sınırlayıcı; P1614/P1644) | 10.0 | bool |  | 0 |  |

### C4: Hız ve vites

Kayıtta okuma sıklığı: her satır.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `ENGINE_SPEED` | Motor devri | 1.7-1.0 | ham × 32 | rpm | 768.00 |  |
| `SUPPLY_RELAY_CONTROL` | Ana besleme rölesi | 16.0 | bool |  | 1 |  |
| `VEHICLE_SPEED` | Araç hızı | 19.7-19.0 | ham | km/h | 0 |  |
| `GEARBOX_RATIO` | Vites oranı / takılı vites | 21.7-21.0 | enum |  | 0 |  |
| `VEHICLE_SPEED_CURBING` | Hız sınırlayıcı durumu | 24.1-24.0 | enum |  |  |  |

### C8: Enjeksiyon ve enjektör düzeltmeleri

Kayıtta okuma sıklığı: 3 satırda bir.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `MEASURED_INJECTED_FLOW` | Enjekte edilen yakıt miktarı (strok başına) | 4.7-4.0 | ham × 1.028 | mg/stroke | 5.14 |  |
| `PRE_INJECTION_ADVANCE` | Ön enjeksiyon avansı | 7.7-7.0 | ham × 1.412 − 120 | ° | 0.02 |  |
| `MAIN_INJECTION_ADVANCE` | Ana enjeksiyon avansı | 8.7-8.0 | ham × 1.412 − 120 | ° | 0.02 |  |
| `INJECTOR_VOLTAGE` | Enjektör sürme voltajı | 9.7-9.0 | ham × 0.378 | V | 59.72 |  |
| `CYLINDER_INJECTOR_4_FLOW_CORRECTION` | 4. silindir enjektör düzeltmesi | 11.7-11.0 | ham × 0.78 | % | 90.48 | FAPLite ile tutarlı |
| `CYLINDER_INJECTOR_2_FLOW_CORRECTION` | 2. silindir enjektör düzeltmesi | 12.7-12.0 | ham × 0.78 | % | 106.86 | FAPLite ile tutarlı |
| `CYLINDER_INJECTOR_1_FLOW_CORRECTION` | 1. silindir enjektör düzeltmesi | 13.7-13.0 | ham × 0.78 | % | 95.16 | FAPLite ile tutarlı |
| `CYLINDER_INJECTOR_3_FLOW_CORRECTION` | 3. silindir enjektör düzeltmesi | 14.7-14.0 | ham × 0.78 | % | 105.30 | FAPLite ile tutarlı |
| `PRESSURE_REGULATOR_OCR` | Ray basınç regülatörü sinyali (açma oranı) | 16.7-16.0 | ham × 0.4 | % | 17.20 |  |
| `FLOW_REGULATOR_OCR` | Yakıt pompası debi regülatörü sinyali | 17.7-17.0 | ham × 0.4 | % | 23.20 |  |
| `OPENING_CYCLIC_RATIO_EXHAUST_GAS_RECIRCULATION` | EGR kelebek valfi sinyali | 20.7-20.0 | ham × 0.4 | % | 10.00 |  |

### C5: Fan

Kayıtta okuma sıklığı: 20 satırda bir.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `COOLING_FAN_RELAY` | Fan rölesi | 7.0 | bool |  | 0 |  |
| `COOLING_FAN_SPEED` | Fan hızı | 8.7-8.0 | ham × 0.3922 | % | 0.00 |  |

### CA: Partikül filtresi ve sürüş istatistiği

Kayıtta okuma sıklığı: 20 satırda bir. Araçta partikül filtresi olmayabilir; filtre ve sürüş yüzdesi alanları şüpheli (hepsi aynı ham değer). Katalizör sonrası 100.4 °C ve egzoz fark basıncı ~1108 mbar, internetteki başka bir SID803A raporunda da birebir aynı; bunlar büyük ihtimalle sabit varsayılan değer.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `ENGINE_SPEED` | Motor devri | 1.7-1.0 | ham × 32 | rpm | 768.00 |  |
| `PARTICLE_FILTER_SOOT_LOAD` | Partikül filtresi is yükü | 3.7-3.0 | ham × 0.3922 | % | 0.00 |  |
| `STATUS_REGENERATION` | Rejenerasyon durumu | 4.7-4.0 | enum |  | 0 |  |
| `TEMPERATURE_UPSTREAM_CATALYST` | Katalizör öncesi sıcaklık | 5.7-5.0 | ham × 4.016 |  | 0.00 |  |
| `CAT_CONVERTER_DOWNSTREAM_TEMPERATURE` | Katalizör sonrası sıcaklık | 6.7-6.0 | ham × 4.016 | °C | 100.40 |  |
| `EXHAUST_DIFFERENTIAL_PRESSURE` | Egzoz fark basıncı (filtre önü-arkası) | 7.7-7.0 | ham × 21.31 | mbar | 1108.12 |  |
| `AIR_TEMPERATURE_AIR_FLOW_SENSOR` | MAF hava sıcaklığı | 8.7-8.0 | ham − 40 | °C | 30 |  |
| `TOTAL_QUANTITY_ADDITIVE` | Toplam katkı (Eolys) miktarı | 9.7-9.0 | ham × 4.016 | g | 0.00 |  |
| `ACTIVATION_POWER_CONSUMING_EQUIPMENT` | Yük bindiren tüketicilerin devreye alınması | 10.7-10.0 | enum |  | 0 |  |
| `AIR_FLOW_VOLUME` | Hava hacim debisi | 11.7-11.0 | ham × 12.85 | M3/h | 0.00 |  |
| `STYLE_OF_DRIVING` | Sürüş tarzı sınıfı | 18.7-18.0 | enum |  | 0 |  |
| `DISTANCE_TRAVELLED_SINCE_LAST_REGENERATION` | Son rejenerasyondan beri yol | 19.7-19.0 | ham × 25.7 | km | 0.00 |  |
| `PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_TOWN` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 21.7-21.0 | ham × 0.7813 | % | 0.00 |  |
| `PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_TOWN_2` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 22.7-22.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_TOWN_3` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 23.7-23.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_MAIN` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 24.7-24.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_DRIVING_DURING_PREVIOUS_HOUR_MOTORWAY` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 25.7-25.0 | ham × 0.7813 | % | 19.53 |  |
| `POURCENT_DRIVING_MOTORWAY_SEV_LAST_HOUR` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 26.7-26.0 | ham × 0.7843 |  | 19.61 |  |
| `PERCENTAGE_DRIVING_DONE_TOWN_SEVERE` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 27.7-27.0 | ham × 0.7813 | % | 0.00 |  |
| `PERCENTAGE_DRIVING_DONE_TOWN_AVERAGE` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 28.7-28.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_DRIVING_DONE_TOWN_FAST` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 29.7-29.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_DRIVING_DONE_MAIN_ROAD` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 30.7-30.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_DRIVING_DONE_MOTORWAY` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 31.7-31.0 | ham × 0.7813 | % | 19.53 |  |
| `PERCENTAGE_MOTORWAY_DRIVING_DURING_LAST_6_HOURS` | Sürüş tipi istatistiği (şehir/yol/otoyol yüzdesi) | 32.7-32.0 | ham × 0.7843 | % | 19.61 |  |
| `DISTANCE_TRAVELLED_SINCE_PARTICLE_FILTER_WAS` | Partikül filtresi bakım/rejenerasyon bilgisi | 33.7-34.0 | ham × 1.5259 | km | 0.00 |  |
| `DEGREE_PARTICLE_FILTER_SOOT_CLOGGING` | Partikül filtresi bakım/rejenerasyon bilgisi | 35.7-35.0 | ham × 0.7813 | % | 0.00 |  |
| `DISTANCE_REMAINING_UNTIL_PARTICLE_FILTER` | Partikül filtresi bakım/rejenerasyon bilgisi | 36.7-37.0 | ham × 4.5777 | km | 0.00 |  |
| `THEORETICAL_DISTANCE_REMAINING_BEFORE` | Partikül filtresi bakım/rejenerasyon bilgisi | 38.7-39.0 | ham × 4.5777 | km | 0.00 |  |
| `AVERAGE_MILEAGE_5_LAST_REGENERATION_MANOEUVRES` | Partikül filtresi bakım/rejenerasyon bilgisi | 40.7-40.0 | ham × 19.61 | km | 3000.33 |  |
| `PARTICLE_FILTER_LOAD_STATE` | Partikül filtresi bakım/rejenerasyon bilgisi | 41.7-41.0 | enum |  | 0 |  |
| `PARTICLE_FILTER_REGENERATION_POSSIBILITY` | Partikül filtresi bakım/rejenerasyon bilgisi | 42.7-42.0 | enum |  | 0 |  |

### FF: Fren, kızdırma, klima kesme

Kayıtta okuma sıklığı: 20 satırda bir. Bütün baytlar FF geliyor; değerler anlamsız.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `PRINCIPAL_BRAKE_PEDAL` | Fren pedalı ana kontak | 12.0 | bool |  | 1 |  |
| `REDUNDANT_BRAKE_PEDAL` | Fren pedalı yedek kontak | 13.0 | bool |  | 1 |  |
| `OPENING_CYCLIC_RATIO_EXHAUST_GAS_RECIRCULATION` | EGR valf sinyali | 14.7-14.0 | ham × 0.4 | % | 102.00 |  |
| `PRE_POST_HEATING_RELAY` | Kızdırma rölesi | 15.0 | bool |  | 1 |  |
| `AIR_CONDITIONING_CUT_REQUEST` | Klima kesme isteği | 16.0 | bool |  | 1 |  |

### B0: İmmobilizer

Kayıtta okuma sıklığı: 20 satırda bir.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `CONTROL_UNIT_CONDITION` | Beyin durumu | 1.7-1.0 | enum |  | 0 |  |
| `STATUS_CODED_ENGINE_IMMOBILISER_PROGRAMMING` | İmmobilizer programlama durumu | 2.7-2.0 | enum |  | 4 |  |
| `PROBLEMS_DETECTED_DURING_TRANSMISSION_UNLOCKING` | Kilit açma kodu iletim hataları | 3.7-3.0 | enum |  | 0 |  |
| `APP` | (anlamı belirsiz) | 4.7-4.0 | ham |  | 1 |  |

### 80: Beyin kimliği

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `PSA_PART_NUMBER` | PSA parça numarası | 1.7-5.0 | bytes |  | 9655041480 |  |
| `SUPPLIER` | Üretici kodu | 6.7-7.0 | enum |  | 4 |  |
| `ADDITIONAL_REFERENCE` | Ek referans | 8.7-12.0 | bytes |  | 9655041480 |  |
| `MESSAGING_INDEX` | Mesajlaşma indeksi | 17.7-17.0 | ham |  | 2 |  |

### FE: Yazılım bilgisi

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `MP_DATE_FAB` | Üretim tarihi kodu | 7.7-9.0 | ham |  | 854532 |  |
| `SOFTWARE_EDITION` | Yazılım sürümü | 12.7-13.0 | ham |  | 772 |  |
| `NB` | (anlamı belirsiz) | 21.7-21.0 | ham |  | 2 |  |
| `SOFTWARE_REFERENCE` | Yazılım referansı | 22.7-24.0 | bcd |  | 636108 |  |

### A0: Araç konfigürasyonu

Konfigürasyon bitleri; ham kod olarak tutuluyor, anlamları doğrulanmadı.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `ID_TLCD` | (tanımsız) | 1.7-1.0 | enum |  | 2 |  |
| `OPTION_PRESENT_REF_ENGINE` | (tanımsız) | 2.7-2.0 | enum |  | 199 |  |
| `OPTION_PRESENT_PRESSURE_AC` | (tanımsız) | 3.7-3.0 | enum |  | 240 |  |
| `OPTION_PRESENT_GEARBOX` | (tanımsız) | 4.7-4.0 | enum |  | 228 |  |
| `OPTION_PRESENT_ALT` | (tanımsız) | 5.7-5.0 | enum |  | 255 |  |
| `OPTION_PRESENT_INJECTION` | (tanımsız) | 6.7-6.0 | enum |  | 248 |  |
| `OPTION_PRESENT_CARRO` | (tanımsız) | 7.7-7.0 | enum |  | 0 |  |
| `OPTION_PRESENT_CHAFF_ADDITIVE` | (tanımsız) | 8.7-8.0 | enum |  | 193 |  |
| `OPTION_ESP` | (tanımsız) | 9.0 | bool |  | 0 |  |
| `OPTION_CRUISE_CONTROL_1` | (tanımsız) | 9.1 | bool |  | 0 |  |
| `OPTION_BSI` | (tanımsız) | 9.3-9.2 | enum |  | 2 |  |
| `OPTION_GEARBOX` | (tanımsız) | 9.5-9.4 | enum |  | 2 |  |
| `OPTION_RES1` | (tanımsız) | 9.7-9.6 | enum |  | 2 |  |
| `OPTION_ABS` | (tanımsız) | 10.2 | bool |  | 1 |  |
| `OPTION_EMBR` | (tanımsız) | 10.3 | bool |  | 1 |  |
| `OPTION_SPEED_LIMITER` | (tanımsız) | 10.4 | bool |  | 0 |  |
| `OPTION_CRUISE_CONTROL_2` | (tanımsız) | 10.5 | bool |  | 1 |  |
| `OPTION_DAMP` | (tanımsız) | 10.6 | bool |  | 1 |  |
| `ENGINE_COOLING_MANAGEMENT` | Engine cooling management | 11.7-11.0 | enum |  | 223 |  |
| `AIR_CONDITIONING_PRESSURE_SENSOR` | Air conditioning pressure sensor | 12.7-12.0 | enum |  | 247 |  |
| `GEARBOX` | Gearbox | 13.7-13.0 | enum |  | 239 |  |
| `ASSOCIATED_ALTERNATOR_CLASS` | Associated alternator class | 14.7-14.0 | enum |  | 255 |  |
| `CONFIGURATION_INJECTOR_CLASS` | Configuration of the injector class | 15.7-15.0 | enum |  | 253 |  |
| `BODYWORK` | Bodywork | 16.7-16.0 | enum |  | 253 |  |
| `ADDITIONAL_HEATING` | Additional heating | 17.7-17.0 | enum |  | 239 |  |
| `STABILITY_CONTROL_ESP` | Stability control (ESP) | 18.0 | bool |  | 0 |  |
| `CRUISE_CONTROL_RVV1_WITHOUT_SPEED_LIMITER` | Cruise control (RVV1) without speed limiter | 18.1 | bool |  | 0 |  |
| `BUILT_SYSTEMS_INTERFACE_BSI` | Built-in Systems Interface (BSI) | 18.3-18.2 | enum |  | 2 |  |
| `CONNECTION_AUTOMATIC_GEARBOX` | Connection with the automatic gearbox | 18.5-18.4 | enum |  | 2 |  |
| `OPTION_RES1_2` | (tanımsız) | 18.7-18.6 | enum |  | 3 |  |
| `ABS` | ABS | 19.2 | bool |  | 1 |  |
| `CLUTCH_SWITCH` | Clutch switch | 19.3 | bool |  | 1 |  |
| `VEHICLE_SPEED_LIMITATION` | Vehicle speed limitation | 19.4 | bool |  | 1 |  |
| `CRUISE_CONTROL` | Cruise control | 19.5 | bool |  | 1 |  |
| `STARTING_AND_SWITCHING_OFF_ENGINE_CONTROLLED` | Starting and switching off of the engine controlled | 19.6 | bool |  | 1 |  |
| `CONFIGURATION_LOCATION` | Configuration location | 20.7-20.0 | enum |  | 5 |  |
| `EQUIPMENT_SIGNATURE` | Equipment signature | 21.7-23.0 | ham |  | 131072 |  |
| `CONFIGURATION_NUMBER` | Configuration number | 24.7-24.0 | ham | V | 1 |  |

### D1: Katkı/filtre ham verisi

Çoğu alan tanımsız.

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `DATA_03_62` | (tanımsız) | 1.7-60.0 | bytes |  |  |  |
| `TOTAL_QUANTITY_ADDITIVE_INJECTED_INTO_PARTICLE` | Filtreye enjekte edilen toplam katkı | 61.7-63.0 | ham × 0.001 | g |  |  |
| `DATA_66_68` | (tanımsız) | 64.7-66.0 | ham |  |  |  |

### 87: Arıza anı kaydı (bu araçta cevap yok)

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `DTC_CODE` | (tanımsız) | 2.7-3.0 | ham |  |  |  |
| `DTC_RANG` | (tanımsız) | 1.7-1.0 | ham |  |  |  |
| `ENGINE_SPEED` | Engine speed | 14.7-14.0 | ham × 32 | rpm |  |  |
| `FLOW_INJECTED` | Flow injected | 15.7-15.0 | ham × 1.028 | mg/stroke |  |  |
| `ENGINE_COOLANT_TEMPERATURE` | Engine coolant temperature | 16.7-16.0 | ham − 50 | °C |  |  |
| `VEHICLE_SPEED` | Vehicle speed | 17.7-17.0 | ham | km/h |  |  |
| `BATTERY_VOLTAGE` | Battery voltage | 18.7-18.0 | ham × 0.113 | V |  |  |
| `ENGINE_STATUS` | Engine status | 19.7-19.0 | enum |  |  |  |
| `TIME_ELAPSED_SINCE_IGNITION_POSITIVE` | Time elapsed since ignition positive | 20.7-21.0 | ham | s |  |  |
| `ACCELERATOR_PEDAL_POSITION_TRACK_1` | Accelerator pedal position, track 1 | 22.7-23.0 | ham × 0.09765 | % |  |  |
| `ACCELERATOR_PEDAL_POSITION_TRACK_2` | Accelerator pedal position, track 2 | 24.7-25.0 | ham × 0.09765 | % |  |  |
| `MAIN_BRAKE` | Main brake | 26.0 | bool |  |  |  |
| `CRUISE_CONTROL_SAFETY_SWITCH` | Cruise control safety switch | 26.1 | bool |  |  |  |
| `CLUTCH` | Clutch | 26.2 | bool |  |  |  |
| `AIR_CONDITIONING_CUT_REQUEST` | Air conditioning cut request | 26.3 | bool |  |  |  |
| `FAN_ASSEMBLY_2` | Fan assembly | 26.4 | bool |  |  |  |
| `ADDITIONAL_HEATING_1_INPUT` | Additional heating 1 input | 26.5 | bool |  |  |  |
| `ADDITIONAL_HEATING_2_INPUT` | Additional heating 2 input | 26.6 | bool |  |  |  |
| `MAIN_BRAKE_2` | Main brake | 27.0 | bool |  |  |  |
| `CRUISE_CONTROL_SAFETY_SWITCH_2` | Cruise control safety switch | 27.1 | bool |  |  |  |
| `CLUTCH_2` | Clutch | 27.2 | bool |  |  |  |
| `FAN_ASSEMBLY_4` | Fan assembly | 27.4 | bool |  |  |  |
| `ADDITIONAL_HEATING_1_INPUT_2` | Additional heating 1 input | 27.5 | bool |  |  |  |
| `ADDITIONAL_HEATING_2_INPUT_2` | Additional heating 2 input | 27.6 | bool |  |  |  |
| `AIR_CONDITIONING_REQUEST_3` | Air conditioning request | 27.3 | bool |  |  |  |
| `ESP_REQUEST_STATUS` | ESP request status | 28.7-28.0 | enum |  |  |  |
| `IGNITION_POSITIVE_VOLTAGE` | Ignition positive voltage | 29.7-29.0 | ham × 0.113 | V |  |  |

### 82: (bu araçta cevap yok)

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `INFTYP` | (tanımsız) | 1.7-1.0 | bcd |  |  |  |

### CF: Servis geçmişi (bu araçta cevap yok)

| Parametre | Anlamı | Bayt (bit) | Formül | Birim | Örnek | Not |
|---|---|---|---|---|---|---|
| `ZAPVNUMBER` | (tanımsız) | 1.7-1.0 | ham |  |  |  |
| `SIGNATURE` | Signature | 2.7-4.0 | ham |  |  |  |
| `DATE` | (tanımsız) | 5.7-7.0 | ham |  |  |  |
| `MILEAGE` | (tanımsız) | 8.7-10.0 | ham × 0.064 |  |  |  |
| `HISTORY_TOOLS_INTERVENTION` | (tanımsız) | 11.7-11.0 | ham |  |  |  |
| `AFTER_SALES_ZONE` | After-sales zone | 12.7-12.0 | ham |  |  |  |

## Tanımı olmayan bloklar (ham hex kaydediliyor)

Bu bloklar bizim araçta cevap veriyor ama PSA-RE'de anlamları yok. Kayıtta `<blok>_ham_hex` sütunu olarak tutuluyor; farklı durumlarda nasıl değiştiklerine bakarak çözülebilirler.

| Blok | Örnek cevap | Gözlem |
|---|---|---|
| C7 | `61C7187D9D757D0530FF0000040000000001` | Canlı değişiyor; ilk bayt 18 = devir (C0 ile aynı başlangıç). Her satırda kaydediliyor. |
| 8A | `618A00270000FFFFFFFF00000000FFFFFFFFFFFFFFFF` | Sabit görünüyor |
| E1 | `61E1` | Boş cevap |
| F0 | `61F000000000042E0D0A04014B03000D0A04FEFFFFFF01568149` | Kimlik/tarih benzeri; FE ile ortak baytlar var |
| F1 | `61F1FFFF...5C5C26` | Büyük kısmı FF |

## Arıza kodu durum baytı

`17 FF 00` cevabında her kodun ardından bir durum baytı geliyor (bizde 13 ve 28). PSA'daki anlamı doğrulanmadı; ham değer kaydediliyor.
