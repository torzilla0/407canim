#!/usr/bin/env bash
# Emulatorde uygulamayi acip farkli durumlarda ekran goruntusu alir. Sadece goruntu; araca baglanmaz.
APK="$1"; OUT="${2:-ekran}"; PKG=com.obdkayit.app
mkdir -p "$OUT"
shot() { sleep 2; adb exec-out screencap -p > "$OUT/$1.png"; echo "cekildi: $1"; }
start() { adb shell am force-stop $PKG; adb shell am start -n $PKG/.MainActivity >/dev/null; sleep 5; }
# Ekrandaki bir yaziya dokun (uiautomator ile konumunu bul)
tap_text() {
  adb shell uiautomator dump /sdcard/ui.xml >/dev/null 2>&1; adb pull /sdcard/ui.xml "$OUT/ui.xml" >/dev/null 2>&1
  python3 - "$OUT/ui.xml" "$1" <<'PY' | while read x y; do adb shell input tap "$x" "$y"; done
import sys,re,xml.etree.ElementTree as ET
t=ET.parse(sys.argv[1]); want=sys.argv[2]
for n in t.iter('node'):
    if n.get('text','').startswith(want):
        a,b,c,d=map(int,re.findall(r'\d+',n.get('bounds'))); print((a+c)//2,(b+d)//2); break
PY
}
scroll() { adb shell input swipe 540 1900 540 700 400; }

adb install -r -g "$APK"
adb shell settings put system font_scale 1.0
adb shell wm size reset; adb shell wm density reset

start;                shot 01_ana_ust
scroll;               shot 02_ana_orta
scroll;               shot 03_ana_alt
tap_text "Gelişmiş";  sleep 1; scroll; shot 04_gelismis_acik
start; scroll; scroll; tap_text "Rehberli senaryo"; shot 05_rehber_secimi
adb shell input keyevent 4

# Buyuk yazi (erisilebilirlik): font 1.3
adb shell settings put system font_scale 1.3
start; shot 06_buyuk_yazi_ust; scroll; shot 07_buyuk_yazi_orta
adb shell settings put system font_scale 1.0

# Tablet boyutu (dikey ve yatay)
adb shell wm size 1600x2560; adb shell wm density 320
start; shot 08_tablet_dikey
adb shell settings put system accelerometer_rotation 0
adb shell settings put system user_rotation 1
start; shot 09_tablet_yatay
adb shell settings put system user_rotation 0
adb shell wm size reset; adb shell wm density reset
ls -la "$OUT"
