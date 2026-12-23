import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "mcp"))
import herramientas as h  # noqa: E402
import servidor  # noqa: E402
import ventana as v  # noqa: E402

ARBOL = '''- [0] AXWindow "Prueba"
      - AXPopover (uBlock Origin Lite)
        - AXStaticText = "sin fila"
        - [7] AXGroup (Abrir panel de control) [actions=[press]]
  - [9] AXCheckBox "EasyList" [actions=[press]]'''


class Pruebas(unittest.TestCase):
    def test_busca_dentro_de_emergentes(self):
        self.assertEqual(v.buscar(ARBOL, "panel de control")[0]["fila"], 7)
        self.assertEqual(v.buscar(ARBOL, "sin fila"), [])
        self.assertEqual(v.buscar(ARBOL, "EasyList", "AXButton"), [])

    def _pulsar(self, respuestas):
        with mock.patch.object(v, "leer", return_value=("s1", ARBOL)), \
                mock.patch.object(v.time, "sleep"), \
                mock.patch.object(v, "llamar", side_effect=respuestas) as ll:
            v.pulsar(1, 2, "panel de control")
        return ll

    def test_emergente_pasa_a_primer_plano(self):
        ll = self._pulsar([v.ErrorControl("element_outside_target_window: x"), {}])
        self.assertEqual(ll.call_args.kwargs["delivery_mode"], "foreground")

    def test_reintenta_app_ocupada(self):
        self.assertEqual(self._pulsar([v.ErrorControl("returned -25204"), {}]).call_count, 2)

    def test_otro_error_no_se_reintenta(self):
        with self.assertRaises(v.ErrorControl):
            self._pulsar([v.ErrorControl("user_busy: x"), {}])

    def test_no_toca_interruptores_de_extensiones(self):
        arbol = "- [8] AXCheckBox [id=net.raymondhill.uBlock-Origin-Lite.Extension (WY4R6PNRF6)-checkbox actions=[press]]"
        with mock.patch.object(v, "leer", return_value=("s1", arbol)), \
                mock.patch.object(v, "llamar") as ll, self.assertRaises(v.ErrorControl):
            v.pulsar(1, 2, "uBlock")
        ll.assert_not_called()

    def test_abrir_url_rechaza_inyeccion(self):
        for mala in ('file:///etc/passwd', 'https://a.co" & do shell script "x', "javascript:1"):
            with self.assertRaises(ValueError):
                h.abrir_url(mala)

    def test_abre_aunque_no_haya_ventana(self):
        falla = mock.Mock(returncode=1, stderr="Índice no válido. (-1719)")
        with mock.patch.object(h.subprocess, "run", side_effect=[falla, mock.Mock(returncode=0)]) as r:
            self.assertEqual(h.abrir_url("https://example.com/", "Google Chrome"), "abierta")
        self.assertEqual(r.call_args.args[0][:3], ["open", "-a", "Google Chrome"])

    def test_resumen(self):
        t = ("fetch=PASA script=PASA https://ads.x/a.js\nfetch=x script=bloqueado https://b.x/\n"
             "fetch=PASA script=bloqueado https://example.com/")
        self.assertEqual(h.resumir(t), {"probados": 2, "bloqueados": 1,
                                        "pasan": ["ads.x/a.js"], "control_ok": True,
                                        "anuncios_reales": []})
        self.assertEqual(h.resumir("gpt=REAL\nga=sustituto")["anuncios_reales"], ["gpt"])
        self.assertFalse(h.resumir("")["control_ok"])

    def test_protocolo(self):
        r = servidor.atender({"method": "tools/list"})
        self.assertEqual(len(r["tools"]), 6)
        json.dumps(r)
        self.assertTrue(servidor.llamar("no_existe", {})["isError"])


if __name__ == "__main__":
    unittest.main()
