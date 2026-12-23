#!/usr/bin/env python3
"""Mide si el navegador bloquea publicidad y rastreo. Windows, Linux y macOS, sin instalar nada.

  python medir.py                          mide el navegador predeterminado
  python medir.py --navegador chrome       chrome, edge, brave, chromium, firefox o safari
  python medir.py --json                   resultado para programas y agentes
  python medir.py --probadores             abre los probadores públicos

Abre una página local que pide 15 archivos reales de publicidad y devuelve aquí el resultado.
Sale con 0 si midió, 1 si la medición no vale y 2 si no encontró el navegador."""
import argparse
import functools
import http.server
import json
import os
import queue
import re
import secrets
import shutil
import subprocess
import sys
import threading
import webbrowser

PAGINA = os.path.join(os.path.dirname(os.path.realpath(__file__)), "pagina")
PROBADORES = ("https://adblock.turtlecute.org/", "https://adblock-tester.com/", "https://superadblocktest.com/",
              "https://canyoublockit.com/extreme-test/", "https://coveryourtracks.eff.org/")
MAC = {"chrome": "Google Chrome", "edge": "Microsoft Edge", "brave": "Brave Browser", "chromium": "Chromium",
       "firefox": "Firefox", "safari": "Safari"}
LINUX = {"chrome": ("google-chrome", "google-chrome-stable"), "edge": ("microsoft-edge", "microsoft-edge-stable"),
         "brave": ("brave-browser", "brave"), "chromium": ("chromium", "chromium-browser"), "firefox": ("firefox",)}
WINDOWS = {"chrome": "chrome.exe", "edge": "msedge.exe", "brave": "brave.exe", "chromium": "chromium.exe",
           "firefox": "firefox.exe"}


class SinNavegador(RuntimeError):
    """El navegador pedido no está instalado o no existe en este sistema."""


def ruta_windows(exe):
    import winreg
    for raiz in (winreg.HKEY_CURRENT_USER, winreg.HKEY_LOCAL_MACHINE):
        try:
            clave = r"SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths" + "\\" + exe
            return winreg.QueryValue(raiz, clave).strip('"')
        except OSError:
            continue
    return shutil.which(exe)


def orden(navegador, url, extra=(), sistema=sys.platform):
    """Orden que abre la dirección en ese navegador, según el sistema."""
    if sistema == "darwin":
        if navegador in MAC:
            nueva, args = (["-n"], ["--args", *extra]) if extra else ([], [])
            return ["open", *nueva, "-a", MAC[navegador], url, *args]
    elif sistema == "win32":
        ruta = ruta_windows(WINDOWS[navegador]) if navegador in WINDOWS else None
        if ruta:
            return [ruta, *extra, url]
    else:
        for nombre in LINUX.get(navegador, ()):
            if shutil.which(nombre):
                return [shutil.which(nombre), *extra, url]
    raise SinNavegador(f"no encontré {navegador} en este sistema")


def abrir(url, navegador="", extra=()):
    if not navegador:
        if not webbrowser.open(url):
            raise SinNavegador("no hay navegador predeterminado; usa --navegador")
        return None
    return subprocess.Popen(orden(navegador, url, extra), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def resumir(texto):
    """Clasifica cada dirección: `fetch` dice si se llegó al servidor de publicidad y `script`, si algo se ejecutó.

    pasan: se llegó al servidor. sustituidos: no se llegó, pero el bloqueador entregó un archivo inerte
    para que el sitio no se dañe. bloqueados: ninguna de las dos. Los sustituidos cuentan como protegidos."""
    filas = [(f, s, u) for f, s, u in re.findall(r"fetch=(\w+) script=(\w+) https://([^\s\"]+)", texto)]
    control = [f for f, _, u in filas if u.startswith("example.com")]
    filas = [x for x in filas if not x[2].startswith("example.com")]
    pasan = [u for f, _, u in filas if f == "PASA"]
    sustituidos = [u for f, s, u in filas if f != "PASA" and s == "PASA"]
    return {"probados": len(filas), "protegidos": len(filas) - len(pasan), "sustituidos": sustituidos, "pasan": pasan,
            "anuncios_reales": re.findall(r"(\w+)=REAL", texto), "control_ok": control == ["PASA"]}


def medir(abre, espera=40):
    """Sirve la página, la abre con `abre(url)` y espera su respuesta."""
    clave, llegada = secrets.token_urlsafe(16), queue.Queue()

    class Pagina(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_POST(self):
            largo = int(self.headers.get("Content-Length") or 0)
            bien = secrets.compare_digest(self.path, "/resultado/" + clave) and 0 < largo < 65536
            if bien:
                llegada.put(self.rfile.read(largo).decode("utf-8", "replace"))
            self.send_response(204 if bien else 403)
            self.end_headers()

    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Pagina, directory=PAGINA)) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        try:
            abre(f"http://127.0.0.1:{srv.server_port}/index.html?t={clave}")
            return resumir(llegada.get(timeout=espera))
        except queue.Empty:
            return resumir("")
        finally:
            srv.shutdown()


def explicar(r):
    if not r["control_ok"]:
        return "Medición no válida: la página no respondió o no hay conexión a Internet."
    partes = [f"Protegidos: {r['protegidos']} de {r['probados']}."]
    if r["sustituidos"]:
        partes.append(f"De esos, {len(r['sustituidos'])} se cambiaron por archivos inertes: es normal.")
    if r["pasan"]:
        partes.append("Pasaron: " + ", ".join(r["pasan"]))
    if r["anuncios_reales"]:
        partes.append("Se activó publicidad o medición real: " + ", ".join(r["anuncios_reales"]))
    else:
        partes.append("No se activó ninguna biblioteca real de anuncios o medición de Google.")
    return "\n".join(partes)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--navegador", default="", choices=["", *MAC], metavar="NOMBRE")
    p.add_argument("--json", action="store_true")
    p.add_argument("--probadores", action="store_true")
    p.add_argument("--espera", type=int, default=40, help="segundos máximos (40)")
    p.add_argument("--extra", action="append", default=[],
                   help="argumento para el navegador, por ejemplo --extra=--headless=new")
    a = p.parse_args()
    procesos = []
    try:
        if a.probadores:
            for u in PROBADORES:
                abrir(u, a.navegador)
            return 0
        r = medir(lambda u: procesos.append(abrir(u, a.navegador, a.extra)), a.espera)
    except SinNavegador as e:
        print(e, file=sys.stderr)
        return 2
    finally:
        for proceso in procesos:
            if proceso and a.extra:   # con argumentos propios se abrió un navegador aparte: se cierra
                proceso.terminate()
    print(json.dumps(r, ensure_ascii=True) if a.json else explicar(r))
    return 0 if r["control_ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
