package br.com.folga.app;

import static org.junit.Assert.*;

import org.junit.Test;

public class BancosTest {
    @Test public void reconheceOsBancos() {
        assertEquals("nubank", Bancos.de("com.nu.production", "Nubank"));
        assertEquals("mercadopago", Bancos.de("x", "Mercado Pago: cuenta digital"));
        assertEquals("caixa", Bancos.de("br.gov.caixa.tem", "Caixa Tem"));
        assertEquals("caixa", Bancos.de("x", "CAIXA"));
        assertEquals("caixa", Bancos.de("x", "Cartões CAIXA"));
        assertNull(Bancos.de("com.whatsapp", "WhatsApp"));
        assertNull(Bancos.de("com.mercadolibre", "Mercado Livre"));
    }

    @Test public void separaDinheiroDeCodigo() {
        assertTrue(Bancos.interessa("Compra aprovada", "R$ 10,00 em LOJA"));
        assertTrue(Bancos.interessa("Pix recebido", "Toque para ver"));
        assertFalse(Bancos.interessa("CAIXA", "Seu código para compra: 123456"));
        assertFalse(Bancos.interessa("Novidade", "Conheça o novo visual"));
    }
}
