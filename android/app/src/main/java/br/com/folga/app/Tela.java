package br.com.folga.app;

import android.Manifest;
import android.app.Activity;
import android.app.NotificationManager;
import android.content.ActivityNotFoundException;
import android.content.ComponentName;
import android.content.ContentValues;
import android.content.Intent;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.SystemClock;
import android.provider.MediaStore;
import android.provider.Settings;
import android.webkit.JavascriptInterface;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.ValueCallback;
import android.webkit.WebChromeClient;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import java.io.OutputStream;
import java.lang.ref.WeakReference;
import java.nio.charset.StandardCharsets;

/** A tela é a mesma Folga do navegador; aqui ela ganha acesso aos avisos guardados pelo Ouvinte. */
public class Tela extends Activity {
    private static final String CASA = "https://wendyyoshiyuki.github.io/folga/";
    private static WeakReference<Tela> aberta = new WeakReference<>(null);
    private WebView web;
    private ValueCallback<Uri[]> arquivo;
    private volatile boolean visivel;
    private static long ultimaQueda = -30001;

    @Override protected void onCreate(Bundle b) {
        super.onCreate(b);
        web = new WebView(this);
        web.setBackgroundColor(getColor(R.color.fundo));
        WebSettings s = web.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setTextZoom(100);
        web.addJavascriptInterface(new Ponte(), "FolgaAndroid");
        web.setWebViewClient(new WebViewClient() {
            /* só a Folga abre aqui dentro, porque a página tem acesso aos avisos */
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) {
                if (daCasa(r.getUrl())) return false;
                try { startActivity(new Intent(Intent.ACTION_VIEW, r.getUrl())); } catch (ActivityNotFoundException ignorado) { /* sem navegador */ }
                return true;
            }
            @Override public void onReceivedError(WebView v, WebResourceRequest r, WebResourceError e) {
                if (r.isForMainFrame()) v.loadDataWithBaseURL(null, SEM_REDE, "text/html", "utf-8", null);
            }
            /* sem isto, quando o Android encerra a página (falta de memória), o app inteiro cai e leva junto a leitura dos avisos */
            @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
                long agora = SystemClock.elapsedRealtime();
                boolean reabre = visivel && agora - ultimaQueda > 30000;
                ultimaQueda = agora;
                if (reabre) recreate(); else finish();
                return true;
            }
        });
        web.setWebChromeClient(new WebChromeClient() {
            @Override public boolean onShowFileChooser(WebView v, ValueCallback<Uri[]> cb, FileChooserParams p) {
                if (arquivo != null) arquivo.onReceiveValue(null);
                arquivo = cb;
                /* backup e fatura: qualquer tipo, porque nem todo gerenciador reconhece .json e .ofx */
                try { startActivityForResult(new Intent(Intent.ACTION_OPEN_DOCUMENT).addCategory(Intent.CATEGORY_OPENABLE).setType("*/*"), 1); }
                catch (ActivityNotFoundException e) { arquivo = null; return false; }
                return true;
            }
        });
        setContentView(web);
        web.loadUrl(CASA + ancora(getIntent()));
    }

    private static final String SEM_REDE = "<meta name=viewport content='width=device-width'><body style='background:#2a2e31;color:#f3f4f4;font:16px sans-serif;padding:32px'><h2>Sem internet</h2><p>Na primeira vez, a Folga precisa de internet para abrir. Depois ela funciona sem.</p><p><a style='color:#ffb493' href='" + CASA + "'>Tentar de novo</a></p>";

    private static boolean daCasa(Uri u) {
        return "https".equals(u.getScheme()) && "wendyyoshiyuki.github.io".equals(u.getHost()) && u.getPath() != null && u.getPath().startsWith("/folga/");
    }

    private static String ancora(Intent i) {
        String a = i == null ? null : i.getAction();
        return "lancar".equals(a) ? "#lancar" : "aprovar".equals(a) ? "#aprovar" : "";
    }

    /** Avisa a tela aberta. Devolve false se a Folga não está na frente. */
    static boolean chegou() {
        Tela t = aberta.get();
        if (t == null || !t.visivel) return false;
        t.runOnUiThread(t::puxa);
        return true;
    }

    private void puxa() { web.evaluateJavascript("window.folgaAvisos&&folgaAvisos()", null); }

    @Override protected void onNewIntent(Intent i) {
        super.onNewIntent(i);
        String a = ancora(i);
        if (!a.isEmpty()) web.evaluateJavascript("location.hash='" + a + "'", null);
    }

    @Override protected void onResume() {
        super.onResume();
        visivel = true;
        aberta = new WeakReference<>(this);
        web.onResume();
        puxa();
    }

    @Override protected void onPause() {
        visivel = false;
        web.onPause();
        super.onPause();
    }

    @Override protected void onDestroy() {
        web.destroy();
        super.onDestroy();
    }

    @Override public void onBackPressed() {
        web.evaluateJavascript("!!(window.folgaVolta&&folgaVolta())", r -> { if (!"true".equals(r)) moveTaskToBack(true); });
    }

    @Override protected void onActivityResult(int q, int r, Intent d) {
        super.onActivityResult(q, r, d);
        if (q != 1 || arquivo == null) return;
        arquivo.onReceiveValue(r == RESULT_OK && d != null && d.getData() != null ? new Uri[]{d.getData()} : null);
        arquivo = null;
    }

    /** O que a página pode pedir ao Android. */
    private final class Ponte {
        @JavascriptInterface public String avisos() { return Caixinha.fila(Tela.this); }
        @JavascriptInterface public void recebidos(String ids) { Caixinha.tira(Tela.this, ids); }
        @JavascriptInterface public String desligados() { return Caixinha.desligados(Tela.this); }
        @JavascriptInterface public void desliga(String json) { Caixinha.desliga(Tela.this, json); }

        @JavascriptInterface public void pendentes(int n) {
            Caixinha.pendentes(Tela.this, n);
            if (visivel) Ouvinte.mostra(Tela.this, 0); // com a Folga aberta, o aviso dela não serve mais
        }

        @JavascriptInterface public boolean acesso() {
            return getSystemService(NotificationManager.class).isNotificationListenerAccessGranted(new ComponentName(Tela.this, Ouvinte.class));
        }

        @JavascriptInterface public void pedeAcesso() {
            runOnUiThread(() -> {
                if (Build.VERSION.SDK_INT >= 33 && checkSelfPermission(Manifest.permission.POST_NOTIFICATIONS) != android.content.pm.PackageManager.PERMISSION_GRANTED)
                    requestPermissions(new String[]{Manifest.permission.POST_NOTIFICATIONS}, 2);
                else abreAcesso();
            });
        }

        @JavascriptInterface public void compartilha(String t) {
            runOnUiThread(() -> startActivity(Intent.createChooser(new Intent(Intent.ACTION_SEND).setType("text/plain").putExtra(Intent.EXTRA_TEXT, t), null)));
        }

        @JavascriptInterface public boolean salva(String nome, String texto) {
            ContentValues v = new ContentValues();
            v.put(MediaStore.Downloads.DISPLAY_NAME, nome);
            v.put(MediaStore.Downloads.MIME_TYPE, "application/json");
            Uri u = getContentResolver().insert(MediaStore.Downloads.EXTERNAL_CONTENT_URI, v);
            if (u == null) return false;
            try (OutputStream o = getContentResolver().openOutputStream(u)) { o.write(texto.getBytes(StandardCharsets.UTF_8)); return true; }
            catch (Exception e) { getContentResolver().delete(u, null, null); return false; }
        }
    }

    @Override public void onRequestPermissionsResult(int q, String[] p, int[] r) {
        super.onRequestPermissionsResult(q, p, r);
        if (q == 2) abreAcesso();
    }

    private void abreAcesso() {
        try {
            if (Build.VERSION.SDK_INT >= 30) {
                startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_DETAIL_SETTINGS).putExtra(Settings.EXTRA_NOTIFICATION_LISTENER_COMPONENT_NAME, new ComponentName(this, Ouvinte.class).flattenToString()));
                return;
            }
        } catch (ActivityNotFoundException ignorado) { /* cai na lista geral */ }
        startActivity(new Intent(Settings.ACTION_NOTIFICATION_LISTENER_SETTINGS));
    }
}
