"""Herramientas del MCP: navegadores del Mac y medición del bloqueo de publicidad."""
import functools
import http.server
import os
import re
import subprocess
import tempfile
import threading
import time

import ventana as v

AQUI = os.path.dirname(os.path.realpath(__file__))


def ventanas():
    """Ventanas visibles con su aplicación, proceso y título."""
    return [{"app": x["app_name"], "pid": x["pid"], "ventana": x["window_id"],
             "titulo": x["title"]}
            for x in v.llamar("list_windows")["windows"] if x["is_on_screen"] and x["title"]]


def leer_controles(filtro=".", app="Safari", maximo=60):
    """Controles que coinciden con el filtro (expresión regular), también en emergentes de extensiones."""
    pid, w = v.ventana_principal(app)
    _, arbol = v.leer(pid, w)
    return [f"{f['fila']} {f['rol']} {f['texto'][:140]}" for f in v.buscar(arbol, filtro)][:maximo]


def pulsar_control(texto, rol="", app="Safari", indice=0):
    """Pulsa el control cuyo texto coincide. Safari exige huella para ENCENDER extensiones."""
    pid, w = v.ventana_principal(app)
    control, r = v.pulsar(pid, w, texto, rol or None, indice)
    return {"pulsado": control["texto"][:140], "efecto": r.get("effect", "")}


def abrir_url(url, app="Safari", pestana_nueva=True):
    """Abre una dirección en Safari o Google Chrome."""
    if not re.match(r"https?://", url) or '"' in url or "\\" in url:
        raise ValueError("solo direcciones http o https, sin comillas ni barras invertidas")
    if app not in ("Safari", "Google Chrome"):
        raise ValueError("app debe ser Safari o Google Chrome")
    actual = "current tab" if app == "Safari" else "active tab"
    orden = (f'tell window 1 to make new tab with properties {{URL:"{url}"}}'
             if pestana_nueva else f'set URL of {actual} of window 1 to "{url}"')
    if pestana_nueva and app == "Safari":
        orden = f'tell window 1 to set current tab to (make new tab with properties {{URL:"{url}"}})'
    r = subprocess.run(["osascript", "-e", f'tell application "{app}" to {orden}'],
                       capture_output=True, text=True, timeout=20)
    if r.returncode and "-1719" in r.stderr:   # la app no tiene ninguna ventana abierta
        r = subprocess.run(["open", "-a", app, url], capture_output=True, text=True, timeout=20)
    if r.returncode:
        raise v.ErrorControl(r.stderr.strip())
    return "abierta"


def capturar(app="Safari", ancho=1000):
    """Captura la ventana en un archivo local y devuelve la ruta."""
    _, w = v.ventana_principal(app)
    fd, ruta = tempfile.mkstemp(prefix="ventana-", suffix=".png")
    os.close(fd)
    return v.foto(w, ruta, ancho)


def resumir(texto):
    """Separa lo que cargó de lo que se bloqueó en la página de diagnóstico."""
    filas = re.findall(r"fetch=(\w+) script=(\w+) https://([^\s\"]+)", texto)
    # Chrome rechaza HTML cargado como script: el control se mira con fetch.
    pasan = [u for _, s, u in filas if s == "PASA" and "example.com" not in u]
    return {"probados": max(len(filas) - 1, 0), "bloqueados": max(len(filas) - 1, 0) - len(pasan),
            "pasan": pasan, "anuncios_reales": re.findall(r"(\w+)=REAL", texto),
            "control_ok": any("example.com" in u and f == "PASA" for f, _, u in filas)}


def medir_bloqueo(app="Safari", espera=9):
    """Pide 15 archivos reales de publicidad y rastreo y dice cuáles deja pasar el navegador."""
    class Silencioso(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    fabrica = functools.partial(Silencioso, directory=os.path.join(AQUI, "..", "pagina"))
    with http.server.ThreadingHTTPServer(("127.0.0.1", 0), fabrica) as srv:
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        abrir_url(f"http://127.0.0.1:{srv.server_port}/", app)
        fin = time.time() + espera + 12
        while time.time() < fin:
            time.sleep(3)
            pid, w = v.ventana_principal(app)
            _, arbol = v.leer(pid, w)
            if "FIN" in arbol and "fetch=" in arbol:
                break
        srv.shutdown()
    r = resumir(arbol)
    if not r["control_ok"]:
        raise v.ErrorControl("la página de control no cargó: la medición no es válida")
    return r
