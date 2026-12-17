package com.obdkayit.app;

import android.bluetooth.BluetoothDevice;
import android.bluetooth.BluetoothSocket;

import java.io.Closeable;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.io.Writer;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;
import java.util.UUID;

/** ELM327 ile klasik Bluetooth (SPP) uzerinden haberlesme. */
final class Elm implements Closeable {
    private static final UUID SPP = UUID.fromString("00001101-0000-1000-8000-00805F9B34FB");

    private final BluetoothSocket sock;
    private final InputStream in;
    private final OutputStream out;
    private Writer traffic;

    private Elm(BluetoothSocket s) throws IOException {
        sock = s;
        in = s.getInputStream();
        out = s.getOutputStream();
    }

    /** Uc farkli yontemle baglanmayi dener (ucuz klonlarin bir kismi sadece sonuncusuyla baglanir). */
    static Elm connect(BluetoothDevice dev) throws IOException {
        IOException last = new IOException("Baglanilamadi");
        for (int attempt = 0; attempt < 3; attempt++) {
            BluetoothSocket s = null;
            try {
                if (attempt == 0) {
                    s = dev.createRfcommSocketToServiceRecord(SPP);
                } else if (attempt == 1) {
                    s = dev.createInsecureRfcommSocketToServiceRecord(SPP);
                } else {
                    Method m = dev.getClass().getMethod("createRfcommSocket", int.class);
                    s = (BluetoothSocket) m.invoke(dev, 1);
                }
                s.connect();
                return new Elm(s);
            } catch (IOException e) {
                last = e;
                if (s != null) {
                    try { s.close(); } catch (IOException ignored) { }
                }
            } catch (ReflectiveOperationException e) {
                last = new IOException(e.toString());
            }
        }
        throw last;
    }

    synchronized void setTraffic(Writer w) {
        traffic = w;
    }

    String cmd(String c) throws IOException {
        return cmd(c, 4000);
    }

    /** Komutu gonderir, '>' isaretine kadar cevabi okur. */
    synchronized String cmd(String c, long timeoutMs) throws IOException {
        while (in.available() > 0) {
            if (in.read() < 0) break;
        }
        out.write((c + "\r").getBytes(StandardCharsets.US_ASCII));
        out.flush();

        StringBuilder sb = new StringBuilder();
        long end = System.currentTimeMillis() + timeoutMs;
        boolean prompt = false;
        while (System.currentTimeMillis() < end) {
            if (in.available() > 0) {
                int b = in.read();
                if (b < 0) throw new IOException("Baglanti koptu");
                if (b == '>') { prompt = true; break; }
                if (b != 0) sb.append((char) b);
            } else {
                try {
                    Thread.sleep(4);
                } catch (InterruptedException e) {
                    Thread.currentThread().interrupt();
                    throw new IOException("Durduruldu");
                }
            }
        }
        String r = sb.toString().replace("\r\n", "\n").replace('\r', '\n').trim();
        if (r.startsWith(c)) r = r.substring(c.length()).trim();   // eko kapali degilse
        if (!prompt) r = r.isEmpty() ? "TIMEOUT" : r + "\nTIMEOUT";
        if (traffic != null) {
            String ts = new SimpleDateFormat("HH:mm:ss.SSS", Locale.US).format(new Date());
            traffic.write(ts + " > " + c + "\n" + ts + " < " + r.replace("\n", " | ") + "\n");
            traffic.flush();
        }
        return r;
    }

    @Override
    public void close() {
        try { sock.close(); } catch (IOException ignored) { }
    }
}
