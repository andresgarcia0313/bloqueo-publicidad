"""Herramientas del MCP: navegadores del Mac y medición del bloqueo de publicidad."""
import os
import re
import subprocess
import sys
import tempfile
from urllib.parse import urlsplit

import ventana as v

sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), ".."))
import medir  # noqa: E402


SITIOS = ("adblock.turtlecute.org", "adblock-tester.com", "superadblocktest.com", "canyoublockit.com",
          "coveryourtracks.eff.org", "chromewebstore.google.com", "apps.apple.com", "127.0.0.1")


def sitio_permitido(url):
    """Una página leída no debe poder llevar datos a otra parte: por defecto solo los sitios de la guía.
    SITIOS_PERMITIDOS agrega otros separados por coma; `*` los permite todos."""
    extra = [s.strip().lower() for s in os.environ.get("SITIOS_PERMITIDOS", "").split(",") if s.strip()]
    if "*" in extra:
        return True
    partes = urlsplit(url)
    sitio = (partes.hostname or "").lower()
    return "@" not in partes.netloc and any(sitio == s or sitio.endswith("." + s) for s in (*SITIOS, *extra))


def ventanas():
    """Ventanas visibles de Safari y Chrome, con su proceso y título."""
    return [{"app": x["app_name"], "pid": x["pid"], "ventana": x["window_id"],
             "titulo": x["title"]}
            for x in v.llamar("list_windows")["windows"] if x["app_name"] in v.NAVEGADORES
            and x["is_on_screen"] and x["title"]]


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
    """Abre una dirección de los sitios permitidos (variable SITIOS_PERMITIDOS) en Safari o Google Chrome."""
    if not re.match(r"https?://", url) or '"' in url or "\\" in url:
        raise ValueError("solo direcciones http o https, sin comillas ni barras invertidas")
    if not sitio_permitido(url):
        raise ValueError("sitio fuera de la lista; la persona puede agregarlo en SITIOS_PERMITIDOS")
    if app not in v.NAVEGADORES:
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


def medir_bloqueo(app="Safari", espera=40):
    """Pide 15 archivos reales de publicidad y rastreo y dice cuáles deja pasar el navegador."""
    if app not in v.NAVEGADORES:
        raise ValueError("app debe ser Safari o Google Chrome")
    r = medir.medir(lambda url: abrir_url(url, app), espera)
    if not r["control_ok"]:
        raise v.ErrorControl("la página de control no cargó: la medición no es válida")
    return r
