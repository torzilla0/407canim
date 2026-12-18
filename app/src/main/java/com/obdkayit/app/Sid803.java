package com.obdkayit.app;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Siemens SID803 motor beyni icin PSA'ya ozel verileri (21 xx cevaplari) cozer.
 * Tanimlar Sid803Data.java'da, kaynak: prototux/PSA-RE (Apache 2.0).
 */
final class Sid803 {
    private Sid803() { }

    /** Surus kaydinda okunan canli veri bloklari (oncelik sirasiyla). */
    static final int[] LIVE_LIDS = {0xC8, 0xC0, 0xCC, 0xC3, 0xCA, 0xC6, 0xC4, 0xC7, 0xCF, 0xC5, 0xB0, 0xFF, 0x87};
    /** Taramada bir kez okunanlar (kimlik, kodlama, katki sayaci). */
    static final int[] ALL_LIDS = {0x80, 0x82, 0x87, 0xA0, 0xB0, 0xC0, 0xC3, 0xC4, 0xC5, 0xC6, 0xC7, 0xC8, 0xCA, 0xCC, 0xCF, 0xD1, 0xFE, 0xFF};

    private static final Map<String, String> DTC_NAMES = new HashMap<>();
    static {
        for (String[] d : Sid803Data.DTCS) DTC_NAMES.put(d[0], d[1]);
    }

    static String dtcName(String code) {
        String n = DTC_NAMES.get(code);
        return n == null ? "" : n;
    }

    private static String sanitize(String u) {
        return u.replaceAll("[^A-Za-z0-9]", "");
    }

    /** CSV sutun adlari, ornek: C8_CYLINDER_INJECTOR_1_FLOW_CORRECTION_pct */
    static List<String> columns(int lid) {
        return columns(lid, Sid803Data.PARAMS, "");
    }

    static List<String> columns(int lid, Object[][] table, String prefix) {
        List<String> out = new ArrayList<>();
        for (Object[] p : table) {
            if ((Integer) p[0] != lid) continue;
            String u = (String) p[9];
            String unit = u.equals("%") ? "pct" : sanitize(u);
            out.add(prefix + String.format(Locale.US, "%02X_", lid) + p[1] + (unit.isEmpty() ? "" : "_" + unit));
        }
        return out;
    }

    /** 61 <lid> sonrasindaki veri byte'larini isim-deger listesine cevirir (columns() ile ayni sira). */
    static List<String[]> decode(int lid, int[] data) {
        return decode(lid, data, Sid803Data.PARAMS);
    }

    static List<String[]> decode(int lid, int[] data, Object[][] table) {
        List<String[]> out = new ArrayList<>();
        for (Object[] p : table) {
            if ((Integer) p[0] != lid) continue;
            out.add(new String[]{(String) p[1], value(p, data), (String) p[9]});
        }
        return out;
    }

    static String value(Object[] p, int[] data) {
        if (data == null) return "";
        int sb = (Integer) p[2], sbit = (Integer) p[3], eb = (Integer) p[4], ebit = (Integer) p[5];
        int kind = (Integer) p[6];
        double factor = (Double) p[7], offset = (Double) p[8];
        if (sb < 1 || eb > data.length || eb < sb) return "";
        if (kind == 1) {
            StringBuilder sb2 = new StringBuilder();
            for (int i = sb; i <= eb; i++) sb2.append(String.format(Locale.US, "%02X", data[i - 1]));
            return sb2.toString();
        }
        long raw = 0;
        for (int i = sb; i <= eb; i++) raw = (raw << 8) | (data[i - 1] & 0xFF);
        int width = (eb - sb) * 8 + sbit - ebit + 1;
        raw = (raw >> ebit) & ((1L << width) - 1);
        if (factor == 1.0 && offset == Math.rint(offset)) return String.valueOf(raw + (long) offset);
        double v = raw * factor + offset;
        return String.format(Locale.US, factor < 0.01 ? "%.3f" : "%.2f", v);
    }

    /** 17 FF 00 cevabi: 57 <adet> sonra her ariza icin 3 byte (kod_hi kod_lo durum). */
    private static final Map<String, String> ZF_DTC = new HashMap<>();
    private static final Map<String, String> ZF_ENUM = new HashMap<>();
    static {
        for (String[] d : ZfData.DTCS) ZF_DTC.put(d[0], d[1]);
        for (String[] d : ZfData.ENUMS) ZF_ENUM.put(d[0] + "/" + d[1] + "/" + d[2], d[3]);
    }

    /** ZF sanziman: sayisal degerin anlami (or. vites kolu 4 = D), yoksa null */
    static String zfEnum(int lid, String name, String value) {
        return ZF_ENUM.get(String.format(Locale.US, "%02X", lid) + "/" + name + "/" + value);
    }

    static List<String> parseZfDtcs(String resp) {
        List<String> out = new ArrayList<>();
        for (String line : parseDtcs(resp)) {
            String code = line.split(" ")[0];
            String n = ZF_DTC.get(code);
            String st = line.contains("[durum") ? line.substring(line.indexOf("[durum")) : "";
            out.add(code + " " + (n == null ? "" : n) + " " + st);
        }
        return out;
    }

    static List<String> parseDtcs(String resp) {
        List<String> out = new ArrayList<>();
        int[] b = Obd.payload(resp, "57");
        if (b == null || b.length < 1) return out;
        int n = b[0];
        for (int i = 0; i < n; i++) {
            int k = 1 + i * 3;
            if (k + 1 >= b.length) break;
            int hi = b[k], lo = b[k + 1];
            int st = k + 2 < b.length ? b[k + 2] : -1;
            String code = Obd.dtc(hi, lo);
            out.add(code + " " + dtcName(code) + (st >= 0 ? String.format(Locale.US, " [durum %02X]", st) : ""));
        }
        return out;
    }
}
