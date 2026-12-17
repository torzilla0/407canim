package com.obdkayit.app;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;

/** ELM327 cevaplarini ayristirma ve OBD2 PID cozumleme. Android'e bagimli degil (test edilebilir). */
final class Obd {
    private Obd() { }

    private static final Map<Integer, String> NAMES = new HashMap<>();
    static {
        NAMES.put(0x04, "motor_yuku_yuzde");
        NAMES.put(0x05, "su_sicakligi_C");
        NAMES.put(0x06, "kisa_yakit_trim_yuzde");
        NAMES.put(0x07, "uzun_yakit_trim_yuzde");
        NAMES.put(0x0A, "yakit_basinci_kPa");
        NAMES.put(0x0B, "emme_turbo_basinci_kPa");
        NAMES.put(0x0C, "devir_rpm");
        NAMES.put(0x0D, "hiz_kmh");
        NAMES.put(0x0E, "avans_derece");
        NAMES.put(0x0F, "emme_havasi_C");
        NAMES.put(0x10, "MAF_g_s");
        NAMES.put(0x11, "gaz_kelebegi_yuzde");
        NAMES.put(0x1F, "calisma_suresi_s");
        NAMES.put(0x21, "arizali_km");
        NAMES.put(0x22, "rail_basinci_rel_kPa");
        NAMES.put(0x23, "rail_basinci_kPa");
        NAMES.put(0x2C, "istenen_EGR_yuzde");
        NAMES.put(0x2D, "EGR_hatasi_yuzde");
        NAMES.put(0x2F, "yakit_seviyesi_yuzde");
        NAMES.put(0x30, "isinma_sayisi");
        NAMES.put(0x31, "silmeden_beri_km");
        NAMES.put(0x33, "dis_basinc_kPa");
        NAMES.put(0x42, "modul_voltaji_V");
        NAMES.put(0x43, "mutlak_yuk_yuzde");
        NAMES.put(0x45, "bagil_gaz_yuzde");
        NAMES.put(0x46, "ortam_sicakligi_C");
        NAMES.put(0x47, "gaz_pozisyonu_B_yuzde");
        NAMES.put(0x49, "gaz_pedali_D_yuzde");
        NAMES.put(0x4A, "gaz_pedali_E_yuzde");
        NAMES.put(0x4C, "istenen_gaz_yuzde");
        NAMES.put(0x4D, "arizali_sure_dk");
        NAMES.put(0x4E, "silmeden_beri_dk");
        NAMES.put(0x5C, "yag_sicakligi_C");
        NAMES.put(0x5E, "yakit_tuketimi_L_h");
    }

    /** CSV sutun adi, ornek: 0C_devir_rpm */
    static String name(int pid) {
        String n = NAMES.get(pid);
        return String.format(Locale.US, "%02X_", pid) + (n != null ? n : "ham");
    }

    /** Veri iceren satirlari bosluksuz buyuk harf hex olarak dondurur. */
    static List<String> dataLines(String resp) {
        List<String> out = new ArrayList<>();
        if (resp == null) return out;
        for (String raw : resp.split("\n")) {
            String l = raw.trim();
            if (l.isEmpty()) continue;
            if (l.matches("^[0-9A-Fa-f]:.*")) l = l.substring(2);   // CAN cok cerceveli: "0:"
            String u = l.toUpperCase(Locale.US);
            if (u.contains("SEARCHING") || u.contains("BUS INIT") || u.contains("NO DATA")
                    || u.contains("ERROR") || u.contains("STOPPED") || u.contains("UNABLE")
                    || u.contains("?") || u.contains("BUSY") || u.contains("TIMEOUT")) continue;
            String h = u.replace(" ", "");
            if (!h.matches("^[0-9A-F]+$")) continue;
            out.add(h);
        }
        return out;
    }

    static int[] hexToBytes(String h) {
        int n = h.length() / 2;
        int[] b = new int[n];
        for (int i = 0; i < n; i++) b[i] = Integer.parseInt(h.substring(2 * i, 2 * i + 2), 16);
        return b;
    }

    /** prefix'le baslayan ilk satirin kalan byte'lari; yoksa null. Ornek prefix: "410C" */
    static int[] payload(String resp, String prefix) {
        for (String h : dataLines(resp)) {
            if (h.startsWith(prefix) && h.length() >= prefix.length() + 2) {
                return hexToBytes(h.substring(prefix.length()));
            }
        }
        return null;
    }

    /** prefix'le baslayan butun satirlar (ham hex, " | " ile birlestirilmis); yoksa null. */
    static String rawMatch(String resp, String prefix) {
        StringBuilder sb = new StringBuilder();
        for (String h : dataLines(resp)) {
            if (h.startsWith(prefix)) {
                if (sb.length() > 0) sb.append('|');
                sb.append(h);
            }
        }
        return sb.length() == 0 ? null : sb.toString();
    }

    /** "41 00 BE 3E B8 11" gibi bitmap cevaplarini isler. Sonraki blok destekleniyorsa true. */
    static boolean addSupported(String resp, int base, Set<Integer> set) {
        String prefix = String.format(Locale.US, "41%02X", base);
        boolean next = false;
        for (String h : dataLines(resp)) {
            if (!h.startsWith(prefix) || h.length() < prefix.length() + 8) continue;
            int[] b = hexToBytes(h.substring(prefix.length(), prefix.length() + 8));
            for (int i = 0; i < 32; i++) {
                if ((b[i / 8] & (0x80 >> (i % 8))) != 0) {
                    int pid = base + i + 1;
                    if (pid == base + 0x20) next = true;
                    else set.add(pid);
                }
            }
        }
        return next;
    }

    private static String f(double v) {
        return String.format(Locale.US, "%.2f", v);
    }

    /** Bilinen PID'leri birimli degere cevirir, bilinmeyenleri ham hex dondurur. */
    static String decode(int pid, int[] b) {
        if (b == null || b.length == 0) return "";
        int a = b[0];
        int ab = b.length > 1 ? a * 256 + b[1] : a;
        switch (pid) {
            case 0x04: case 0x11: case 0x2C: case 0x2F: case 0x45: case 0x47:
            case 0x49: case 0x4A: case 0x4C:
                return f(a * 100.0 / 255);
            case 0x05: case 0x0F: case 0x46: case 0x5C:
                return String.valueOf(a - 40);
            case 0x06: case 0x07:
                return f(a * 100.0 / 128 - 100);
            case 0x0A: return String.valueOf(a * 3);
            case 0x0B: case 0x0D: case 0x30: case 0x33:
                return String.valueOf(a);
            case 0x0C: return f(ab / 4.0);
            case 0x0E: return f(a / 2.0 - 64);
            case 0x10: return f(ab / 100.0);
            case 0x1F: case 0x21: case 0x31: case 0x4D: case 0x4E:
                return String.valueOf(ab);
            case 0x22: return f(ab * 0.079);
            case 0x23: return String.valueOf(ab * 10);
            case 0x2D: return f(a * 100.0 / 128 - 100);
            case 0x42: return f(ab / 1000.0);
            case 0x43: return f(ab * 100.0 / 255);
            case 0x5E: return f(ab / 20.0);
            default:
                StringBuilder sb = new StringBuilder();
                for (int x : b) sb.append(String.format(Locale.US, "%02X", x));
                return sb.toString();
        }
    }

    static String dtc(int a, int b) {
        char[] letters = {'P', 'C', 'B', 'U'};
        return "" + letters[(a >> 6) & 3] + ((a >> 4) & 3)
                + String.format(Locale.US, "%X%02X", a & 0xF, b);
    }

    /** Mod 03/07/0A cevabindan ariza kodlari. respPrefix: "43", "47" veya "4A". */
    static List<String> dtcs(String resp, String respPrefix, boolean can) {
        List<String> out = new ArrayList<>();
        for (String h : dataLines(resp)) {
            if (!h.startsWith(respPrefix)) continue;
            String data = h.substring(respPrefix.length());
            if (can && data.length() >= 2) data = data.substring(2);   // CAN: adet byte'i
            int[] b = hexToBytes(data);
            for (int i = 0; i + 1 < b.length; i += 2) {
                if (b[i] == 0 && b[i + 1] == 0) continue;
                String code = dtc(b[i], b[i + 1]);
                if (!out.contains(code)) out.add(code);
            }
        }
        return out;
    }

    /** Hex verideki okunabilir karakterler (VIN, kalibrasyon vb. icin). */
    static String ascii(String resp) {
        StringBuilder sb = new StringBuilder();
        for (String h : dataLines(resp)) {
            for (int x : hexToBytes(h)) {
                if (x >= 0x20 && x < 0x7F) sb.append((char) x);
            }
        }
        return sb.toString();
    }

    /** Elle gonderilen komut guvenli mi? Degilse sebebi dondurur. */
    static String blockReason(String c) {
        String u = c.replace(" ", "").toUpperCase(Locale.US);
        if (u.isEmpty()) return "Bos komut";
        if (u.startsWith("AT")) {
            if (u.startsWith("ATPP")) return "ELM327 kalici ayarlari engellendi";
            return null;
        }
        if (u.length() < 2 || !u.matches("^[0-9A-F]+$")) return "Gecersiz komut (hex veya AT olmali)";
        String s = u.substring(0, 2);
        switch (s) {
            case "04": case "14":
                return "Ariza kodu silme engellendi (bilgi kaybolur)";
            case "11":
                return "Beyin reset engellendi";
            case "27":
                return "Guvenlik erisimi engellendi";
            case "08": case "2E": case "2F": case "30": case "31": case "34": case "35":
            case "36": case "37": case "3B": case "3D": case "28": case "85": case "87":
                return "Yazma/kontrol komutu engellendi";
            case "10":
                if (u.startsWith("1002") || u.startsWith("1085") || u.startsWith("1086"))
                    return "Programlama oturumu engellendi";
                return null;
            default:
                return null;
        }
    }

    /** "7F <servis> <kod>" negatif cevabinin Turkce anlami (PSA-RE KWP-PSA2000 listesi). Yoksa null. */
    static String nrcText(String resp, int service) {
        if (resp == null) return null;
        String h = resp.replace(" ", "").replace("\r", "").toUpperCase(Locale.US);
        String key = String.format(Locale.US, "7F%02X", service);
        int i = h.indexOf(key);
        if (i < 0 || h.length() < i + 6) return null;
        int code;
        try { code = Integer.parseInt(h.substring(i + 4, i + 6), 16); } catch (NumberFormatException ex) { return null; }
        String t;
        switch (code) {
            case 0x10: t = "genel red"; break;
            case 0x11: t = "beyin bu servisi desteklemiyor"; break;
            case 0x12: t = "alt fonksiyon/bicim gecersiz (kontrol parametresi yanlis olabilir)"; break;
            case 0x21: t = "beyin mesgul, tekrar dene"; break;
            case 0x22: t = "kosullar uygun degil (motor/hiz/sicaklik durumu ya da once baska adim gerekli)"; break;
            case 0x31: t = "istek aralik disi (bu aktuator ya da parametre bu yazilimda yok)"; break;
            case 0x33: t = "guvenlik erisimi gerekli (kilit acma 27 isteniyor; uygulama bunu yapmaz)"; break;
            case 0x78: t = "istek alindi, cevap bekleniyor"; break;
            case 0x80: t = "bu oturum tipinde desteklenmiyor (farkli teshis oturumu gerekli)"; break;
            default: t = "bilinmeyen kod";
        }
        return String.format(Locale.US, "kod %02X = %s", code, t);
    }
}
