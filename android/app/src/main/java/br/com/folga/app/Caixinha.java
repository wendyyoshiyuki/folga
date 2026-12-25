package br.com.folga.app;

import android.content.Context;
import android.content.SharedPreferences;
import java.util.HashSet;
import java.util.Set;
import org.json.JSONArray;
import org.json.JSONException;
import org.json.JSONObject;

/** Guarda os avisos no aparelho até a tela da Folga buscar. Só este app consegue ler. */
final class Caixinha {
    private static final int MAX = 500;
    private static final Object TRAVA = new Object();

    private Caixinha() {}

    private static SharedPreferences p(Context c) {
        return c.getSharedPreferences("avisos", Context.MODE_PRIVATE);
    }

    private static JSONArray lista(Context c, String k) {
        try { return new JSONArray(p(c).getString(k, "[]")); } catch (JSONException e) { return new JSONArray(); }
    }

    private static Set<String> textos(JSONArray a) {
        Set<String> s = new HashSet<>();
        for (int i = 0; i < a.length(); i++) s.add(a.optString(i));
        return s;
    }

    private static JSONArray corta(JSONArray a) {
        if (a.length() <= MAX) return a;
        JSONArray n = new JSONArray();
        for (int i = a.length() - MAX; i < a.length(); i++) n.put(a.opt(i));
        return n;
    }

    /** Devolve false se este aviso já passou por aqui. */
    static boolean guarda(Context c, String id, JSONObject aviso) {
        synchronized (TRAVA) {
            JSONArray vistos = lista(c, "vistos");
            if (textos(vistos).contains(id)) return false;
            JSONArray fila = lista(c, "fila");
            fila.put(aviso);
            vistos.put(id);
            return p(c).edit().putString("fila", corta(fila).toString()).putString("vistos", corta(vistos).toString()).commit();
        }
    }

    static String fila(Context c) {
        synchronized (TRAVA) { return lista(c, "fila").toString(); }
    }

    static int quantos(Context c) {
        synchronized (TRAVA) { return lista(c, "fila").length(); }
    }

    static void tira(Context c, String ids) {
        synchronized (TRAVA) {
            try {
                Set<String> s = textos(new JSONArray(ids));
                JSONArray fila = lista(c, "fila"), n = new JSONArray();
                for (int i = 0; i < fila.length(); i++) {
                    JSONObject o = fila.optJSONObject(i);
                    if (o != null && !s.contains(o.optString("id"))) n.put(o);
                }
                p(c).edit().putString("fila", n.toString()).commit();
            } catch (JSONException ignorado) { /* lista malformada: não apaga nada */ }
        }
    }

    static String desligados(Context c) { return lista(c, "desligados").toString(); }

    static boolean desligado(Context c, String banco) { return textos(lista(c, "desligados")).contains(banco); }

    static void desliga(Context c, String json) {
        try { p(c).edit().putString("desligados", new JSONArray(json).toString()).commit(); } catch (JSONException ignorado) { /* mantém como estava */ }
    }

    /** Quantos a tela já mostrou como pendentes, para somar no aviso da Folga. */
    static void pendentes(Context c, int n) { p(c).edit().putInt("pendentes", n).apply(); }

    static int pendentes(Context c) { return p(c).getInt("pendentes", 0); }
}
