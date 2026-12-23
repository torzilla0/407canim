package com.obdkayit.app;

import android.app.Activity;
import android.app.AlertDialog;
import android.bluetooth.BluetoothAdapter;
import android.bluetooth.BluetoothDevice;
import android.content.ClipData;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.text.InputType;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;

import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.io.PrintWriter;
import java.io.Writer;
import java.text.SimpleDateFormat;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Date;
import java.util.HashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends Activity {

    private static final String BT_CONNECT = "android.permission.BLUETOOTH_CONNECT";
    private static final String LOC_FINE = "android.permission.ACCESS_FINE_LOCATION";
    private static final String LOC_COARSE = "android.permission.ACCESS_COARSE_LOCATION";
    private static final String MIC = "android.permission.RECORD_AUDIO";
    /** Kayitta atlanan PID'ler: bitmap'ler ve surus sirasinda degismeyen durum bilgileri. */
    private static final Set<Integer> SKIP_IN_LOG = new HashSet<>(Arrays.asList(
            0x00, 0x20, 0x40, 0x60, 0x80, 0xA0, 0xC0, 0xE0,
            0x01, 0x02, 0x03, 0x12, 0x13, 0x1C, 0x1D, 0x1E, 0x41, 0x51, 0x65));
    /** PSA verisiyle birlikte kayitta okunan standart PID'ler. */
    private static final Set<Integer> LOG_WITH_PSA = new HashSet<>(Arrays.asList(
            0x04, 0x05, 0x0B, 0x0C, 0x0D, 0x10, 0x11));

    private TextView status, live, logView;
    private Button bDevice, bLog, bGearLog;
    /** Sanziman kaydi modu: sadece 0xA4 ile bagli kalinir (motor okunmaz). */
    private volatile boolean gearMode = false, pendingGear = false;
    private CheckBox cbPsa, cbSensors, cbAudio;
    private Button bMark;
    private volatile int markCount = 0, pendingMark = 0;
    private volatile String pendingGuideStep = null;
    private volatile boolean pendingLogStart = false;

    // Rehberli senaryo
    private LinearLayout guideBox;
    private TextView guideText;
    private Button guideAct;
    private Guide.Scenario guide;
    private int guideStep;
    private volatile String guideTag;
    private EditText consoleIn;

    private final ExecutorService worker = Executors.newSingleThreadExecutor();
    private final ArrayDeque<String> logLines = new ArrayDeque<>();

    private BluetoothDevice device;
    private volatile Elm elm;
    private volatile boolean logging = false;
    private File dir;
    private volatile String trafficName = "";
    /** Konsoldan komut gonderildiyse adaptor ayarlari degismis olabilir; tarama/kayit oncesi sifirlanir. */
    private volatile boolean consoleDirty = false;
    private Writer traffic;

    // Arac bilgisi
    private final Set<Integer> supported = new TreeSet<>();
    private boolean isCan = false;
    private String protocolNum = "0";
    // PSA taramasinin buldugu calisan ayarlar
    private String psaHeader = null;
    private String psaRespFilter = null;
    private String psaSession = null;
    private final List<String> psaIds = new ArrayList<>();

    // ---------------------------------------------------------------- arayuz

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        dir = getExternalFilesDir(null);
        if (dir == null) dir = getFilesDir();

        // ---- Arayuz (sadece gorunum; islevler ayni metotlari cagirir) ----
        // build-37: impeccable (Operate modu) inceltmesi. Tek tip olcegi, tek bosluk olcegi,
        // buton hiyerarsisi (dolu / tonlu / cerceveli), dokunma geri bildirimi (ripple),
        // gercek cizilmis ikonlar, >=48dp dokunma alanlari, tablette 640dp icerik siniri.
        getWindow().getDecorView().setBackgroundColor(C_BG);
        if (Build.VERSION.SDK_INT >= 21) {
            getWindow().setStatusBarColor(C_HEADER);
            getWindow().setNavigationBarColor(C_HEADER);
        }
        getWindow().setSoftInputMode(android.view.WindowManager.LayoutParams.SOFT_INPUT_ADJUST_RESIZE);

        // Sabit ust serit: baslik + durum etiketi + durum satiri
        LinearLayout header = new LinearLayout(this);
        header.setOrientation(LinearLayout.VERTICAL);
        header.setGravity(android.view.Gravity.CENTER_HORIZONTAL);
        header.setBackgroundColor(C_HEADER);
        LinearLayout headIn = capped();
        headIn.setPadding(dp(S_L), dp(S_M), dp(S_L), dp(S_M));
        header.addView(headIn, matchWrap());
        LinearLayout titleRow = new LinearLayout(this);
        titleRow.setOrientation(LinearLayout.HORIZONTAL);
        titleRow.setGravity(android.view.Gravity.CENTER_VERTICAL);
        TextView title = new TextView(this);
        title.setText("OBD Kayıt");
        title.setTextSize(T_TITLE);
        title.setTypeface(Typeface.DEFAULT_BOLD);
        title.setTextColor(C_TEXT);
        TextView carName = new TextView(this);
        carName.setText("Peugeot 407 2.0 HDi");
        carName.setTextSize(T_LABEL);
        carName.setTextColor(C_SUB);
        LinearLayout titleCol = new LinearLayout(this);
        titleCol.setOrientation(LinearLayout.VERTICAL);
        titleCol.addView(title);
        titleCol.addView(carName);
        titleRow.addView(titleCol, new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f));
        chip = new TextView(this);
        chip.setTextSize(T_CHIP);
        chip.setTypeface(Typeface.DEFAULT_BOLD);
        chip.setGravity(android.view.Gravity.CENTER_VERTICAL);
        chip.setPadding(dp(10), dp(6), dp(12), dp(6));
        chip.setCompoundDrawablePadding(dp(6));
        chip.setAccessibilityLiveRegion(android.view.View.ACCESSIBILITY_LIVE_REGION_POLITE);
        titleRow.addView(chip);
        headIn.addView(titleRow);
        status = new TextView(this);
        status.setText("1) Cihaz seç  2) Bağlan  3) Tam tarama  4) Kayıt");
        status.setTextColor(C_SUB);
        status.setTextSize(T_BODY_S);
        status.setLineSpacing(0, 1.15f);
        status.setPadding(0, dp(S_S), 0, 0);
        status.setAccessibilityLiveRegion(android.view.View.ACCESSIBILITY_LIVE_REGION_POLITE);
        headIn.addView(status);

        LinearLayout root = capped();
        root.setPadding(dp(S_M), dp(S_S), dp(S_M), dp(S_XL));

        // Rehber paneli (vurgulu kart; tek birincil eylem)
        guideBox = card(root, null);
        guideBox.setBackground(rounded(C_GUIDE, R_CARD, C_PRIMARY_LINE));
        guideText = new TextView(this);
        guideText.setTextSize(T_GUIDE);
        guideText.setTextColor(C_TEXT);
        guideText.setLineSpacing(0, 1.2f);
        guideText.setPadding(0, 0, 0, dp(S_S));
        guideBox.addView(guideText);
        guideAct = button("Devam", C_PRIMARY, v -> guideAction());
        guideAct.setTextSize(T_BTN_L);
        guideAct.setMinHeight(dp(56));
        guideBox.addView(guideAct);
        guideBox.addView(outlined("Rehberi kapat", C_SUB, v -> closeGuide()));
        guideBox.setVisibility(android.view.View.GONE);

        // Baglanti
        LinearLayout cConn = card(root, "Bağlantı");
        LinearLayout connRow = row(cConn);
        bDevice = button("Cihaz seç", C_BTN, v -> chooseDevice());
        connRow.addView(bDevice, weight(true));
        connRow.addView(button("Bağlan", C_PRIMARY, v -> connect()), weight(false));

        // Kayit
        LinearLayout cRec = card(root, "Kayıt");
        bLog = button("Kaydı başlat", C_GREEN, v -> toggleLogging());
        bLog.setTextSize(T_BTN_L);
        bLog.setTypeface(Typeface.DEFAULT_BOLD);
        bLog.setMinHeight(dp(64));
        cRec.addView(bLog);
        bGearLog = button(GEAR_BTN, C_BTN, v -> toggleLogging(true));
        cRec.addView(bGearLog);
        cRec.addView(subLabel("Kayıt seçenekleri"));
        cbPsa = check(cRec, "PSA verilerini de oku (enjektör, turbo istenen/ölçülen, ray, FAP…)");
        cbSensors = check(cRec, "Telefon sensörleri (GPS konum/hız/rakım, ivme, basınç)");
        cbSensors.setOnCheckedChangeListener((b2, c) -> { if (c) askPhonePerms(); });
        cbAudio = check(cRec, "Motor sesini de kaydet (mikrofon)");
        cbAudio.setOnCheckedChangeListener((b2, c) -> { if (c) askPhonePerms(); });
        cRec.addView(outlined("Telefon izinlerini kontrol et (konum, mikrofon)", C_SUB, v -> permStatus()));

        // Canli veri paneli (monospace sadece olcum degerleri icin)
        LinearLayout cLive = card(root, "Canlı veri");
        live = new TextView(this);
        live.setTextSize(T_MONO);
        live.setTypeface(Typeface.MONOSPACE);
        live.setTextColor(C_LIVE);
        live.setLineSpacing(0, 1.1f);
        live.setText("Kayıt başlayınca canlı değerler burada görünür.");
        live.setPadding(dp(S_M), dp(S_M), dp(S_M), dp(S_M));
        live.setBackground(rounded(C_LIVEBG, R_INNER, C_OUTLINE));
        cLive.addView(live);

        // Tarama
        LinearLayout cScan = card(root, "Tarama");
        LinearLayout scanRow = row(cScan);
        scanRow.addView(button("Tam tarama", C_PRIMARY, v -> fullScan()), weight(true));
        scanRow.addView(button("Rehberli senaryo", C_BTN, v -> chooseGuide()), weight(false));
        cScan.addView(note("Tam tarama: rapor + PSA blokları + şanzıman. Rehber: adım adım test senaryoları."));

        // Dosyalar
        LinearLayout cFiles = card(root, "Dosyalar");
        cFiles.addView(button("Dosyaları paylaş", C_BTN, v -> shareFiles()));

        // Gelismis (kapali baslar; cizilmis ok, 48dp dokunma alani, durum ekran okuyucuya soylenir)
        LinearLayout cAdv = card(root, null);
        TextView advHead = new TextView(this);
        advHead.setText("Gelişmiş");
        advHead.setTextSize(T_SECTION);
        advHead.setTypeface(Typeface.DEFAULT_BOLD);
        advHead.setTextColor(C_TEXT);
        advHead.setGravity(android.view.Gravity.CENTER_VERTICAL);
        advHead.setMinHeight(dp(48));
        advHead.setPadding(dp(S_XS), 0, dp(S_XS), 0);
        advHead.setBackground(ripple(rounded(C_CARD, R_INNER, 0), R_INNER));
        advHead.setCompoundDrawablesRelativeWithIntrinsicBounds(null, null, new Chevron(false, C_SUB, dp(20)), null);
        advHead.setContentDescription("Gelişmiş bölüm, kapalı. Açmak için dokun.");
        cAdv.addView(advHead);
        LinearLayout adv = new LinearLayout(this);
        adv.setOrientation(LinearLayout.VERTICAL);
        adv.setVisibility(android.view.View.GONE);
        cAdv.addView(adv);
        advHead.setOnClickListener(v -> {
            boolean open = adv.getVisibility() != android.view.View.VISIBLE;
            adv.setVisibility(open ? android.view.View.VISIBLE : android.view.View.GONE);
            advHead.setCompoundDrawablesRelativeWithIntrinsicBounds(null, null, new Chevron(open, C_SUB, dp(20)), null);
            advHead.setContentDescription(open ? "Gelişmiş bölüm, açık. Kapatmak için dokun." : "Gelişmiş bölüm, kapalı. Açmak için dokun.");
        });
        adv.addView(subLabel("Bağlantı testleri (sadece okuma)"));
        adv.addView(button("K-line adres taraması (~3 dk)", C_BTN, v -> addrScan()));
        adv.addView(button("CAN testi: dinle + beyinleri sor (~2 dk)", C_BTN, v -> canTest()));
        adv.addView(subLabel("Aktüatör testi (araca komut gönderir, onay ister)"));
        adv.addView(outlined("Turbo vakum valfi testi", C_AMBER, v -> turboTest()));
        adv.addView(subLabel("Komut konsolu (yazma komutları engellenir)"));
        consoleIn = new EditText(this);
        consoleIn.setHint("örn. ATRV, 0105, ATSH8110F1, 21A0");
        consoleIn.setSingleLine(true);
        consoleIn.setTextSize(T_BODY);
        consoleIn.setTypeface(Typeface.MONOSPACE);
        consoleIn.setTextColor(C_TEXT);
        consoleIn.setHintTextColor(C_SUB);
        consoleIn.setMinHeight(dp(48));
        consoleIn.setPadding(dp(S_M), 0, dp(S_M), 0);
        consoleIn.setBackground(rounded(C_LIVEBG, R_INNER, C_OUTLINE));
        consoleIn.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS);
        consoleIn.setContentDescription("Komut konsolu girişi");
        LinearLayout.LayoutParams ciLp = matchWrap();
        ciLp.setMargins(0, dp(S_XS), 0, dp(S_XS));
        adv.addView(consoleIn, ciLp);
        adv.addView(button("Gönder", C_BTN, v -> sendConsole()));
        adv.addView(subLabel("İletişim kaydı"));
        logView = new TextView(this);
        logView.setTypeface(Typeface.MONOSPACE);
        logView.setTextSize(T_LOG);
        logView.setTextColor(C_SUB);
        logView.setPadding(0, dp(S_S), 0, 0);
        adv.addView(logView);

        ScrollView sv = new ScrollView(this);
        LinearLayout svIn = new LinearLayout(this);
        svIn.setOrientation(LinearLayout.VERTICAL);
        svIn.setGravity(android.view.Gravity.CENTER_HORIZONTAL);
        svIn.addView(root, matchWrap());
        sv.addView(svIn);

        // Alt sabit serit: ISARET KOY (sadece kayit sirasinda gorunur; tek, en buyuk eylem)
        LinearLayout bottom = new LinearLayout(this);
        bottom.setOrientation(LinearLayout.VERTICAL);
        bottom.setGravity(android.view.Gravity.CENTER_HORIZONTAL);
        bottom.setBackgroundColor(C_HEADER);
        LinearLayout bottomIn = capped();
        bottomIn.setPadding(dp(S_M), dp(S_S), dp(S_M), dp(S_M));
        bottom.addView(bottomIn, matchWrap());
        bMark = button("İŞARET KOY", C_AMBER, v -> addMark());
        bMark.setTextSize(T_MARK);
        bMark.setTypeface(Typeface.DEFAULT_BOLD);
        bMark.setMinHeight(dp(72));
        bottomIn.addView(bMark, matchWrap());
        markBar = bottom;
        markBar.setVisibility(android.view.View.GONE);

        LinearLayout screen = new LinearLayout(this);
        screen.setOrientation(LinearLayout.VERTICAL);
        screen.setBackgroundColor(C_BG);
        screen.addView(header);
        screen.addView(sv, new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, 0, 1f));
        screen.addView(markBar);
        setContentView(screen);
        updateChip();

        // Acilista tek seferde: Bluetooth + isaretli kutularin istedigi telefon izinleri
        if (Build.VERSION.SDK_INT >= 23) {
            List<String> need = new ArrayList<>();
            if (Build.VERSION.SDK_INT >= 31 && checkSelfPermission(BT_CONNECT) != PackageManager.PERMISSION_GRANTED) need.add(BT_CONNECT);
            if (!hasLocationPermission()) { need.add(LOC_FINE); need.add(LOC_COARSE); }
            if (!hasMicPermission()) need.add(MIC);
            if (!need.isEmpty()) requestPermissions(need.toArray(new String[0]), 3);
        }
    }

    @Override
    protected void onDestroy() {
        logging = false;
        Elm e = elm;
        if (e != null) e.close();
        worker.shutdownNow();
        closeTraffic();
        super.onDestroy();
    }

    // ---- Arayuz renkleri ve yardimcilari (sadece gorunum) ----
    // Renkler: metin kontrasti >=4.5:1 olacak sekilde ayarli (beyaz yazi: mavi 5.6, yesil 4.8,
    // kirmizi 5.5; amber uzerinde koyu yazi 6.8). Koyu tema bilincli: arac ici, gece/gunduz kullanim.
    private static final int C_BG = 0xFF111418, C_HEADER = 0xFF0B0E12, C_CARD = 0xFF1A1F26, C_GUIDE = 0xFF15233A,
            C_TEXT = 0xFFE8EAED, C_SUB = 0xFFA3ACB6, C_OUTLINE = 0xFF333B46,
            C_PRIMARY = 0xFF2B63CC, C_PRIMARY_LINE = 0xFF4A7FE0, C_GREEN = 0xFF17834A,
            C_RED = 0xFFC42F2B, C_AMBER = 0xFFE08A12, C_ON_AMBER = 0xFF1F1400, C_BTN = 0xFF2A313B,
            C_LIVEBG = 0xFF07090C, C_LIVE = 0xFF9BE7B4, C_GRAY = 0xFF5F6670;
    // Tip olcegi (sp) — Material rollerine yakin: baslik, bolum, govde, etiket.
    private static final float T_TITLE = 20, T_SECTION = 16, T_BODY = 15, T_BODY_S = 14, T_LABEL = 13,
            T_CHIP = 12, T_BTN = 16, T_BTN_L = 18, T_MARK = 22, T_GUIDE = 17, T_MONO = 15, T_LOG = 12;
    // Bosluk olcegi (dp) ve kose yaricaplari.
    private static final int S_XS = 4, S_S = 8, S_M = 12, S_L = 16, S_XL = 24, R_CARD = 16, R_BTN = 12, R_INNER = 10;
    private static final int CONTENT_MAX_DP = 640;
    private TextView chip;
    private LinearLayout markBar;

    private android.graphics.drawable.GradientDrawable rounded(int color, int radiusDp, int strokeColor) {
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
        g.setColor(color);
        g.setCornerRadius(dp(radiusDp));
        if (strokeColor != 0) g.setStroke(dp(1), strokeColor);
        return g;
    }

    /** Dokunma geri bildirimi: icerigin uzerine dalga (ripple). */
    private android.graphics.drawable.Drawable ripple(android.graphics.drawable.Drawable content, int radiusDp) {
        if (Build.VERSION.SDK_INT < 21) return content;
        android.graphics.drawable.GradientDrawable mask = new android.graphics.drawable.GradientDrawable();
        mask.setColor(0xFFFFFFFF);
        mask.setCornerRadius(dp(radiusDp));
        return new android.graphics.drawable.RippleDrawable(
                android.content.res.ColorStateList.valueOf(0x33FFFFFF), content, mask);
    }

    /** Metinsiz durum noktasi (kayit/bagli etiketi icin). */
    private android.graphics.drawable.GradientDrawable dot(int color, int sizeDp) {
        android.graphics.drawable.GradientDrawable g = new android.graphics.drawable.GradientDrawable();
        g.setShape(android.graphics.drawable.GradientDrawable.OVAL);
        g.setColor(color);
        g.setSize(dp(sizeDp), dp(sizeDp));
        return g;
    }

    /** Ac/kapa oku: ince cizgiyle cizilmis asagi/yukari ok. */
    private static final class Chevron extends android.graphics.drawable.Drawable {
        private final boolean up; private final int size;
        private final android.graphics.Paint p = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
        Chevron(boolean up, int color, int size) {
            this.up = up; this.size = size;
            p.setColor(color);
            p.setStyle(android.graphics.Paint.Style.STROKE);
            p.setStrokeWidth(size / 10f);
            p.setStrokeCap(android.graphics.Paint.Cap.ROUND);
            p.setStrokeJoin(android.graphics.Paint.Join.ROUND);
        }
        @Override public void draw(android.graphics.Canvas c) {
            android.graphics.Rect b = getBounds();
            float w = b.width(), h = b.height(), cx = b.left + w / 2f, cy = b.top + h / 2f, d = w * 0.22f;
            android.graphics.Path path = new android.graphics.Path();
            if (up) { path.moveTo(cx - d * 1.4f, cy + d * 0.7f); path.lineTo(cx, cy - d * 0.7f); path.lineTo(cx + d * 1.4f, cy + d * 0.7f); }
            else { path.moveTo(cx - d * 1.4f, cy - d * 0.7f); path.lineTo(cx, cy + d * 0.7f); path.lineTo(cx + d * 1.4f, cy - d * 0.7f); }
            c.drawPath(path, p);
        }
        @Override public int getIntrinsicWidth() { return size; }
        @Override public int getIntrinsicHeight() { return size; }
        @Override public void setAlpha(int a) { p.setAlpha(a); }
        @Override public void setColorFilter(android.graphics.ColorFilter f) { p.setColorFilter(f); }
        @Override public int getOpacity() { return android.graphics.PixelFormat.TRANSLUCENT; }
    }

    /** Genisligi CONTENT_MAX_DP ile sinirli dikey dizilim (tablet/yatay ekranda okunakli satir). */
    private LinearLayout capped() {
        final int max = dp(CONTENT_MAX_DP);
        LinearLayout l = new LinearLayout(this) {
            @Override protected void onMeasure(int w, int h) {
                if (android.view.View.MeasureSpec.getSize(w) > max)
                    w = android.view.View.MeasureSpec.makeMeasureSpec(max, android.view.View.MeasureSpec.EXACTLY);
                super.onMeasure(w, h);
            }
        };
        l.setOrientation(LinearLayout.VERTICAL);
        return l;
    }

    private LinearLayout.LayoutParams matchWrap() {
        return new LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT);
    }

    private Button button(String text, android.view.View.OnClickListener l) {
        return button(text, C_BTN, l);
    }

    /** Dolu (renkli) ya da tonlu (C_BTN) buton. Renk anlam tasir: mavi birincil, yesil kayit, kirmizi durdur, amber isaret. */
    private Button button(String text, int color, android.view.View.OnClickListener l) {
        Button b = new Button(this);
        b.setText(text);
        b.setAllCaps(false);
        b.setTextSize(T_BTN);
        b.setMinHeight(dp(52));
        b.setMinimumHeight(dp(52));
        b.setPadding(dp(S_M), dp(S_S), dp(S_M), dp(S_S));
        b.setStateListAnimator(null);
        tint(b, color);
        LinearLayout.LayoutParams lp = matchWrap();
        lp.setMargins(0, dp(S_XS), 0, dp(S_XS));
        b.setLayoutParams(lp);
        b.setOnClickListener(l);
        return b;
    }

    /** Cerceveli (ikincil/uyari) buton: dolgusuz, renkli kenar ve yazi. */
    private Button outlined(String text, int color, android.view.View.OnClickListener l) {
        Button b = button(text, C_BTN, l);
        b.setTextColor(color == C_SUB ? C_TEXT : color);
        b.setBackground(ripple(rounded(C_CARD, R_BTN, color == C_SUB ? C_OUTLINE : color), R_BTN));
        return b;
    }

    private void tint(Button b, int color) {
        b.setBackground(ripple(rounded(color, R_BTN, 0), R_BTN));
        b.setTextColor(color == C_AMBER ? C_ON_AMBER : (color == C_BTN ? C_TEXT : 0xFFFFFFFF));
    }

    private LinearLayout card(LinearLayout parent, String heading) {
        LinearLayout c = new LinearLayout(this);
        c.setOrientation(LinearLayout.VERTICAL);
        c.setPadding(dp(S_L), dp(S_M), dp(S_L), dp(S_L));
        c.setBackground(rounded(C_CARD, R_CARD, 0));
        LinearLayout.LayoutParams lp = matchWrap();
        lp.setMargins(0, dp(S_S), 0, 0);
        parent.addView(c, lp);
        if (heading != null) {
            TextView h = new TextView(this);
            h.setText(heading);
            h.setTextSize(T_SECTION);
            h.setTypeface(Typeface.DEFAULT_BOLD);
            h.setTextColor(C_TEXT);
            h.setPadding(0, dp(S_XS), 0, dp(S_S));
            if (Build.VERSION.SDK_INT >= 28) h.setAccessibilityHeading(true);
            c.addView(h);
        }
        return c;
    }

    private LinearLayout row(LinearLayout parent) {
        LinearLayout r = new LinearLayout(this);
        r.setOrientation(LinearLayout.HORIZONTAL);
        parent.addView(r, matchWrap());
        return r;
    }

    /** Yan yana iki buton icin: aralarinda 8dp bosluk. */
    private LinearLayout.LayoutParams weight(boolean first) {
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, LinearLayout.LayoutParams.WRAP_CONTENT, 1f);
        lp.setMargins(first ? 0 : dp(S_XS), dp(S_XS), first ? dp(S_XS) : 0, dp(S_XS));
        return lp;
    }

    /** Grup etiketi: ustte genis, altta dar bosluk (basliga ait oldugu gruba yapisik). */
    private TextView subLabel(String t) {
        TextView v = new TextView(this);
        v.setText(t);
        v.setTextSize(T_LABEL);
        v.setTypeface(Typeface.DEFAULT_BOLD);
        v.setTextColor(C_SUB);
        v.setPadding(0, dp(S_L), 0, dp(S_XS));
        return v;
    }

    /** Aciklama notu (grup etiketi degil). */
    private TextView note(String t) {
        TextView v = new TextView(this);
        v.setText(t);
        v.setTextSize(T_LABEL);
        v.setTextColor(C_SUB);
        v.setLineSpacing(0, 1.15f);
        v.setPadding(0, dp(S_S), 0, 0);
        return v;
    }

    private CheckBox check(LinearLayout parent, String t) {
        CheckBox c = new CheckBox(this);
        c.setText(t);
        c.setChecked(true);
        c.setTextColor(C_TEXT);
        c.setTextSize(T_BODY);
        c.setMinHeight(dp(48));
        c.setButtonTintList(android.content.res.ColorStateList.valueOf(C_PRIMARY_LINE));
        c.setPadding(dp(S_S), dp(S_XS), 0, dp(S_XS));
        parent.addView(c);
        return c;
    }

    /** Ust seritteki durum etiketi: kayit / bagli / bagli degil. Sadece gorunum. */
    private void updateChip() {
        runOnUiThread(() -> {
            if (chip == null) return;
            String t; int col, dotCol;
            if (logging) { t = gearMode ? "ŞANZIMAN KAYDI" : "KAYIT"; col = C_RED; dotCol = 0xFFFFFFFF; }
            else if (elm != null) { t = "BAĞLI"; col = C_GREEN; dotCol = 0xFFFFFFFF; }
            else { t = "BAĞLI DEĞİL"; col = C_BTN; dotCol = C_GRAY; }
            chip.setText(t);
            chip.setTextColor(col == C_BTN ? C_SUB : 0xFFFFFFFF);
            chip.setBackground(rounded(col, 20, col == C_BTN ? C_OUTLINE : 0));
            chip.setCompoundDrawablesRelativeWithIntrinsicBounds(dot(dotCol, 8), null, null, null);
            chip.setContentDescription("Durum: " + t);
        });
    }

    /** Kayit basladiginda/bittiginde dugme metinleri, renkleri ve ISARET seridi. Sadece gorunum. */
    private void recordingUi(boolean rec) {
        runOnUiThread(() -> {
            bLog.setText(rec ? "Kaydı durdur" : "Kaydı başlat");
            tint(bLog, rec ? C_RED : C_GREEN);
            bGearLog.setText(rec ? "Kaydı durdur" : GEAR_BTN);
            tint(bGearLog, rec ? C_RED : C_BTN);
            if (markBar != null) markBar.setVisibility(rec ? android.view.View.VISIBLE : android.view.View.GONE);
            updateChip();
        });
    }

    private int dp(int v) {
        return (int) (v * getResources().getDisplayMetrics().density);
    }

    private void log(String s) {
        runOnUiThread(() -> {
            logLines.addLast(s);
            while (logLines.size() > 150) logLines.removeFirst();
            StringBuilder sb = new StringBuilder();
            for (String l : logLines) sb.append(l).append('\n');
            logView.setText(sb.toString());
        });
    }

    private void setStatus(String s) {
        runOnUiThread(() -> status.setText(s));
        updateChip();
        log("# " + s);
    }

    private void toast(String s) {
        runOnUiThread(() -> Toast.makeText(this, s, Toast.LENGTH_LONG).show());
    }

    private static String stamp() {
        return new SimpleDateFormat("yyyyMMdd_HHmmss", Locale.US).format(new Date());
    }

    // ---------------------------------------------------------------- konum izni

    private boolean hasLocationPermission() {
        return Build.VERSION.SDK_INT < 23
                || checkSelfPermission(LOC_FINE) == PackageManager.PERMISSION_GRANTED
                || checkSelfPermission(LOC_COARSE) == PackageManager.PERMISSION_GRANTED;
    }

    /** Isaretli kutularin gerektirdigi izinleri hemen sorar (kayit baslamadan). */
    private void askPhonePerms() {
        if (Build.VERSION.SDK_INT < 23) return;
        List<String> need = new ArrayList<>();
        if (cbSensors.isChecked() && !hasLocationPermission()) { need.add(LOC_FINE); need.add(LOC_COARSE); }
        if (cbAudio.isChecked() && !hasMicPermission()) need.add(MIC);
        if (!need.isEmpty()) requestPermissions(need.toArray(new String[0]), 3);
    }

    private void permStatus() {
        String msg = "Konum (GPS): " + (hasLocationPermission() ? "VERILDI" : "YOK")
                + "\nMikrofon (ses kaydi): " + (hasMicPermission() ? "VERILDI" : "YOK")
                + "\n\nIzin yoksa once 'Izin iste'yi dene. Telefon artik sormuyorsa 'Ayarlari ac' > Izinler'den elle ver"
                + " (konum icin 'Uygulama kullanilirken' ve 'Tam konum').";
        new AlertDialog.Builder(this)
                .setTitle("Telefon izinleri")
                .setMessage(msg)
                .setPositiveButton("Izin iste", (d, w) -> {
                    cbSensors.setChecked(true);
                    cbAudio.setChecked(true);
                    askPhonePerms();
                })
                .setNeutralButton("Ayarlari ac", (d, w) -> openAppSettings())
                .setNegativeButton("Kapat", null)
                .show();
    }

    private void openAppSettings() {
        try {
            Intent in = new Intent(android.provider.Settings.ACTION_APPLICATION_DETAILS_SETTINGS);
            in.setData(Uri.parse("package:" + getPackageName()));
            startActivity(in);
        } catch (Exception ex) {
            toast("Ayarlar acilamadi: Ayarlar > Uygulamalar > OBDKayit > Izinler");
        }
    }

    @Override
    public void onRequestPermissionsResult(int code, String[] perms, int[] results) {
        if (code == 3) {
            List<String> denied = new ArrayList<>();
            boolean blocked = false;
            for (int i = 0; i < perms.length && i < results.length; i++) {
                if (results[i] == PackageManager.PERMISSION_GRANTED) continue;
                if (perms[i].equals(LOC_COARSE) && hasLocationPermission()) continue;
                if (perms[i].equals(BT_CONNECT)) continue;   // Bluetooth izni baglanirken ayrica sorulur
                String n = perms[i].equals(MIC) ? "mikrofon" : "konum";
                if (!denied.contains(n)) denied.add(n);
                if (!shouldShowRequestPermissionRationale(perms[i])) blocked = true;
            }
            if (denied.isEmpty()) { toast("Izinler tamam"); return; }
            if (blocked) {
                new AlertDialog.Builder(this)
                        .setTitle("Izin verilmedi: " + denied)
                        .setMessage("Telefon bu izni artik sormuyor. Ayarlardan elle vermen gerekiyor: Izinler > "
                                + (denied.contains("konum") ? "Konum > 'Uygulama kullanilirken' ve 'Tam konum' " : "")
                                + (denied.contains("mikrofon") ? "Mikrofon > 'Uygulama kullanilirken'" : ""))
                        .setPositiveButton("Ayarlari ac", (d, w) -> openAppSettings())
                        .setNegativeButton("Simdilik gec", null)
                        .show();
            } else {
                toast("Izin verilmedi: " + denied + ". Kayit bu veriler olmadan calisir.");
            }
            return;
        }
        if (code == 2 && pendingLogStart) {
            if (!hasLocationPermission()) toast("Konum izni yok: kayit GPS'siz basliyor (ivme ve basinc yine yazilir)");
            if (!logging) toggleLogging(pendingGear);
            pendingLogStart = false;
            showGuide();
        }
    }

    // ---------------------------------------------------------------- rehberli senaryo

    private void chooseGuide() {
        String[] names = new String[Guide.ALL.length];
        for (int i = 0; i < names.length; i++) names[i] = Guide.ALL[i].title;
        new AlertDialog.Builder(this)
                .setTitle("Hangi senaryo?")
                .setItems(names, (d, w) -> {
                    guide = Guide.ALL[w];
                    guideStep = 0;
                    guideTag = guide.tag;
                    showGuide();
                })
                .setNegativeButton("Vazgec", null)
                .show();
    }

    private void closeGuide() {
        guide = null;
        guideTag = null;
        showGuide();
    }

    private void showGuide() {
        runOnUiThread(() -> {
            if (guide == null) {
                guideBox.setVisibility(android.view.View.GONE);
                return;
            }
            guideBox.setVisibility(android.view.View.VISIBLE);
            Guide.Step st = guide.steps[guideStep];
            boolean lastStep = guideStep == guide.steps.length - 1;
            guideText.setText(guide.title + "\nAdım " + (guideStep + 1) + "/" + guide.steps.length + "\n\n" + st.text);
            String label;
            switch (st.act) {
                case CONNECT: label = elm != null ? "Bağlıyım, devam" : "Bağlan"; break;
                case SCAN: label = "Tam taramayı başlat"; break;
                case LOG_START: label = logging ? "Kayıt sürüyor, devam" : "Kaydı başlat"; break;
                case GEAR_LOG_START: label = logging ? "Kayıt sürüyor, devam" : "Şanzıman kaydını başlat"; break;
                case LOG_STOP: label = "Kaydı durdur"; break;
                default: label = lastStep ? "Bitir" : "Yaptım, devam";
            }
            guideAct.setText(label);
        });
    }

    private void nextGuideStep() {
        if (guide == null) return;
        if (logging) {
            // Rehber adimi kayitta otomatik isaretlenir: elle ISARET KOY'a basmak gerekmez
            pendingGuideStep = String.valueOf(guideStep + 1);
            log("Rehber adimi " + (guideStep + 1) + " gecildi");
        }
        guideStep++;
        if (guideStep >= guide.steps.length) {
            toast(guide.title + " tamamlandi");
            guide = null;   // guideTag, sonradan gelen aciklama penceresi icin isi basladiginda alinmis oldu
            guideTag = null;
        }
        showGuide();
    }

    private void guideAction() {
        if (guide == null) return;
        Guide.Step st = guide.steps[guideStep];
        switch (st.act) {
            case CONNECT:
                if (elm == null) {
                    if (device == null) { toast("Once 'Cihaz sec' ile adaptoru sec"); chooseDevice(); return; }
                    connect();
                }
                nextGuideStep();
                break;
            case SCAN:
                if (elm == null) { toast("Baglanti henuz kurulmadi; durum satirinda BAGLANDI yazmasini bekle"); return; }
                if (logging) { toast("Once kaydi durdur"); return; }
                fullScan();
                nextGuideStep();
                break;
            case LOG_START:
            case GEAR_LOG_START:
                if (elm == null) { toast("Baglanti henuz kurulmadi; durum satirinda BAGLANDI yazmasini bekle"); return; }
                if (!logging) toggleLogging(st.act == Guide.Act.GEAR_LOG_START);
                if (logging) nextGuideStep();   // konum izni soruluyorsa izin cevabindan sonra tekrar basilir
                break;
            case LOG_STOP:
                if (logging) toggleLogging();
                nextGuideStep();
                break;
            default:
                nextGuideStep();
        }
    }

    // ---------------------------------------------------------------- Bluetooth

    private boolean hasBtPermission() {
        if (Build.VERSION.SDK_INT >= 31
                && checkSelfPermission(BT_CONNECT) != PackageManager.PERMISSION_GRANTED) {
            requestPermissions(new String[]{BT_CONNECT}, 1);
            return false;
        }
        return true;
    }

    private void chooseDevice() {
        if (!hasBtPermission()) return;
        BluetoothAdapter ad = BluetoothAdapter.getDefaultAdapter();
        if (ad == null) { toast("Bu telefonda Bluetooth yok"); return; }
        if (!ad.isEnabled()) { toast("Once Bluetooth'u ac"); return; }
        try {
            final List<BluetoothDevice> list = new ArrayList<>(ad.getBondedDevices());
            if (list.isEmpty()) {
                toast("Eslesmis cihaz yok. Ayarlar > Bluetooth'tan ELM327'yi eslestir (PIN genelde 1234)");
                return;
            }
            String[] names = new String[list.size()];
            for (int i = 0; i < list.size(); i++) {
                String n = list.get(i).getName();
                names[i] = (n == null ? "?" : n) + "  " + list.get(i).getAddress();
            }
            new AlertDialog.Builder(this)
                    .setTitle("ELM327'yi sec")
                    .setItems(names, (d, which) -> {
                        device = list.get(which);
                        bDevice.setText("Cihaz: " + names[which]);
                    })
                    .show();
        } catch (SecurityException e) {
            toast("Bluetooth izni gerekli");
        }
    }

    private void connect() {
        if (device == null) { toast("Once cihaz sec"); return; }
        if (!hasBtPermission()) return;
        if (logging) { toast("Once kaydi durdur"); return; }
        worker.execute(() -> {
            try {
                Elm old = elm;
                if (old != null) old.close();
                elm = null;
                setStatus("ELM327'ye baglaniliyor...");
                Elm e = Elm.connect(device);
                closeTraffic();
                trafficName = "iletisim_" + stamp() + ".txt";
                traffic = new FileWriter(new File(dir, trafficName));
                e.setTraffic(traffic);
                elm = e;
                initGeneric(true);
            } catch (SecurityException e) {
                setStatus("Bluetooth izni yok");
            } catch (IOException e) {
                elm = null;
                setStatus("Baglanti hatasi: " + e.getMessage());
            }
        });
    }

    private void closeTraffic() {
        if (traffic != null) {
            try { traffic.close(); } catch (IOException ignored) { }
            traffic = null;
        }
    }

    /** ELM327'yi standart OBD2 icin hazirlar. first=true ise protokolu otomatik bulur. */
    private void initGeneric(boolean first) throws IOException {
        Elm e = elm;
        if (e == null) throw new IOException("Bagli degil");
        if (first) {
            String ver = e.cmd("ATZ", 5000);
            log("ELM: " + ver.replace("\n", " "));
        } else {
            if (!isCan) {
                // ELM327 K-line oturumunu canli tutuyor; kapat ve beynin oturumu birakmasi icin bekle (P3max 5 sn)
                e.cmd("ATPC");
                sleep(6000);
            }
            e.cmd("ATD", 3000);
            e.cmd("ATAR");   // konsoldan kalmis alici filtrelerini (ATCRA) temizle
        }
        e.cmd("ATE0");
        e.cmd("ATL0");
        e.cmd("ATS0");
        e.cmd("ATH0");
        e.cmd("ATAT1");
        e.cmd(first ? "ATSP0" : "ATSP" + protocolNum);
        if (first) setStatus("Araca baglaniliyor (protokol araniyor, 10-20 sn)...");
        String r = e.cmd("0100", 20000);
        if (first && Obd.payload(r, "4100") == null) {
            // Ilk denemede "UNABLE TO CONNECT" sik goruluyor (hat onceki oturumdan mesgul): bekle, bir kez daha dene
            log("Ilk baglanti denemesi cevapsiz, 4 sn sonra tekrar deneniyor...");
            sleep(4000);
            e.cmd("ATPC");
            r = e.cmd("0100", 20000);
        }
        if (!first && Obd.payload(r, "4100") == null) {
            // K-line'da beyin hemen yeniden baslatmayi kabul etmeyebilir: bekle, tekrar dene, olmazsa otomatik mod
            sleep(3000);
            e.cmd("ATPC");
            r = e.cmd("0100", 10000);
            if (Obd.payload(r, "4100") == null) {
                e.cmd("ATSP0");
                r = e.cmd("0100", 20000);
            }
            log("Standart moda donus: " + (Obd.payload(r, "4100") != null ? "tamam" : "cevap yok, Baglan'a tekrar bas"));
        }
        if (first) {
            String dpn = e.cmd("ATDPN").trim();
            if (dpn.length() >= 2 && dpn.charAt(0) == 'A') dpn = dpn.substring(1);   // "A5" = otomatik bulunan 5
            protocolNum = (!dpn.isEmpty() && "123456789ABC".indexOf(dpn.charAt(0)) >= 0)
                    ? dpn.substring(0, 1) : "0";
            isCan = "6789".indexOf(protocolNum.charAt(0)) >= 0;
            String dp = e.cmd("ATDP");
            String v = e.cmd("ATRV");
            if (Obd.payload(r, "4100") == null) {
                setStatus("ELM327 bagli ama arac cevap vermedi. Kontak acik mi? Cevap: "
                        + r.replace("\n", " "));
            } else {
                setStatus("BAGLANDI | " + dp + " | voltaj " + v);
            }
        }
    }

    // ---------------------------------------------------------------- tam tarama

    private void fullScan() {
        if (elm == null) { toast("Once baglan"); return; }
        if (logging) { toast("Once kaydi durdur"); return; }
        final String tag = guideTag;
        worker.execute(() -> {
            File f = new File(dir, "rapor_" + stamp() + ".txt");
            try (PrintWriter pw = new PrintWriter(new FileWriter(f))) {
                Elm e = elm;
                ensureClean(e);
                pw.println("OBD Kayit tam tarama  " + new Date());
                pw.println("Cihaz: " + (device != null ? device.getAddress() : "?"));

                setStatus("Tarama: adaptor bilgisi...");
                pw.println("\n== Adaptor ==");
                for (String c : new String[]{"ATI", "AT@1", "ATDP", "ATDPN", "ATRV"}) {
                    pw.println(c + " -> " + e.cmd(c).replace("\n", " | "));
                }

                setStatus("Tarama: desteklenen PID'ler...");
                pw.println("\n== Desteklenen PID'ler (mod 01) ==");
                supported.clear();
                for (int base = 0; base <= 0xE0; base += 0x20) {
                    String r = e.cmd(String.format(Locale.US, "01%02X", base), 6000);
                    pw.println(String.format(Locale.US, "01%02X -> ", base) + r.replace("\n", " | "));
                    if (!Obd.addSupported(r, base, supported)) break;
                }
                StringBuilder sl = new StringBuilder();
                for (int p : supported) sl.append(String.format(Locale.US, "%02X ", p));
                pw.println("Destekli: " + sl);

                setStatus("Tarama: " + supported.size() + " PID okunuyor...");
                pw.println("\n== Anlik degerler ==");
                for (int p : supported) {
                    String hx = String.format(Locale.US, "%02X", p);
                    String r = e.cmd("01" + hx);
                    int[] b = Obd.payload(r, "41" + hx);
                    pw.println(Obd.name(p) + " = " + Obd.decode(p, b) + "   [" + r.replace("\n", " | ") + "]");
                }

                setStatus("Tarama: arac kimligi (mod 09)...");
                pw.println("\n== Arac kimligi (mod 09) ==");
                for (String c : new String[]{"0900", "0902", "0904", "0906", "090A"}) {
                    String r = e.cmd(c, 6000);
                    pw.println(c + " -> " + r.replace("\n", " | ") + "   ascii: " + Obd.ascii(r));
                }

                setStatus("Tarama: ariza kodlari...");
                pw.println("\n== Ariza kodlari ==");
                String[][] modes = {{"03", "43", "Kayitli"}, {"07", "47", "Bekleyen"}, {"0A", "4A", "Kalici"}};
                for (String[] m : modes) {
                    String r = e.cmd(m[0], 6000);
                    List<String> codes = Obd.dtcs(r, m[1], isCan);
                    String txt;
                    if (r.replace(" ", "").contains(m[1])) txt = codes.isEmpty() ? "yok" : codes.toString();
                    else if (r.replace(" ", "").contains("7F" + m[0])) txt = "bu arac desteklemiyor";
                    else txt = "OKUNAMADI (cevap: " + r.replace("\n", " ") + ")";
                    pw.println(m[2] + ": " + txt + "   [" + r.replace("\n", " | ") + "]");
                    log(m[2] + " kodlar: " + txt);
                }

                pw.println("\n== Donmus kare (mod 02) ==");
                pw.println("020200 -> " + e.cmd("020200").replace("\n", " | "));
                for (int p : new int[]{0x04, 0x05, 0x0B, 0x0C, 0x0D, 0x0F, 0x10, 0x11, 0x22, 0x23}) {
                    if (!supported.contains(p)) continue;
                    String hx = String.format(Locale.US, "%02X", p);
                    String r = e.cmd("02" + hx + "00");
                    pw.println(Obd.name(p) + " = " + Obd.decode(p, Obd.payload(r, "42" + hx + "00"))
                            + "   [" + r.replace("\n", " | ") + "]");
                }
                pw.flush();

                psaScan(e, pw);
                if (!isCan) gearboxScan(e, pw);

                setStatus("Standart moda donuluyor...");
                initGeneric(false);
                setStatus("Tarama bitti: " + f.getName() + " | PSA: " + psaIds.size() + " tanimlayici");
                askDescription(f, "Tam tarama", tag);
            } catch (IOException ex) {
                setStatus("Tarama hatasi: " + ex.getMessage() + " (yarim rapor: " + f.getName() + ")");
            }
        });
    }

    /** PSA'ya ozel KWP2000 okuma taramasi. Sadece okuma servisleri (10 oturum, 1A, 18, 21, 3E). */
    private void psaScan(Elm e, PrintWriter pw) throws IOException {
        pw.println("\n== PSA KWP taramasi (sadece okuma) ==");
        psaHeader = null;
        psaRespFilter = null;
        psaSession = null;
        psaIds.clear();

        String[][] targets = isCan
                ? new String[][]{{"6A8", "688"}, {"7E0", "7E8"}}
                : new String[][]{{"8110F1", null}, {"8111F1", null}, {"8112F1", null}};

        for (String[] t : targets) {
            setStatus("PSA: " + t[0] + " adresi deneniyor...");
            pw.println("\n-- Baslik " + t[0] + " --");
            e.cmd("ATSH" + t[0]);
            if (isCan) {
                e.cmd("ATCRA" + t[1]);
                e.cmd("ATFCSH" + t[0]);
                e.cmd("ATFCSD300000");
                e.cmd("ATFCSM1");
            } else {
                kLineInit(e, t[0], pw);
            }
            String session = null;
            for (String s : new String[]{"10C0", "1081"}) {
                String r = e.cmd(s, 6000);
                pw.println(s + " -> " + r.replace("\n", " | "));
                if (Obd.rawMatch(r, "50") != null) { session = s; break; }
            }
            boolean alive = session != null;
            for (String c : new String[]{"1A80", "2180"}) {
                String r = e.cmd(c, 5000);
                pw.println(c + " -> " + r.replace("\n", " | "));
                if (!Obd.dataLines(r).isEmpty()) alive = true;
            }
            if (!alive) continue;

            psaHeader = t[0];
            psaRespFilter = t[1];
            psaSession = session;
            log("PSA beyin cevap verdi: " + t[0] + " oturum " + (session == null ? "acilamadi" : session));

            setStatus("PSA ariza kodlari okunuyor...");
            pw.println("\n-- Ariza kodlari (17 FF 00) --");
            String dr = e.cmd("17FF00", 6000);
            List<String> psaCodes = Sid803.parseDtcs(dr);
            if (psaCodes.isEmpty()) pw.println("yok / okunamadi");
            for (String pc : psaCodes) pw.println(pc);
            pw.println("ham: " + dr.replace("\n", " | "));
            if (!psaCodes.isEmpty()) log("PSA kodlar: " + psaCodes);

            setStatus("SID803 verileri okunuyor...");
            pw.println("\n-- SID803 verileri (isimli, kaynak: PSA-RE) --");
            for (int lid : Sid803.ALL_LIDS) {
                String hx = String.format(Locale.US, "%02X", lid);
                String r = e.cmd("21" + hx, 4000);
                int[] data = Obd.payload(r, "61" + hx);
                pw.println("\n[21 " + hx + "] " + (data == null ? "cevap yok: " + r.replace("\n", " | ")
                        : Obd.rawMatch(r, "61" + hx)));
                if (data == null) continue;
                for (String[] v : Sid803.decode(lid, data)) {
                    pw.println("  " + v[0] + " = " + v[1] + " " + v[2]);
                }
            }
            pw.flush();

            pw.println("\n-- Okuma tanimlayicilari (21 00..FF) --");
            for (int i = 0; i <= 0xFF; i++) {
                if (i % 16 == 0) {
                    setStatus("PSA 21xx taramasi: " + i + "/256, bulunan " + psaIds.size());
                    e.cmd("3E", 2000);   // oturumu canli tut
                }
                String id = String.format(Locale.US, "21%02X", i);
                String r = e.cmd(id, 3000);
                String pos = Obd.rawMatch(r, String.format(Locale.US, "61%02X", i));
                if (pos != null) {
                    psaIds.add(id);
                    pw.println(id + " -> " + pos);
                } else {
                    String neg = Obd.rawMatch(r, "7F21");
                    if (neg != null && !neg.startsWith("7F2112") && !neg.startsWith("7F2131")) {
                        pw.println(id + " -> RED " + neg);
                    }
                }
            }
            pw.println("Bulunan tanimlayicilar: " + psaIds);
            pw.flush();
            return;
        }
        pw.println("Hicbir PSA adresinden cevap gelmedi.");
    }

    // ---------------------------------------------------------------- surus kaydi

    private volatile boolean stayOnPsa = false;

    static final String GEAR_BTN = "Şanzıman kaydı başlat (sadece 0xA4, sadece okuma)";

    private void toggleLogging() { toggleLogging(false); }

    private void toggleLogging(boolean gear) {
        if (logging) {
            logging = false;
            recordingUi(false);
            return;
        }
        if (elm == null) { toast("Once baglan"); return; }
        if (gear && isCan) { toast("Sanziman kaydi sadece K-line baglantisinda calisir"); return; }
        final boolean withSensors = cbSensors.isChecked();
        final boolean withAudio = cbAudio.isChecked();
        List<String> need = new ArrayList<>();
        if (withSensors && !hasLocationPermission()) { need.add(LOC_FINE); need.add(LOC_COARSE); }
        if (withAudio && !hasMicPermission()) need.add(MIC);
        if (!need.isEmpty() && !pendingLogStart) {
            // Izin sorulur; cevap gelince kayit kendiliginden baslar (izin verilmezse ilgili kolon/dosya bos kalir)
            pendingLogStart = true;
            pendingGear = gear;
            requestPermissions(need.toArray(new String[0]), 2);
            return;
        }
        pendingLogStart = false;
        logging = true;
        gearMode = gear;
        recordingUi(true);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        if (gear) {
            final String gtag = guideTag;
            markCount = 0;
            pendingMark = 0;
            worker.execute(() -> runGearLogging(withSensors, withAudio && hasMicPermission(), gtag));
            return;
        }
        final boolean withPsa = cbPsa.isChecked();
        if (withPsa) ensurePsaDefaults();   // tarama yapilmadiysa: K-line'da motor beyni 0x10, CAN'de 6A8/688
        final String tag = guideTag;
        markCount = 0;
        pendingMark = 0;
        worker.execute(() -> runLogging(withPsa, withSensors, withAudio && hasMicPermission(), tag));
    }

    private volatile String lastC7Raw = null;

    /** SID803'te cevap veren ama PSA-RE'de tanimi olmayan bloklar (C7 canli degisiyor). */
    private static final int[] RAW_LIDS = {0xC7, 0x8A, 0xD1, 0xF0, 0xF1};

    /** Hizli degisen bloklar (devir, hiz, turbo, hava, ray, pedal, turbo konumu): her satirda okunur. */
    private static final Set<Integer> FAST_LIDS = new HashSet<>(Arrays.asList(
            0xC0, 0xCC, 0xC3, 0xC6, 0xC4, 0xC7));
    /** Orta hizli (enjektor duzeltmeleri, enjekte edilen miktar): 3 satirda bir. Gerisi 20 satirda bir. */
    private static final Set<Integer> MED_LIDS = new HashSet<>(Arrays.asList(0xC8));

    private static boolean due(int lid, int row) {
        if (FAST_LIDS.contains(lid)) return true;
        if (MED_LIDS.contains(lid)) return row % 3 == 0;
        return row % 20 == 0;
    }

    /** PSA oturumunu ac ve cevap veren bloklari bul. */
    // ---------------------------------------------------------------- ZF otomatik sanziman (K-line 0xA4)

    static final String ZF_HEADER = "81A4F1";
    static final int[] ZF_SCAN_LIDS = {0x80, 0x82, 0xA0, 0xC0, 0xC1, 0xC2, 0xFE};
    static final int[] ZF_LOG_LIDS = {0xC0, 0xC2, 0xC1};

    /** Tam taramanin sanziman bolumu: sadece okuma (oturum, kimlik, ariza kodlari, bloklar, 21 xx taramasi). */
    private void gearboxScan(Elm e, PrintWriter pw) throws IOException {
        pw.println("\n== Otomatik sanziman (ZF, K-line 0xA4, sadece okuma) ==");
        setStatus("Sanziman beynine baglaniliyor (0xA4)...");
        kLineInit(e, ZF_HEADER, pw);
        String r = e.cmd("10C0", 6000);
        pw.println("10C0 -> " + r.replace("\n", " | "));
        if (Obd.rawMatch(r, "50") == null) {
            r = e.cmd("81", 4000);
            pw.println("81 -> " + r.replace("\n", " | "));
        }
        setStatus("Sanziman ariza kodlari...");
        String dr = e.cmd("17FF00", 6000);
        pw.println("\n-- Sanziman ariza kodlari (17 FF 00) --");
        List<String> codes = Sid803.parseZfDtcs(dr);
        pw.println(codes.isEmpty() ? "yok / okunamadi" : String.join("\n", codes));
        pw.println("ham: " + dr.replace("\n", " | "));
        if (!codes.isEmpty()) log("Sanziman kodlari: " + codes);
        setStatus("Sanziman verileri okunuyor...");
        pw.println("\n-- Sanziman verileri (isimli, kaynak: PSA-RE BVA_ZF) --");
        for (int lid : ZF_SCAN_LIDS) {
            String hx = String.format(Locale.US, "%02X", lid);
            String rr = e.cmd("21" + hx, 4000);
            int[] data = Obd.payload(rr, "61" + hx);
            pw.println("\n[21 " + hx + "] " + (data == null ? "cevap yok: " + rr.replace("\n", " | ") : Obd.rawMatch(rr, "61" + hx)));
            if (data == null) continue;
            for (String[] v : Sid803.decode(lid, data, ZfData.PARAMS)) {
                String lab = Sid803.zfEnum(lid, v[0], v[1]);
                pw.println("  " + v[0] + " = " + v[1] + " " + v[2] + (lab == null ? "" : " (" + lab + ")"));
            }
        }
        pw.flush();
        pw.println("\n-- Sanziman okuma tanimlayicilari (21 00..FF) --");
        int found = 0;
        for (int i = 0; i <= 0xFF; i++) {
            if (i % 16 == 0) {
                setStatus("Sanziman 21xx taramasi: " + i + "/256, bulunan " + found);
                e.cmd("3E", 2000);
            }
            String id = String.format(Locale.US, "21%02X", i);
            String rr = e.cmd(id, 3000);
            String pos = Obd.rawMatch(rr, String.format(Locale.US, "61%02X", i));
            if (pos != null) { pw.println(id + " -> " + pos); found++; }
        }
        pw.println("Cevap veren: " + found);
        log("Sanziman taramasi: " + found + " blok cevap verdi");
        pw.flush();
    }

    /**
     * Surus kaydi: motor oturumu acikken sanzimani da okumayi dener. Once dogrudan 21 C0, olmazsa 81 ve 10 C0 ile
     * ikinci oturum. Her durumda baslik motora geri doner ve motorun hala cevap verdigi kontrol edilir.
     */
    private boolean attachGearbox(Elm e, String sfx) throws IOException {
        e.cmd("ATSH" + ZF_HEADER);
        boolean ok = Obd.payload(e.cmd("21C0" + sfx, 2500), "61C0") != null;
        if (!ok) {
            log("Sanziman: dogrudan okuma yok, ikinci oturum deneniyor (81, 10C0)");
            e.cmd("81", 3000);
            e.cmd("10C0", 3000);
            ok = Obd.payload(e.cmd("21C0" + sfx, 2500), "61C0") != null;
        }
        e.cmd("ATSH" + psaHeader);
        if (Obd.payload(e.cmd("21C0" + sfx, 2500), "61C0") == null) {
            log("Sanziman denemesinden sonra motor cevap vermedi, motor oturumu yenileniyor");
            switchToPsa(e, true);
            if (ok) {
                // ikinci deneme: motor yeniden acildiktan sonra sanziman hala okunuyor mu
                e.cmd("ATSH" + ZF_HEADER);
                ok = Obd.payload(e.cmd("21C0" + sfx, 2500), "61C0") != null;
                e.cmd("ATSH" + psaHeader);
                if (Obd.payload(e.cmd("21C0" + sfx, 2500), "61C0") == null) { switchToPsa(e, true); ok = false; }
            }
        }
        log(ok ? "Sanziman (0xA4) kayda eklendi" : "Sanziman kayitta okunamadi, sadece motor kaydediliyor");
        return ok;
    }

    private List<Integer> openPsaAndProbe(Elm e) throws IOException {
        List<Integer> lids = new ArrayList<>();
        switchToPsa(e, true);
        for (int lid : Sid803.LIVE_LIDS) {
            String hx = String.format(Locale.US, "%02X", lid);
            if (Obd.payload(e.cmd("21" + hx, 3000), "61" + hx) != null) lids.add(lid);
        }
        return lids;
    }

    private static String zfSel(String v) {
        if (v == null) return "-";
        String l = Sid803.zfEnum(0xC2, "SELECTOR_POSITION", v);
        return l == null ? v : l;
    }

    private void addMark() {
        if (!logging) { toast("Isaret sadece kayit sirasinda konur"); return; }
        markCount++;
        pendingMark = markCount;
        log("ISARET " + markCount);
        toast("Isaret " + markCount);
    }

    private boolean hasMicPermission() {
        return Build.VERSION.SDK_INT < 23 || checkSelfPermission(MIC) == PackageManager.PERMISSION_GRANTED;
    }

    private void runLogging(boolean withPsa, boolean withSensors, boolean withAudio, String tag) {
        Elm e = elm;
        File f = new File(dir, "surus_" + stamp() + ".csv");
        PhoneSensors sens = null;
        android.media.MediaRecorder rec = null;
        long audioT0 = 0;
        try (PrintWriter pw = new PrintWriter(new FileWriter(f))) {
            if (withSensors) {
                sens = new PhoneSensors(this);
                sens.start(hasLocationPermission());
                log("Telefon sensorleri: GPS " + (sens.gpsOn ? "acik" : "kapali (izin yok)") + ", ivme " + sens.accelType);
            }
            // iletisim dosyasi kayit sirasinda da yazilir (sorun cikarsa nedenini gorebilmek icin)
            ensureClean(e);
            List<Integer> lids = new ArrayList<>();
            boolean psaOnly = false;
            if (withPsa) {
                setStatus("PSA baglantisi kuruluyor (6-15 sn)...");
                lids = openPsaAndProbe(e);
                if (lids.isEmpty()) {
                    log("PSA ilk denemede cevap vermedi, tekrar deneniyor...");
                    lids = openPsaAndProbe(e);
                }
                if (!lids.isEmpty() && !isCan) {
                    psaOnly = true;   // K-line: baslik degistirmeden sadece PSA bloklari (devir, hiz, su, turbo zaten icinde)
                    log("PSA kaydi: " + lids.size() + " blok, sadece PSA basligi kullaniliyor");
                } else if (lids.isEmpty()) {
                    log("PSA bloklarindan cevap gelmedi, sadece standart veri kaydediliyor");
                    if (isCan) switchToGeneric(e); else initGeneric(false);
                } else {
                    switchToGeneric(e);
                }
            }

            if (!withPsa && !isCan && Obd.payload(e.cmd("010C", 3000), "410C") == null) {
                // Onceki PSA oturumundan kalmis olabilir: standart moda temiz donus
                log("Standart cevap yok, standart moda donuluyor...");
                initGeneric(false);
            }

            List<Integer> pids = new ArrayList<>();
            if (!psaOnly) {
                if (supported.isEmpty()) {
                    setStatus("Desteklenen PID'ler bulunuyor...");
                    for (int base = 0; base <= 0xE0; base += 0x20) {
                        String r = e.cmd(String.format(Locale.US, "01%02X", base), 6000);
                        if (!Obd.addSupported(r, base, supported)) break;
                    }
                }
                for (int p : supported) {
                    if (SKIP_IN_LOG.contains(p)) continue;
                    if (withPsa && !LOG_WITH_PSA.contains(p)) continue;
                    pids.add(p);
                }
            }

            // Hizlandirma: komut sonuna "1" eklenirse ELM327 tek cevabi alinca beklemeden doner (v1.3+).
            // Adaptor desteklemiyorsa eksiz devam edilir.
            String sfx = "";
            if (psaOnly) {
                long ta = System.currentTimeMillis();
                String r0 = e.cmd("21C0", 2000);
                long tb = System.currentTimeMillis();
                String r1 = e.cmd("21C01", 2000);
                long tc = System.currentTimeMillis();
                if (Obd.payload(r1, "61C0") != null) {
                    sfx = "1";
                    log(String.format(Locale.US, "Hizli okuma acik: blok basina %d ms yerine %d ms", tb - ta, tc - tb));
                } else {
                    log("Adaptor hizli okumayi desteklemiyor, normal hizda devam (" + (tb - ta) + " ms/blok)");
                }
            }

            boolean zf = false;
            if (psaOnly && !isCan) {
                setStatus("Sanziman beyni (0xA4) kayda eklenmeye calisiliyor...");
                zf = attachGearbox(e, sfx);
            }
            int zfMiss = 0;

            // Anlami bilinmeyen ama cevap veren bloklar: ham hex olarak kaydedilir (sonradan cozulebilsin)
            List<Integer> rawLids = new ArrayList<>();
            if (psaOnly) {
                for (int lid : RAW_LIDS) {
                    String hx = String.format(Locale.US, "%02X", lid);
                    if (Obd.rawMatch(e.cmd("21" + hx, 3000), "61" + hx) != null) rawLids.add(lid);
                }
            }

            StringBuilder head = new StringBuilder("zaman,saniye");
            for (int p : pids) head.append(',').append(Obd.name(p));
            for (int lid : lids) for (String c : Sid803.columns(lid)) head.append(',').append(c);
            for (int lid : rawLids) head.append(',').append(String.format(Locale.US, "%02X_ham_hex", lid));
            if (zf) for (int zl : ZF_LOG_LIDS) for (String c : Sid803.columns(zl, ZfData.PARAMS, "SANZ_")) head.append(',').append(c);
            head.append(",yeniden_baglanma");
            if (sens != null) head.append(',').append(PhoneSensors.HEADER);
            head.append(",isaret,rehber_adimi");
            if (withAudio) head.append(",ses_kaydi_sn");
            pw.println(head);
            if (withAudio) {
                String fn = f.getName();
                File af = new File(dir, fn.substring(0, fn.length() - 4) + "_ses.m4a");
                try {
                    rec = new android.media.MediaRecorder();
                    rec.setAudioSource(android.media.MediaRecorder.AudioSource.MIC);
                    rec.setOutputFormat(android.media.MediaRecorder.OutputFormat.MPEG_4);
                    rec.setAudioEncoder(android.media.MediaRecorder.AudioEncoder.AAC);
                    rec.setAudioSamplingRate(44100);
                    rec.setAudioEncodingBitRate(128000);
                    rec.setOutputFile(af.getAbsolutePath());
                    rec.prepare();
                    rec.start();
                    audioT0 = System.currentTimeMillis();
                    log("Ses kaydi basladi: " + af.getName());
                } catch (Exception ex) {
                    log("Ses kaydi baslatilamadi: " + ex.getMessage());
                    try { if (rec != null) rec.release(); } catch (Exception ignored) { }
                    rec = null;
                }
            }

            setStatus("KAYIT: " + f.getName() + " (" + pids.size() + " PID"
                    + (lids.isEmpty() ? "" : " + " + lids.size() + " PSA blok") + ")");
            long t0 = System.currentTimeMillis();
            int rows = 0, misses = 0, reconnects = 0;
            SimpleDateFormat tf = new SimpleDateFormat("HH:mm:ss.SSS", Locale.US);
            java.util.Map<String, String> last = new java.util.HashMap<>();
            while (logging) {
                StringBuilder row = new StringBuilder();
                row.append(tf.format(new Date())).append(',')
                        .append(String.format(Locale.US, "%.2f", (System.currentTimeMillis() - t0) / 1000.0));
                for (int p : pids) {
                    if (!logging) break;
                    String hx = String.format(Locale.US, "%02X", p);
                    String v = Obd.decode(p, Obd.payload(e.cmd("01" + hx, 2000), "41" + hx));
                    row.append(',').append(v);
                    last.put("01_" + hx, v);
                }
                if (!lids.isEmpty() && logging) {
                    if (!psaOnly) switchToPsa(e, false);
                    for (int lid : lids) {
                        String hx = String.format(Locale.US, "%02X", lid);
                        int[] data = null;
                        if (due(lid, rows)) {
                            String resp = e.cmd("21" + hx + sfx, 2000);
                            data = Obd.payload(resp, "61" + hx);
                            if (lid == 0xC7) lastC7Raw = Obd.rawMatch(resp, "61C7");
                            if (data == null) misses++; else misses = 0;
                        }
                        for (String[] v : Sid803.decode(lid, data)) {
                            row.append(',').append(v[1]);
                            if (data != null) last.put(hx + "_" + v[0], v[1]);
                        }
                    }
                    if (!psaOnly) switchToGeneric(e);
                }
                for (int lid : rawLids) {
                    if (!logging) break;
                    String hx = String.format(Locale.US, "%02X", lid);
                    String raw;
                    if (lids.contains(lid)) { raw = lastC7Raw; lastC7Raw = null; }   // C7 zaten okundu, tekrar sorma
                    else raw = due(lid, rows) ? Obd.rawMatch(e.cmd("21" + hx + sfx, 2000), "61" + hx) : null;
                    row.append(',').append(raw == null ? "" : raw);
                }
                if (zf) {
                    if (logging) e.cmd("ATSH" + ZF_HEADER);
                    boolean any = false;
                    for (int zl : ZF_LOG_LIDS) {
                        String hx = String.format(Locale.US, "%02X", zl);
                        int[] data = null;
                        if (logging && (zl != 0xC1 || rows % 5 == 0)) {
                            data = Obd.payload(e.cmd("21" + hx + sfx, 2000), "61" + hx);
                            if (data != null) any = true;
                        }
                        for (String[] v : Sid803.decode(zl, data, ZfData.PARAMS)) {
                            row.append(',').append(v[1]);
                            if (data != null) last.put("SANZ" + hx + "_" + v[0], v[1]);
                        }
                    }
                    e.cmd("ATSH" + psaHeader);
                    zfMiss = any ? 0 : zfMiss + 1;
                    if (zfMiss >= 6) {
                        zf = false;
                        log("Sanziman 6 satirdir cevap vermiyor; bu kayitta sanziman okumasi durduruldu (kolonlar bos kalir)");
                    }
                } else if (head.indexOf("SANZ_") >= 0) {
                    for (int zl : ZF_LOG_LIDS) for (int k = 0; k < Sid803.columns(zl, ZfData.PARAMS, "").size(); k++) row.append(',');
                }
                row.append(',').append(reconnects);
                String gpsSpeed = "-";
                if (sens != null) {
                    String snap = sens.snapshot();
                    row.append(',').append(snap);
                    String[] parts = snap.split(",", -1);
                    if (parts.length > 2 && !parts[2].isEmpty()) gpsSpeed = parts[2];
                }
                int mk = pendingMark;
                pendingMark = 0;
                row.append(',').append(mk > 0 ? String.valueOf(mk) : "");
                String gs = pendingGuideStep;
                pendingGuideStep = null;
                row.append(',').append(gs != null ? gs : "");
                if (withAudio) row.append(',').append(rec != null
                        ? String.format(Locale.US, "%.2f", (System.currentTimeMillis() - audioT0) / 1000.0) : "");
                if (!logging) break;
                pw.println(row);
                pw.flush();
                rows++;

                if (misses >= 4 && logging) {
                    // Arka arkaya cevap yok: oturum dusmus olabilir, yeniden kur
                    reconnects++;
                    log("PSA cevap vermiyor, yeniden baglaniliyor (" + reconnects + ")...");
                    setStatus("KAYIT: baglanti yenileniyor (" + reconnects + ")...");
                    try {
                        if (psaOnly || !isCan) switchToPsa(e, true); else switchToGeneric(e);
                        if (!psaOnly) switchToGeneric(e);
                        if (psaOnly && head.indexOf("SANZ_") >= 0) { zf = attachGearbox(e, sfx); zfMiss = 0; }
                    } catch (IOException ex) {
                        log("Yeniden baglanma hatasi: " + ex.getMessage());
                    }
                    misses = 0;
                }

                double secs = (System.currentTimeMillis() - t0) / 1000.0;
                final String txt = String.format(Locale.US,
                        "Devir: %s rpm | Hiz: %s km/h | Su: %s C%n"
                                + "Turbo: %s / istenen %s mbar%n"
                                + "Hava: %s / istenen %s mg%n"
                                + "Ray: %s / istenen %s bar | Pedal: %s %%%n"
                                + "Enjektor 1-4: %s %s %s %s%n"
                                + "Sanziman: yag %s C | kol %s | giris/cikis %s / %s rpm%n"
                                + "GPS hiz: %s km/h%n"
                                + "%d satir, %.0f sn (%.2f satir/sn), yeniden baglanma: %d",
                        pick(last, "C0_ENGINE_SPEED", "01_0C"), pick(last, "C4_VEHICLE_SPEED", "01_0D"),
                        pick(last, "C0_COOLANT_TEMPERATURE", "01_05"),
                        pick(last, "C0_TURBO_PRESSURE", null), pick(last, "C0_TURBO_PRESSURE_REFERENCE_VALUE", null),
                        pick(last, "CC_MEASURED_AIR_FLOW", null), pick(last, "CC_AIR_FLOW_REFERENCE_VALUE", null),
                        pick(last, "CC_MEASURED_FUEL_PRESSURE", null), pick(last, "CC_REFERENCE_FUEL_PRESSURE", null),
                        pick(last, "C6_ACCELERATOR_PEDAL_POSITION", null),
                        pick(last, "C8_CYLINDER_INJECTOR_1_FLOW_CORRECTION", null),
                        pick(last, "C8_CYLINDER_INJECTOR_2_FLOW_CORRECTION", null),
                        pick(last, "C8_CYLINDER_INJECTOR_3_FLOW_CORRECTION", null),
                        pick(last, "C8_CYLINDER_INJECTOR_4_FLOW_CORRECTION", null),
                        pick(last, "SANZC0_OIL_TEMPERATURE", null),
                        zfSel(last.get("SANZC2_SELECTOR_POSITION")),
                        pick(last, "SANZC0_AUTO_INPUT_SPEED", null), pick(last, "SANZC0_AUTO_OUTPUT_SPEED", null),
                        gpsSpeed, rows, secs, rows / Math.max(secs, 0.1), reconnects);
                runOnUiThread(() -> live.setText(txt));
            }
            setStatus("Kayit bitti: " + f.getName() + " (" + rows + " satir, " + reconnects + " yeniden baglanma)");
            askDescription(f, "Surus kaydi", tag);
        } catch (IOException ex) {
            setStatus("Kayit hatasi: " + ex.getMessage() + " (yarim dosya: " + f.getName() + ")");
        } finally {
            if (rec != null) {
                try { rec.stop(); } catch (Exception ignored) { }
                try { rec.release(); } catch (Exception ignored) { }
            }
            if (sens != null) sens.stop();
            logging = false;
            runOnUiThread(() -> {
                recordingUi(false);
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            });
        }
    }

    // ---------------------------------------------------------------- sanziman kaydi (sadece 0xA4)

    /** Sanziman beynine ayri K-line baslatmasi ve oturum. Motor oturumu kapanir. Sadece okuma istekleri gider. */
    private boolean openGearbox(Elm e) throws IOException {
        kLineInit(e, ZF_HEADER, null);
        String r = e.cmd("10C0", 6000);
        if (Obd.rawMatch(r, "50") == null) e.cmd("81", 4000);
        return Obd.payload(e.cmd("21C0", 3000), "61C0") != null;
    }

    private static Double num(String v) {
        if (v == null || v.isEmpty()) return null;
        try { return Double.parseDouble(v); } catch (NumberFormatException ex) { return null; }
    }

    private android.media.MediaRecorder startAudio(File csv) {
        String fn = csv.getName();
        File af = new File(dir, fn.substring(0, fn.length() - 4) + "_ses.m4a");
        android.media.MediaRecorder rec = null;
        try {
            rec = new android.media.MediaRecorder();
            rec.setAudioSource(android.media.MediaRecorder.AudioSource.MIC);
            rec.setOutputFormat(android.media.MediaRecorder.OutputFormat.MPEG_4);
            rec.setAudioEncoder(android.media.MediaRecorder.AudioEncoder.AAC);
            rec.setAudioSamplingRate(44100);
            rec.setAudioEncodingBitRate(128000);
            rec.setOutputFile(af.getAbsolutePath());
            rec.prepare();
            rec.start();
            log("Ses kaydi basladi: " + af.getName());
            return rec;
        } catch (Exception ex) {
            log("Ses kaydi baslatilamadi: " + ex.getMessage());
            try { if (rec != null) rec.release(); } catch (Exception ignored) { }
            return null;
        }
    }

    /**
     * Sanziman kaydi: sadece ZF beyniyle (0xA4) konusulur, motor okunmaz. Her satirda C0 (devirler, tork, pedal,
     * yag sicakligi) ve C2 (kol, program, dugmeler, valfler); 3 satirda bir C1 (regulator akimlari); belgelenmemis
     * CA ve 8A bloklari ham hex olarak seyrek okunur. Hesaplanan kolonlar: konvertor kaymasi ve giris/cikis orani.
     */
    private void runGearLogging(boolean withSensors, boolean withAudio, String tag) {
        Elm e = elm;
        File f = new File(dir, "sanziman_" + stamp() + ".csv");
        PhoneSensors sens = null;
        android.media.MediaRecorder rec = null;
        long audioT0 = 0;
        consoleDirty = true;   // kayit bitince adaptor sanziman basliginda kalir; sonraki islem temiz baslasin
        try (PrintWriter pw = new PrintWriter(new FileWriter(f))) {
            if (withSensors) {
                sens = new PhoneSensors(this);
                sens.start(hasLocationPermission());
                log("Telefon sensorleri: GPS " + (sens.gpsOn ? "acik" : "kapali (izin yok)") + ", ivme " + sens.accelType);
            }
            setStatus("Sanziman beynine baglaniliyor (0xA4, ~10 sn)...");
            boolean ok = openGearbox(e);
            if (!ok && logging) {
                log("Sanziman ilk denemede cevap vermedi, tekrar deneniyor...");
                ok = openGearbox(e);
            }
            if (!ok) {
                log("Sanziman beyni (0xA4) cevap vermedi; kayit yapilmadi. Kontak acik mi?");
                setStatus("Sanziman cevap vermedi, kayit yapilmadi");
                pw.println("sanziman cevap vermedi");
                return;
            }
            String sfx = "";
            long ta = System.currentTimeMillis();
            e.cmd("21C0", 2000);
            long tb = System.currentTimeMillis();
            String r1 = e.cmd("21C01", 2000);
            long tc = System.currentTimeMillis();
            if (Obd.payload(r1, "61C0") != null) {
                sfx = "1";
                log(String.format(Locale.US, "Sanziman hizli okuma acik: %d ms yerine %d ms", tb - ta, tc - tb));
            }

            List<String> c0 = Sid803.columns(0xC0, ZfData.PARAMS, "SANZ_");
            List<String> c2 = Sid803.columns(0xC2, ZfData.PARAMS, "SANZ_");
            List<String> c1 = Sid803.columns(0xC1, ZfData.PARAMS, "SANZ_");
            StringBuilder head = new StringBuilder("zaman,saniye");
            for (String c : c0) head.append(',').append(c);
            head.append(",SANZ_KONVERTOR_KAYMASI_rpm,SANZ_GIRIS_CIKIS_ORANI,SANZ_KOL");
            for (String c : c2) head.append(',').append(c);
            for (String c : c1) head.append(',').append(c);
            head.append(",SANZ_C0_ham_hex,SANZ_C2_ham_hex,SANZ_CA_ham_hex,SANZ_8A_ham_hex,yeniden_baglanma");
            if (sens != null) head.append(',').append(PhoneSensors.HEADER);
            head.append(",isaret,rehber_adimi");
            if (withAudio) head.append(",ses_kaydi_sn");
            pw.println(head);
            if (withAudio) {
                rec = startAudio(f);
                if (rec != null) audioT0 = System.currentTimeMillis();
            }

            setStatus("SANZIMAN KAYDI: " + f.getName());
            long t0 = System.currentTimeMillis();
            int rows = 0, miss = 0, reconnects = 0;
            SimpleDateFormat tf = new SimpleDateFormat("HH:mm:ss.SSS", Locale.US);
            java.util.Map<String, String> last = new java.util.HashMap<>();
            while (logging) {
                StringBuilder row = new StringBuilder();
                row.append(tf.format(new Date())).append(',')
                        .append(String.format(Locale.US, "%.2f", (System.currentTimeMillis() - t0) / 1000.0));
                // C0
                String rC0 = e.cmd("21C0" + sfx, 2000);
                int[] d0 = Obd.payload(rC0, "61C0");
                java.util.Map<String, String> v0 = new java.util.HashMap<>();
                for (String[] v : Sid803.decode(0xC0, d0, ZfData.PARAMS)) {
                    row.append(',').append(v[1]);
                    v0.put(v[0], v[1]);
                    if (d0 != null) last.put("C0_" + v[0], v[1]);
                }
                Double eng = num(v0.get("ENGINE_SPEED")), in = num(v0.get("AUTO_INPUT_SPEED")), out = num(v0.get("AUTO_OUTPUT_SPEED"));
                String slip = (eng != null && in != null) ? String.format(Locale.US, "%.1f", eng - in) : "";
                String ratio = (in != null && out != null && out > 50) ? String.format(Locale.US, "%.3f", in / out) : "";
                row.append(',').append(slip).append(',').append(ratio);
                if (!slip.isEmpty()) last.put("KAYMA", slip);
                last.put("ORAN", ratio.isEmpty() ? "-" : ratio);
                // C2
                if (!logging) break;
                String rC2 = e.cmd("21C2" + sfx, 2000);
                int[] d2 = Obd.payload(rC2, "61C2");
                List<String[]> v2 = Sid803.decode(0xC2, d2, ZfData.PARAMS);
                String kol = "";
                for (String[] v : v2) if (v[0].equals("SELECTOR_POSITION") && d2 != null) kol = zfSel(v[1]);
                row.append(',').append(kol);
                for (String[] v : v2) {
                    row.append(',').append(v[1]);
                    if (d2 != null) last.put("C2_" + v[0], v[1]);
                }
                // C1: 3 satirda bir
                int[] d1 = null;
                if (rows % 3 == 0 && logging) d1 = Obd.payload(e.cmd("21C1" + sfx, 2000), "61C1");
                for (String[] v : Sid803.decode(0xC1, d1, ZfData.PARAMS)) {
                    row.append(',').append(v[1]);
                    if (d1 != null) last.put("C1_" + v[0], v[1]);
                }
                // ham hex: C0 ve C2 her satir (belgelenmemis baytlar icin), CA 10 satirda bir, 8A 30 satirda bir
                String hC0 = Obd.rawMatch(rC0, "61C0"), hC2 = Obd.rawMatch(rC2, "61C2");
                String hCA = (rows % 10 == 0 && logging) ? Obd.rawMatch(e.cmd("21CA" + sfx, 2000), "61CA") : null;
                String h8A = (rows % 30 == 0 && logging) ? Obd.rawMatch(e.cmd("218A" + sfx, 2000), "618A") : null;
                row.append(',').append(hC0 == null ? "" : hC0).append(',').append(hC2 == null ? "" : hC2)
                        .append(',').append(hCA == null ? "" : hCA).append(',').append(h8A == null ? "" : h8A);
                row.append(',').append(reconnects);
                String gpsSpeed = "-";
                if (sens != null) {
                    String snap = sens.snapshot();
                    row.append(',').append(snap);
                    String[] parts = snap.split(",", -1);
                    if (parts.length > 2 && !parts[2].isEmpty()) gpsSpeed = parts[2];
                }
                int mk = pendingMark;
                pendingMark = 0;
                row.append(',').append(mk > 0 ? String.valueOf(mk) : "");
                String gs = pendingGuideStep;
                pendingGuideStep = null;
                row.append(',').append(gs != null ? gs : "");
                if (withAudio) row.append(',').append(rec != null
                        ? String.format(Locale.US, "%.2f", (System.currentTimeMillis() - audioT0) / 1000.0) : "");
                if (!logging) break;
                pw.println(row);
                pw.flush();
                rows++;

                miss = d0 == null ? miss + 1 : 0;
                if (miss >= 4 && logging) {
                    reconnects++;
                    log("Sanziman cevap vermiyor, yeniden baglaniliyor (" + reconnects + ")...");
                    setStatus("SANZIMAN KAYDI: baglanti yenileniyor (" + reconnects + ")...");
                    try {
                        if (!openGearbox(e)) log("Yeniden baglanti kurulamadi, denemeye devam");
                    } catch (IOException ex) {
                        log("Yeniden baglanma hatasi: " + ex.getMessage());
                    }
                    miss = 0;
                }

                double secs = (System.currentTimeMillis() - t0) / 1000.0;
                String prog = last.get("C2_PROGRAMME_POSITION");
                String progL = prog == null ? "-" : Sid803.zfEnum(0xC2, "PROGRAMME_POSITION", prog);
                final String txt = String.format(Locale.US,
                        "SANZIMAN KAYDI (motor okunmuyor)%n"
                                + "Yag: %s C | Kol: %s | Program: %s%n"
                                + "Motor / giris / cikis: %s / %s / %s rpm%n"
                                + "Konvertor kaymasi: %s rpm | Oran: %s%n"
                                + "Tork: %s Nm | Pedal: %s %% | Kickdown: %s%n"
                                + "Regulator 3-6: %s %s %s %s mA%n"
                                + "MV1 / MV2: %s / %s%n"
                                + "GPS hiz: %s km/h%n"
                                + "%d satir, %.0f sn (%.2f satir/sn), yeniden baglanma: %d",
                        pick(last, "C0_OIL_TEMPERATURE", null), zfSel(last.get("C2_SELECTOR_POSITION")),
                        progL == null ? prog : progL,
                        pick(last, "C0_ENGINE_SPEED", null), pick(last, "C0_AUTO_INPUT_SPEED", null),
                        pick(last, "C0_AUTO_OUTPUT_SPEED", null),
                        pick(last, "KAYMA", null), pick(last, "ORAN", null),
                        pick(last, "C0_ENGINE_TORQUE", null), pick(last, "C0_PRESSING_DOWN_PEDAL", null),
                        pick(last, "C2_KICKDOWN", null),
                        pick(last, "C1_REGULATOR_NO_3", null), pick(last, "C1_REGULATOR_NO_4", null),
                        pick(last, "C1_REGULATOR_NO_5", null), pick(last, "C1_REGULATOR_NO_6", null),
                        pick(last, "C2_MV1_SOLENOID_VALVE", null), pick(last, "C2_MV2_SOLENOID_VALVE", null),
                        gpsSpeed, rows, secs, rows / Math.max(secs, 0.1), reconnects);
                runOnUiThread(() -> live.setText(txt));
            }
            setStatus("Sanziman kaydi bitti: " + f.getName() + " (" + rows + " satir, " + reconnects + " yeniden baglanma)");
            askDescription(f, "Sanziman kaydi", tag);
        } catch (IOException ex) {
            setStatus("Kayit hatasi: " + ex.getMessage() + " (yarim dosya: " + f.getName() + ")");
        } finally {
            if (rec != null) {
                try { rec.stop(); } catch (Exception ignored) { }
                try { rec.release(); } catch (Exception ignored) { }
            }
            if (sens != null) sens.stop();
            logging = false;
            gearMode = false;
            runOnUiThread(() -> {
                recordingUi(false);
                getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
            });
        }
    }

    private static String pick(java.util.Map<String, String> m, String k1, String k2) {
        String v = m.get(k1);
        if ((v == null || v.isEmpty()) && k2 != null) v = m.get(k2);
        return v == null || v.isEmpty() ? "-" : v;
    }

    /**
     * K-line (KWP) uzerinde belirli bir beyne konusmak icin: protokolu sabitle (otomatik aramayi kapat),
     * basligi ayarla, sonra ATFI ile hizli baslatma yap. Bilinen calisan sira: ATSP5, ATSH8110F1, ATFI.
     */
    private void kLineInit(Elm e, String header, PrintWriter pw) throws IOException {
        String p = protocolNum.equals("0") ? "5" : protocolNum;
        // Once acik oturumu kapat: ELM327 arka planda oturumu canli tutuyor, hat bosalmadan yeni baslatma olmaz
        e.cmd("ATPC");
        setStatus("K-line hattinin bosalmasi bekleniyor (6 sn)...");
        sleep(6000);
        e.cmd("ATSP" + p);
        e.cmd("ATSH" + header);
        if (p.equals("4") || p.equals("5")) {
            String fi = e.cmd("ATFI", 8000);
            if (!fi.contains("OK")) {
                // Bazi beyinler standart disi anahtar bayt yollar: kontrolu kapatip bir kez daha dene
                e.cmd("ATKW0");
                e.cmd("ATPC");
                sleep(6000);
                fi = fi.replace("\n", " ") + " / ATKW0 sonrasi: " + e.cmd("ATFI", 8000);
            }
            if (pw != null) pw.println("ATSP" + p + " + ATSH" + header + " + ATFI -> " + fi.replace("\n", " | "));
            log("ATFI " + header + ": " + fi.replace("\n", " "));
        }
    }

    /** Konsol kullanildiysa ya da standart sorgu cevapsizsa adaptoru temiz duruma getir. */
    private void ensureClean(Elm e) throws IOException {
        boolean ok = !consoleDirty && Obd.payload(e.cmd("0100", 4000), "4100") != null;
        if (!ok) {
            log(consoleDirty ? "Konsolda degisen ayarlar sifirlaniyor..." : "Standart cevap yok, adaptor sifirlaniyor...");
            setStatus("Adaptor sifirlaniyor (6-10 sn)...");
            initGeneric(false);
            consoleDirty = false;
        }
    }

    private static void sleep(long ms) {
        try { Thread.sleep(ms); } catch (InterruptedException ignored) { }
    }

    /** Tarama yapilmadan da (ornegin dogrudan turbo testi) motor beyninin bilinen adresini kullan. */
    private void ensurePsaDefaults() {
        if (psaHeader == null) {
            psaHeader = isCan ? "6A8" : "8110F1";
            psaRespFilter = isCan ? "688" : null;
        }
        if (psaSession == null) psaSession = "10C0";
    }

    private void switchToPsa(Elm e, boolean openSession) throws IOException {
        ensurePsaDefaults();
        if (!isCan && openSession) {
            kLineInit(e, psaHeader, null);
        }
        e.cmd("ATSH" + psaHeader);
        if (isCan && psaRespFilter != null) e.cmd("ATCRA" + psaRespFilter);
        if (openSession && psaSession != null) e.cmd(psaSession, 3000);
    }

    private void switchToGeneric(Elm e) throws IOException {
        if (isCan) {
            e.cmd("ATSH7DF");
            e.cmd("ATCRA");
        } else {
            e.cmd("ATSHC133F1");
        }
    }

    // ---------------------------------------------------------------- konsol

    private void sendConsole() {
        final String c = consoleIn.getText().toString().trim().toUpperCase(Locale.US);
        if (c.isEmpty()) return;
        String why = Obd.blockReason(c);
        if (why != null) { toast(why); log("ENGEL: " + c + " (" + why + ")"); return; }
        if (elm == null) { toast("Once baglan"); return; }
        if (logging) { toast("Kayit surerken konsol kullanilamaz"); return; }
        consoleIn.setText("");
        worker.execute(() -> {
            try {
                consoleDirty = true;
                String r = elm.cmd(c, 6000);
                log("> " + c);
                log("< " + r.replace("\n", " | "));
            } catch (IOException ex) {
                setStatus("Konsol hatasi: " + ex.getMessage());
            }
        });
    }

    // ---------------------------------------------------------------- paylasim

    private void shareFiles() {
        File[] fs = dir.listFiles();
        if (fs == null || fs.length == 0) { toast("Henuz dosya yok"); return; }
        Arrays.sort(fs, (a, b) -> Long.compare(b.lastModified(), a.lastModified()));
        final File[] files = fs;
        final String[] names = new String[files.length];
        final boolean[] checked = new boolean[files.length];
        for (int i = 0; i < files.length; i++) {
            names[i] = files[i].getName() + "  (" + (files[i].length() / 1024 + 1) + " KB)";
            checked[i] = i < 3;
        }
        new AlertDialog.Builder(this)
                .setTitle("Paylasilacak dosyalar")
                .setMultiChoiceItems(names, checked, (d, which, isChecked) -> checked[which] = isChecked)
                .setPositiveButton("Paylas", (d, w) -> {
                    ArrayList<Uri> uris = new ArrayList<>();
                    for (int i = 0; i < files.length; i++) {
                        if (checked[i]) uris.add(LogProvider.uriFor(files[i].getName()));
                    }
                    if (uris.isEmpty()) return;
                    Intent in = new Intent(Intent.ACTION_SEND_MULTIPLE);
                    boolean media = false;
                    for (int i = 0; i < files.length; i++)
                        if (checked[i] && !files[i].getName().matches(".*\\.(csv|txt)$")) media = true;
                    in.setType(media ? "*/*" : "text/*");
                    in.putParcelableArrayListExtra(Intent.EXTRA_STREAM, uris);
                    ClipData clip = ClipData.newRawUri("obd", uris.get(0));
                    for (int i = 1; i < uris.size(); i++) clip.addItem(new ClipData.Item(uris.get(i)));
                    in.setClipData(clip);
                    in.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
                    startActivity(Intent.createChooser(in, "Dosyalari paylas"));
                })
                .setNegativeButton("Vazgec", null)
                .show();
    }
    /**
     * Tarama/kayit bitince aciklama sorar. Aciklama dosya adina eklenir (ornek: surus_20261217_192554_otoyol.csv)
     * ve aciklamalar.txt dosyasina tarih, dosya adi, iletisim dosyasi ve aciklamanin tam hali yazilir.
     */
    private void askDescription(File f, String kind, String preset) {
        runOnUiThread(() -> {
            EditText in = new EditText(this);
            if (preset != null) in.setText(preset + " ");
            in.setHint("ornek: soguk calistirma, otoyol, tam gaz denemesi");
            in.setInputType(InputType.TYPE_CLASS_TEXT | InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
            new AlertDialog.Builder(this)
                    .setTitle(kind + " bitti: aciklama")
                    .setMessage(f.getName() + "\nNe yaptin? (motor sicak/soguk, yol tipi, ne denedin...)")
                    .setView(in)
                    .setCancelable(false)
                    .setPositiveButton("Kaydet", (d, w) -> saveDescription(f, in.getText().toString()))
                    .setNegativeButton("Atla", (d, w) -> saveDescription(f, ""))
                    .show();
        });
    }

    private void saveDescription(File f, String text) {
        String desc = text == null ? "" : text.trim();
        File target = f;
        String slug = slugify(desc);
        if (!slug.isEmpty()) {
            String name = f.getName();
            int dot = name.lastIndexOf('.');
            String base = dot > 0 ? name.substring(0, dot) : name;
            String ext = dot > 0 ? name.substring(dot) : "";
            File renamed = new File(dir, base + "_" + slug + ext);
            if (f.renameTo(renamed)) target = renamed;
            File audio = new File(dir, base + "_ses.m4a");
            if (audio.exists()) audio.renameTo(new File(dir, base + "_" + slug + "_ses.m4a"));
        }
        try (Writer w = new java.io.OutputStreamWriter(
                new java.io.FileOutputStream(new File(dir, "aciklamalar.txt"), true), "UTF-8")) {
            w.write(new SimpleDateFormat("yyyy-MM-dd HH:mm:ss", Locale.US).format(new Date())
                    + " | " + target.getName() + " | " + trafficName + " | "
                    + (desc.isEmpty() ? "(aciklama yok)" : desc.replace("\n", " ")) + "\n");
        } catch (IOException ex) {
            log("aciklamalar.txt yazilamadi: " + ex.getMessage());
        }
        if (target != f) {
            // Rapor dosyasinin icine de yaz
            if (target.getName().endsWith(".txt")) {
                try (Writer w = new java.io.OutputStreamWriter(new java.io.FileOutputStream(target, true), "UTF-8")) {
                    w.write("\n== Aciklama ==\n" + desc + "\n");
                } catch (IOException ignored) { }
            }
            setStatus("Kaydedildi: " + target.getName());
        } else {
            setStatus("Aciklamasiz kaydedildi: " + target.getName());
        }
    }

    /** Dosya adi icin: Turkce harfleri sadelestir, bosluklari _ yap, 40 karakterle sinirla. */
    static String slugify(String s) {
        String t = s.toLowerCase(new Locale("tr", "TR"))
                .replace('ç', 'c').replace('ğ', 'g').replace('ı', 'i').replace('ö', 'o')
                .replace('ş', 's').replace('ü', 'u').replace('â', 'a').replace('î', 'i').replace('û', 'u');
        StringBuilder b = new StringBuilder();
        for (char c : t.toCharArray()) {
            if ((c >= 'a' && c <= 'z') || (c >= '0' && c <= '9')) b.append(c);
            else if (b.length() > 0 && b.charAt(b.length() - 1) != '_') b.append('_');
        }
        String r = b.toString().replaceAll("_+$", "");
        return r.length() > 40 ? r.substring(0, 40).replaceAll("_+$", "") : r;
    }

    // ---------------------------------------------------------------- CAN testi
    // Adaptorun CAN pinlerine (6/14) ne bagliysa onu dener: aracin kendi 6/14'u ya da pin degistiren kabloyla 3/8 (DIAG CAN).
    // 1) Sadece dinleme (ATMA): hatta akan mesajlar. 2) PSA-RE'deki CAN kimlikleriyle beyinlere okuma istekleri.

    static final String[][] CAN_ECUS = {
            {"Motor (CMM)", "6A8", "688"}, {"BSI", "752", "652"}, {"ABS/ESP", "6AD", "68D"},
            {"Otomatik sanziman (BVA)", "6A9", "689"}, {"Hava yastigi", "744", "644"},
            {"Klima", "76D", "66D"}, {"Ekran (EMF)", "765", "665"}, {"Park sensoru (AAS)", "75D", "65D"},
            {"Direksiyon pompasi (DAE)", "6B5", "695"}};

    private void canTest() {
        if (elm == null) { toast("Once baglan"); return; }
        if (logging) { toast("Once kaydi durdur"); return; }
        final String tag = guideTag;
        worker.execute(() -> {
            Elm e = elm;
            File f = new File(dir, "can_testi_" + stamp() + ".txt");
            List<String> found = new ArrayList<>();
            try (PrintWriter pw = new PrintWriter(new FileWriter(f))) {
                pw.println("CAN testi  " + new Date());
                pw.println("Gonderilen istekler: 10C0, 81, 2180, 17FF00, 21C0 (sadece okuma/oturum)");
                e.cmd("ATPC");
                e.cmd("ATD");
                e.cmd("ATE0");
                e.cmd("ATS0");
                e.cmd("ATH1");
                e.cmd("ATCAF1");
                // 1) dinleme
                for (String[] sp : new String[][]{{"6", "500 kbit/s"}, {"8", "250 kbit/s"}}) {
                    setStatus("CAN testi: " + sp[1] + " dinleniyor (6 sn)...");
                    e.cmd("ATSP" + sp[0]);
                    e.cmd("ATCRA");
                    String m = e.cmd("ATMA", 6000);
                    e.cmd(" ", 2000);   // dinlemeyi durdur
                    Set<String> ids = new TreeSet<>();
                    int lines = 0;
                    for (String l : m.split("\n")) {
                        String t = l.trim().replace(" ", "");
                        if (t.matches("[0-9A-F]{3}[0-9A-F]{2,16}")) { ids.add(t.substring(0, 3)); lines++; }
                    }
                    pw.println("\n== Dinleme " + sp[1] + " ==");
                    pw.println("Mesaj: " + lines + ", farkli kimlik: " + ids.size() + " " + ids);
                    String[] all = m.split("\n");
                    for (int k = 0; k < Math.min(all.length, 200); k++) pw.println("  " + all[k].trim());
                    log("CAN " + sp[1] + " dinleme: " + lines + " mesaj, " + ids.size() + " kimlik");
                }
                // 2) beyinlere okuma istekleri (500 kbit/s)
                e.cmd("ATSP6");
                int i = 0;
                for (String[] ecu : CAN_ECUS) {
                    i++;
                    setStatus("CAN testi " + i + "/" + CAN_ECUS.length + ": " + ecu[0] + " (bulunan: " + found + ")");
                    pw.println("\n-- " + ecu[0] + "  istek " + ecu[1] + " / cevap " + ecu[2] + " --");
                    e.cmd("ATSH" + ecu[1]);
                    e.cmd("ATCRA" + ecu[2]);
                    e.cmd("ATFCSH" + ecu[1]);
                    e.cmd("ATFCSD300000");
                    e.cmd("ATFCSM1");
                    boolean alive = false;
                    String[] cmds = ecu[1].equals("6A8")
                            ? new String[]{"10C0", "81", "2180", "17FF00", "21C0"}
                            : new String[]{"10C0", "81", "2180", "17FF00"};
                    for (String c : cmds) {
                        String r = e.cmd(c, 3000);
                        pw.println(c + " -> " + r.replace("\n", " | "));
                        String h = r.replace(" ", "").toUpperCase(Locale.US);
                        if (h.contains(ecu[2]) || h.matches("(?s).*\\b(50|C1|61|57|7F)[0-9A-F]{2,}.*")) alive = true;
                        if (c.equals("81") && !alive) break;   // oturum hic acilmadiysa devam etme
                        if (h.contains("CANERROR")) break;
                    }
                    String v = alive ? "CEVAP VERDI" : "cevap yok";
                    pw.println("Sonuc: " + v);
                    log(ecu[0] + ": " + v);
                    if (alive) found.add(ecu[0]);
                }
                pw.println("\n== Ozet ==\nCevap veren beyinler: " + (found.isEmpty() ? "yok" : found.toString()));
                e.cmd("ATH0");
                e.cmd("ATCRA");
                e.cmd("ATD");
                setStatus("Standart moda donuluyor...");
                initGeneric(false);
                psaHeader = null;
                psaSession = null;
                setStatus("CAN testi bitti: " + (found.isEmpty() ? "cevap veren yok" : found) + " | " + f.getName());
                askDescription(f, "CAN testi", tag);
            } catch (IOException ex) {
                setStatus("CAN testi hatasi: " + ex.getMessage() + " (yarim dosya: " + f.getName() + ")");
            }
        });
    }

    // ---------------------------------------------------------------- K-line adres taramasi
    // Soketin K-line hattinda (pin 7) motor beyni disinda cevap veren beyin var mi? Her adres icin sadece
    // hizli baslatma (ATFI) ve okuma servisleri: 10 C0 / 10 81 (oturum), 21 80 ve 1A 80 (kimlik), 17 FF 00 (ariza kodlari).

    static final String[] KLINE_ADDRS = {"10", "11", "12", "13", "17", "18", "19", "28", "29", "2A", "40", "58", "60", "A4", "D0"};

    private void addrScan() {
        if (elm == null) { toast("Once baglan"); return; }
        if (logging) { toast("Once kaydi durdur"); return; }
        if (isCan) { toast("Bu tarama K-line icin; arac CAN'de bagli gorunuyor"); return; }
        final String tag = guideTag;
        worker.execute(() -> {
            Elm e = elm;
            File f = new File(dir, "adresler_" + stamp() + ".txt");
            List<String> found = new ArrayList<>();
            try (PrintWriter pw = new PrintWriter(new FileWriter(f))) {
                ensureClean(e);
                pw.println("K-line adres taramasi  " + new Date());
                pw.println("Gonderilen servisler: ATFI, 10C0, 1081, 2180, 1A80, 17FF00 (hepsi okuma/oturum)");
                e.cmd("ATH1");        // cevabin hangi adresten geldigi gorunsun
                e.cmd("ATKW0");       // bu aracta anahtar bayt kontrolu kapaliyken baslatma calisiyor
                int i = 0;
                for (String a : KLINE_ADDRS) {
                    i++;
                    setStatus("Adres taramasi " + i + "/" + KLINE_ADDRS.length + ": 0x" + a + " (bulunan: " + found + ")");
                    pw.println("\n-- Adres 0x" + a + " --");
                    e.cmd("ATPC");
                    sleep(6000);
                    e.cmd("ATSP5");
                    e.cmd("ATSH81" + a + "F1");
                    String fi = e.cmd("ATFI", 8000);
                    pw.println("ATFI -> " + fi.replace("\n", " | "));
                    boolean init = fi.contains("OK");
                    boolean alive = false;
                    if (init) {
                        for (String c : new String[]{"10C0", "1081", "2180", "1A80", "17FF00"}) {
                            String r = e.cmd(c, 4000);
                            pw.println(c + " -> " + r.replace("\n", " | "));
                            String h = r.replace(" ", "").toUpperCase(Locale.US);
                            if (!h.contains("NODATA") && !h.contains("ERROR") && h.matches("(?s).*[0-9A-F]{6,}.*")) alive = true;
                            String asc = Obd.ascii(r);
                            if (c.startsWith("21") || c.startsWith("1A")) {
                                if (asc != null && asc.trim().length() > 3) pw.println("   ascii: " + asc.trim());
                            }
                        }
                    }
                    String verdict = !init ? "baslatma yok" : alive ? "CEVAP VERDI" : "baslatma OK, servis cevabi yok";
                    pw.println("Sonuc: " + verdict);
                    log("0x" + a + ": " + verdict);
                    if (alive) found.add("0x" + a);
                }
                pw.println("\n== Ozet ==\nCevap veren adresler: " + (found.isEmpty() ? "yok" : found.toString()));
                e.cmd("ATH0");
                e.cmd("ATPC");
                setStatus("Standart moda donuluyor...");
                initGeneric(false);
                psaHeader = null;   // bir sonraki PSA islemi motor beynini (0x10) yeniden secsin
                psaSession = null;
                setStatus("Adres taramasi bitti: " + (found.isEmpty() ? "cevap veren yok" : found) + " | " + f.getName());
                askDescription(f, "Adres taramasi", tag);
            } catch (IOException ex) {
                setStatus("Adres taramasi hatasi: " + ex.getMessage() + " (yarim dosya: " + f.getName() + ")");
            }
        });
    }

    // ---------------------------------------------------------------- turbo valf testi
    // Uygulamanin araca gonderdigi TEK kontrol komutu: 30 70 07 (turbo basinc valfi, kisa sureli ayar)
    // ve her durumda ardindan 30 70 00 (kontrolu beyne geri ver). Konsol bu komutlari hala engeller.

    private static final String TURBO_TEST_START = "307007";
    private static final String TURBO_TEST_STOP = "307000";

    private void turboTest() {
        if (elm == null) { toast("Once baglan"); return; }
        if (logging) { toast("Once kaydi durdur"); return; }
        new AlertDialog.Builder(this)
                .setTitle("Turbo vakum valfi testi")
                .setMessage("Motor beynine turbo basinc valfini kisa sure calistirmasini soyler (30 70 07). "
                        + "Uygulamanin araca gonderdigi tek kontrol komutu budur.\n\n"
                        + "Kosullar: arac duruyor, el freni cekili, vites bosta. Motor kapali (kontak acik) ya da rolantide olmali; "
                        + "uygulama bunu kontrol eder.\n\n"
                        + "Motor kapaliyken vakum olmadigindan valf tiklar ama turbo kanadi oynamayabilir. Rolantide vakum vardir.\n\n"
                        + "Test en fazla 15 sn surer, sonunda kontrol beyne geri verilir (30 70 00). Beyin kabul etmezse hicbir sey degismez.")
                .setPositiveButton("Testi baslat", (d, w) -> worker.execute(this::runTurboTest))
                .setNegativeButton("Vazgec", null)
                .show();
    }

    static Double val(int lid, int[] data, String name) {
        if (data == null) return null;
        for (String[] v : Sid803.decode(lid, data)) {
            if (v[0].equals(name)) {
                try { return Double.parseDouble(v[1].trim()); } catch (Exception ex) { return null; }
            }
        }
        return null;
    }

    private void turboRow(Elm e, PrintWriter pw, long t0, String phase, String resp, List<Double> repeats) throws IOException {
        int[] c3 = Obd.payload(e.cmd("21C3", 2000), "61C3");
        int[] c0 = Obd.payload(e.cmd("21C0", 2000), "61C0");
        Double rep = val(0xC3, c3, "TURBO_POSITION_REPEAT");
        if (rep != null && repeats != null) repeats.add(rep);
        pw.println(new SimpleDateFormat("HH:mm:ss.SSS", Locale.US).format(new Date()) + ","
                + String.format(Locale.US, "%.2f", (System.currentTimeMillis() - t0) / 1000.0) + "," + phase + ","
                + fmt(val(0xC3, c3, "OPENING_CYCLIC_RATIO_TURBO_PRESSURE_SOLENOID")) + ","
                + fmt(val(0xC3, c3, "TURBO_POSITION_REFERENCE_VALUE")) + ","
                + fmt(rep) + ","
                + fmt(val(0xC0, c0, "TURBO_PRESSURE")) + ","
                + fmt(val(0xC0, c0, "ENGINE_SPEED")) + ","
                + (resp == null ? "" : resp.replace("\n", " ").replace(",", " ")));
        pw.flush();
        final String txt = "Turbo testi (" + phase + ")\nValf sinyali: " + fmt(val(0xC3, c3, "OPENING_CYCLIC_RATIO_TURBO_PRESSURE_SOLENOID"))
                + " %\nKonum kopyasi: " + fmt(rep) + " %\nTurbo basinci: " + fmt(val(0xC0, c0, "TURBO_PRESSURE")) + " mbar";
        runOnUiThread(() -> live.setText(txt));
    }

    private static String fmt(Double d) {
        return d == null ? "" : String.format(Locale.US, "%.2f", d);
    }

    private void runTurboTest() {
        Elm e = elm;
        File f = new File(dir, "turbo_testi_" + stamp() + ".csv");
        boolean started = false;
        try (PrintWriter pw = new PrintWriter(new FileWriter(f))) {
            ensureClean(e);
            setStatus("Turbo testi: PSA baglantisi kuruluyor (6-15 sn)...");
            switchToPsa(e, true);

            int[] c0 = Obd.payload(e.cmd("21C0", 2000), "61C0");
            int[] c4 = Obd.payload(e.cmd("21C4", 2000), "61C4");
            Double rpm = val(0xC0, c0, "ENGINE_SPEED");
            Double spd = val(0xC4, c4, "VEHICLE_SPEED");
            if (rpm == null || spd == null) {
                setStatus("Turbo testi iptal: devir/hiz okunamadi, hicbir komut gonderilmedi");
                f.delete();
                return;
            }
            if (spd > 0 || rpm > 1100) {
                setStatus(String.format(Locale.US, "Turbo testi iptal: arac durmali ve motor kapali/rolantide olmali (devir %.0f, hiz %.0f)", rpm, spd));
                f.delete();
                return;
            }

            pw.println("zaman,saniye,asama,turbo_valf_sinyali_pct,turbo_konum_istenen_pct,turbo_konum_kopya_pct,turbo_basinci_mbar,devir_rpm,cevap");
            long t0 = System.currentTimeMillis();
            List<Double> before = new ArrayList<>(), during = new ArrayList<>(), after = new ArrayList<>();
            for (int i = 0; i < 5; i++) turboRow(e, pw, t0, "once", null, before);

            started = true;
            String r = e.cmd(TURBO_TEST_START, 3000);
            log("Turbo testi baslatma (30 70 07) cevabi: " + r.replace("\n", " "));
            boolean accepted = r.replace(" ", "").contains("7070");
            String stat = turboStatus(r);
            if (stat != null) { log("Turbo testi durum: " + stat); pw.println("# durum: " + stat); }
            turboRow(e, pw, t0, "baslatma", r, during);
            if (!accepted) {
                String why = Obd.nrcText(r, 0x30);
                setStatus("Turbo testi: beyin komutu kabul etmedi (" + r.replace("\n", " ") + ")"
                        + (why == null ? "" : ": " + why) + ". Hicbir sey degismedi.");
                pw.println("# reddedildi: " + r.replace("\n", " ") + (why == null ? "" : " = " + why));
            } else {
                setStatus("Turbo testi suruyor (15 sn)... valften tik sesi gelebilir");
                long end = System.currentTimeMillis() + 15000;
                while (System.currentTimeMillis() < end) turboRow(e, pw, t0, "test", null, during);
            }

            String s = e.cmd(TURBO_TEST_STOP, 3000);
            started = false;
            log("Turbo testi bitirme (30 70 00) cevabi: " + s.replace("\n", " "));
            turboRow(e, pw, t0, "bitirme", s, null);
            for (int i = 0; i < 5; i++) turboRow(e, pw, t0, "sonra", null, after);

            if (accepted) {
                double bMin = min(before), bMax = max(before), dMin = min(during), dMax = max(during);
                String sum = String.format(Locale.US,
                        "Turbo testi bitti. Konum kopyasi once %.2f-%.2f %%, test sirasinda %.2f-%.2f %%: %s",
                        bMin, bMax, dMin, dMax,
                        (dMax - dMin) > 2 || Math.abs(dMax - bMax) > 2 ? "DEGISTI (aktuator tepki veriyor)" : "degismedi");
                setStatus(sum);
                pw.println("# " + sum);
            }
        } catch (IOException ex) {
            setStatus("Turbo testi hatasi: " + ex.getMessage());
        } finally {
            if (started) {
                try { e.cmd(TURBO_TEST_STOP, 3000); log("Turbo testi: kontrol beyne geri verildi (30 70 00)"); }
                catch (IOException ignored) { }
            }
        }
        askDescription(f, "Turbo testi", null);
    }

    /** 70 70 xx yy cevabi (PSA-RE ioctl 70): xx = test durumu, yy = aktuator durumu. */
    static String turboStatus(String resp) {
        if (resp == null) return null;
        String h = resp.replace(" ", "").replace("\r", "").toUpperCase(Locale.US);
        int i = h.indexOf("7070");
        if (i < 0) return null;
        StringBuilder sb = new StringBuilder();
        if (h.length() >= i + 6) {
            switch (h.substring(i + 4, i + 6)) {
                case "01": sb.append("kontrol suruyor"); break;
                case "02": sb.append("islem tamam"); break;
                case "04": sb.append("kontrol bitti: sorun var"); break;
                case "11": sb.append("kontrol durduruldu"); break;
                default: sb.append("durum ").append(h.substring(i + 4, i + 6));
            }
        }
        if (h.length() >= i + 8) {
            switch (h.substring(i + 6, i + 8)) {
                case "01": sb.append(", aktuator sikismis (ayrik)"); break;
                case "02": sb.append(", aktuator sikismis (bagli)"); break;
                case "03": sb.append(", koruma devrede"); break;
                default: break;
            }
        }
        return sb.length() == 0 ? null : sb.toString();
    }

    private static double min(List<Double> l) { double m = Double.MAX_VALUE; for (double d : l) m = Math.min(m, d); return l.isEmpty() ? Double.NaN : m; }
    private static double max(List<Double> l) { double m = -Double.MAX_VALUE; for (double d : l) m = Math.max(m, d); return l.isEmpty() ? Double.NaN : m; }

}
