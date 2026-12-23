import os
import sys
import unittest
import urllib.error
import urllib.request
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
import medir  # noqa: E402

BUENA = (b"fetch=bloqueado script=bloqueado https://ads.x/a.js\n"
         b"fetch=PASA script=PASA https://example.com/\ngpt=ausente")


class Pruebas(unittest.TestCase):
    def test_recibe_el_resultado(self):
        def navegador(url):
            with urllib.request.urlopen(url, timeout=5) as r:
                self.assertIn(b"Diagnostico", r.read())
            base, clave = url.split("/index.html?t=")
            with self.assertRaises(urllib.error.HTTPError) as e:   # sin la clave no se acepta
                urllib.request.urlopen(base + "/resultado/otra", data=BUENA, timeout=5)
            e.exception.close()
            urllib.request.urlopen(f"{base}/resultado/{clave}", data=BUENA, timeout=5).close()
        r = medir.medir(navegador, espera=5)
        self.assertEqual((r["probados"], r["protegidos"], r["control_ok"]), (1, 1, True))

    def test_clasifica(self):
        r = medir.resumir("fetch=PASA script=bloqueado https://ad.x/\nfetch=bloqueado script=PASA https://b.x/gpt.js\n"
                          "fetch=bloqueado script=bloqueado https://c.x/\nfetch=PASA script=bloqueado https://example.com/\n"
                          "gpt=REAL\nga=sustituto")
        self.assertEqual(r, {"probados": 3, "protegidos": 2, "sustituidos": ["b.x/gpt.js"], "pasan": ["ad.x/"],
                             "anuncios_reales": ["gpt"], "control_ok": True})

    def test_sin_respuesta_no_es_valida(self):
        r = medir.medir(lambda url: None, espera=0.1)
        self.assertFalse(r["control_ok"])
        self.assertIn("no válida", medir.explicar(r))

    def test_orden_por_sistema(self):
        self.assertEqual(medir.orden("safari", "u", sistema="darwin"), ["open", "-a", "Safari", "u"])
        with mock.patch.object(medir.shutil, "which", side_effect=lambda n: "/usr/bin/" + n):
            self.assertEqual(medir.orden("chrome", "u", sistema="linux"), ["/usr/bin/google-chrome", "u"])
        with mock.patch.object(medir, "ruta_windows", return_value=r"C:\chrome.exe"):
            self.assertEqual(medir.orden("chrome", "u", ["--x"], "win32"), [r"C:\chrome.exe", "--x", "u"])

    def test_navegador_que_no_existe(self):
        for sistema in ("linux", "win32"):
            with self.assertRaises(medir.SinNavegador):
                medir.orden("safari", "u", sistema=sistema)


if __name__ == "__main__":
    unittest.main()
