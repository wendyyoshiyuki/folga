package br.com.folga.app;

import android.Manifest;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.os.Build;
import android.os.Bundle;
import android.service.notification.NotificationListenerService;
import android.service.notification.StatusBarNotification;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import org.json.JSONObject;

/** O Android chama esta parte quando chega uma notificação. O que não é dos bancos escolhidos é descartado sem ler o texto. */
public class Ouvinte extends NotificationListenerService {
    static final int NUM = 1;
    private static final String CANAL = "aprovar";

    @Override public void onListenerConnected() {
        try {
            StatusBarNotification[] l = getActiveNotifications();
            if (l != null) for (StatusBarNotification n : l) le(n);
        } catch (RuntimeException ignorado) { /* o Android ainda não liberou a lista */ }
    }

    @Override public void onNotificationPosted(StatusBarNotification n) { le(n); }

    private void le(StatusBarNotification n) {
        try {
            String pacote = n.getPackageName();
            if (pacote.equals(getPackageName())) return;
            String banco = Bancos.de(pacote, nomeDe(pacote));
            if (banco == null || Caixinha.desligado(this, banco)) return;
            Notification f = n.getNotification();
            if ((f.flags & (Notification.FLAG_GROUP_SUMMARY | Notification.FLAG_ONGOING_EVENT)) != 0) return;
            Bundle e = f.extras;
            String titulo = txt(e, Notification.EXTRA_TITLE), texto = txt(e, Notification.EXTRA_BIG_TEXT);
            if (texto.isEmpty()) texto = txt(e, Notification.EXTRA_TEXT);
            if (!Bancos.interessa(titulo, texto)) return;
            long em = f.when > 0 ? f.when : n.getPostTime();
            String id = id(pacote + "|" + titulo + "|" + texto + "|" + em);
            JSONObject o = new JSONObject().put("id", id).put("banco", banco).put("titulo", corta(titulo)).put("texto", corta(texto)).put("em", em);
            if (!Caixinha.guarda(this, id, o)) return;
            if (!Tela.chegou()) mostra(this, Caixinha.pendentes(this) + Caixinha.quantos(this));
        } catch (Exception ignorado) { /* um aviso estranho não pode derrubar a leitura dos outros */ }
    }

    private String nomeDe(String pacote) {
        PackageManager pm = getPackageManager();
        try { return pm.getApplicationLabel(pm.getApplicationInfo(pacote, 0)).toString(); } catch (PackageManager.NameNotFoundException e) { return ""; }
    }

    private static String txt(Bundle e, String k) {
        CharSequence s = e == null ? null : e.getCharSequence(k);
        return s == null ? "" : s.toString().trim();
    }

    private static String corta(String s) { return s.length() > 500 ? s.substring(0, 500) : s; }

    private static String id(String s) throws Exception {
        byte[] b = MessageDigest.getInstance("SHA-256").digest(s.getBytes(StandardCharsets.UTF_8));
        StringBuilder r = new StringBuilder();
        for (int i = 0; i < 12; i++) r.append(String.format("%02x", b[i]));
        return r.toString();
    }

    /** Um aviso só, sem som e sem valores, porque ele aparece na tela bloqueada. */
    static void mostra(Context c, int n) {
        NotificationManager m = c.getSystemService(NotificationManager.class);
        if (n <= 0) { m.cancel(NUM); return; }
        if (Build.VERSION.SDK_INT >= 33 && c.checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != PackageManager.PERMISSION_GRANTED) return;
        m.createNotificationChannel(new NotificationChannel(CANAL, "Lançamentos para aprovar", NotificationManager.IMPORTANCE_LOW));
        Intent i = new Intent(c, Tela.class).setAction("aprovar").addFlags(Intent.FLAG_ACTIVITY_NEW_TASK);
        m.notify(NUM, new Notification.Builder(c, CANAL).setSmallIcon(R.drawable.aviso).setColor(0xfff0602a)
            .setContentTitle(n == 1 ? "1 aviso do banco para conferir" : n + " avisos do banco para conferir")
            .setContentText("Toque para aprovar na Folga")
            .setContentIntent(PendingIntent.getActivity(c, 0, i, PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT))
            .setOnlyAlertOnce(true).setAutoCancel(true).build());
    }
}
