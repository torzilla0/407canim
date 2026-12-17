package com.obdkayit.app;

import android.content.Context;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.location.Location;
import android.location.LocationListener;
import android.location.LocationManager;
import android.os.Bundle;
import android.os.Looper;

import java.util.Locale;

/**
 * Telefonun kendi sensorleri: GPS (konum, hiz, rakim, yon), ivmeolcer (yercekimi cikarilmis ivme,
 * iki satir arasindaki ortalama ve en buyuk deger) ve varsa barometre (atmosfer basinci).
 * Kayitta her satirin sonuna eklenir; arac verisini yokus, gercek ivme ve rakimla karsilastirmak icin.
 */
class PhoneSensors implements LocationListener, SensorEventListener {

    static final String HEADER = "gps_enlem,gps_boylam,gps_hiz_kmh,gps_rakim_m,gps_yon_derece,gps_dogruluk_m,gps_yas_sn,"
            + "ivme_x,ivme_y,ivme_z,ivme_ort_ms2,ivme_max_ms2,telefon_basinc_hpa";

    private final Context ctx;
    private LocationManager lm;
    private SensorManager sm;
    private volatile Location last;
    private volatile float pressure = Float.NaN;
    private final Object lock = new Object();
    private double sx, sy, sz, smag, maxMag;
    private int n;
    boolean gpsOn;
    String accelType = "yok";

    PhoneSensors(Context c) {
        ctx = c;
    }

    void start(boolean gpsAllowed) {
        sm = (SensorManager) ctx.getSystemService(Context.SENSOR_SERVICE);
        if (sm != null) {
            Sensor a = sm.getDefaultSensor(Sensor.TYPE_LINEAR_ACCELERATION);
            accelType = "yercekimsiz";
            if (a == null) {
                a = sm.getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
                accelType = "yercekimli";
            }
            if (a != null) sm.registerListener(this, a, SensorManager.SENSOR_DELAY_GAME);
            else accelType = "yok";
            Sensor p = sm.getDefaultSensor(Sensor.TYPE_PRESSURE);
            if (p != null) sm.registerListener(this, p, SensorManager.SENSOR_DELAY_NORMAL);
        }
        if (gpsAllowed) {
            lm = (LocationManager) ctx.getSystemService(Context.LOCATION_SERVICE);
            try {
                if (lm != null) {
                    lm.requestLocationUpdates(LocationManager.GPS_PROVIDER, 500, 0f, this, Looper.getMainLooper());
                    gpsOn = true;
                }
            } catch (SecurityException | IllegalArgumentException ex) {
                gpsOn = false;
            }
        }
    }

    void stop() {
        try { if (sm != null) sm.unregisterListener(this); } catch (Exception ignored) { }
        try { if (lm != null) lm.removeUpdates(this); } catch (Exception ignored) { }
    }

    /** Son GPS konumu + son satirdan beri biriken ivmenin ortalamasi/en buyugu. Ivme biriktiricisini sifirlar. */
    String snapshot() {
        StringBuilder b = new StringBuilder();
        Location l = last;
        if (l != null) {
            b.append(String.format(Locale.US, "%.6f,%.6f,", l.getLatitude(), l.getLongitude()));
            b.append(l.hasSpeed() ? String.format(Locale.US, "%.1f", l.getSpeed() * 3.6) : "").append(',');
            b.append(l.hasAltitude() ? String.format(Locale.US, "%.1f", l.getAltitude()) : "").append(',');
            b.append(l.hasBearing() ? String.format(Locale.US, "%.0f", l.getBearing()) : "").append(',');
            b.append(String.format(Locale.US, "%.1f", l.getAccuracy())).append(',');
            b.append(String.format(Locale.US, "%.1f", (System.currentTimeMillis() - l.getTime()) / 1000.0)).append(',');
        } else {
            b.append(",,,,,,,");
        }
        synchronized (lock) {
            if (n > 0) {
                b.append(String.format(Locale.US, "%.2f,%.2f,%.2f,%.2f,%.2f,", sx / n, sy / n, sz / n, smag / n, maxMag));
            } else {
                b.append(",,,,,");
            }
            sx = sy = sz = smag = maxMag = 0;
            n = 0;
        }
        b.append(Float.isNaN(pressure) ? "" : String.format(Locale.US, "%.2f", pressure));
        return b.toString();
    }

    @Override
    public void onLocationChanged(Location l) {
        last = l;
    }

    @Override
    public void onStatusChanged(String p, int s, Bundle e) { }

    @Override
    public void onProviderEnabled(String p) { }

    @Override
    public void onProviderDisabled(String p) { }

    @Override
    public void onSensorChanged(SensorEvent e) {
        if (e.sensor.getType() == Sensor.TYPE_PRESSURE) {
            pressure = e.values[0];
            return;
        }
        float x = e.values[0], y = e.values[1], z = e.values[2];
        double m = Math.sqrt(x * x + y * y + z * z);
        synchronized (lock) {
            sx += x; sy += y; sz += z; smag += m;
            if (m > maxMag) maxMag = m;
            n++;
        }
    }

    @Override
    public void onAccuracyChanged(Sensor s, int a) { }
}
