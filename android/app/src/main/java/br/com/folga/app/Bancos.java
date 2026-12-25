package br.com.folga.app;

import java.text.Normalizer;
import java.util.Locale;
import java.util.regex.Pattern;

/** Diz de qual banco é um app e se o texto parece falar de dinheiro. Sem dependência do Android, para poder testar. */
final class Bancos {
    private static final Pattern DINHEIRO = Pattern.compile("r\\$|\\bpix\\b|transfer|compra|pagamento|\\bsaque\\b|deposito|estorn");
    private static final Pattern CODIGO = Pattern.compile("\\b(codigo|token|senha)\\b");

    private Bancos() {}

    static String limpo(String s) {
        return Normalizer.normalize(s == null ? "" : s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toLowerCase(Locale.ROOT);
    }

    /** Pelo pacote ou pelo nome do app, porque a Caixa tem vários apps. Devolve null se não for um dos bancos. */
    static String de(String pacote, String nome) {
        String p = limpo(pacote), n = limpo(nome).trim();
        if (p.equals("com.nu.production") || n.equals("nubank") || n.equals("nu")) return "nubank";
        if (p.equals("com.mercadopago.wallet") || n.startsWith("mercado pago")) return "mercadopago";
        if (p.startsWith("br.gov.caixa.") || p.startsWith("br.com.gabba.caixa") || n.equals("caixa") || n.startsWith("caixa ") || n.endsWith(" caixa")) return "caixa";
        return null;
    }

    static boolean interessa(String titulo, String texto) {
        String t = limpo(titulo + " " + texto);
        if (CODIGO.matcher(t).find() && !t.contains("r$")) return false;
        return DINHEIRO.matcher(t).find();
    }
}
