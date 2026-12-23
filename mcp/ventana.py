"""Lee y pulsa controles de una app del Mac con cua-driver.

El contenido de las ventanas emergentes de Safari (extensiones) no aparece en su
propia ventana sino en el árbol de la ventana que las aloja; aquí se busca ahí.
"""
import json
import os
import re
import shutil
import subprocess
import time

CUA = shutil.which("cua-driver") or os.path.expanduser("~/.local/bin/cua-driver")
FILA = re.compile(r"^\s*- (?:\[(\d+)\] )?(AX\w+)(.*)$")
SESION = "bloqueo-publicidad"
INTERRUPTOR_EXTENSION = re.compile(r"\[id=\S+ \(\w+\)-checkbox")


NAVEGADORES = ("Safari", "Google Chrome")


class ErrorControl(RuntimeError):
    """El controlador rechazó la acción o no encontró el control."""


def llamar(orden, **datos):
    r = subprocess.run([CUA, "call", orden, json.dumps(datos)],
                       capture_output=True, text=True, timeout=60)
    salida = r.stdout.strip() or r.stderr.strip()
    try:
        dato = json.loads(salida)
    except json.JSONDecodeError:
        if r.returncode:
            raise ErrorControl(salida) from None
        return {"texto": salida}
    if isinstance(dato, dict) and dato.get("code"):
        raise ErrorControl(f"{dato['code']}: {dato.get('hint', '')}")
    return dato


def filas(arbol):
    """Convierte el árbol en texto a una lista de controles."""
    lista = []
    for linea in arbol.splitlines():
        m = FILA.match(linea)
        if m:
            fila, rol, resto = m.groups()
            lista.append({"fila": int(fila) if fila else None, "rol": rol,
                          "texto": resto.split(" [actions=")[0].strip()})
    return lista


def buscar(arbol, patron, rol=None):
    """Controles pulsables cuyo texto coincide, en el orden de la pantalla."""
    p = re.compile(patron, re.IGNORECASE)
    return [f for f in filas(arbol) if f["fila"] is not None
            and p.search(f["texto"]) and (rol is None or f["rol"] == rol)]


def ventana_principal(app="Safari"):
    """(pid, ventana) de la ventana visible más grande de la app. Solo navegadores: es la única puerta a la pantalla."""
    if app not in NAVEGADORES:
        raise ErrorControl("app debe ser Safari o Google Chrome")
    todas = [v for v in llamar("list_windows")["windows"]
             if v["app_name"] == app and v["is_on_screen"] and v["title"]]
    if not todas:
        raise ErrorControl(f"{app} no tiene ventanas visibles")
    v = max(todas, key=lambda w: w["bounds"]["width"] * w["bounds"]["height"])
    return v["pid"], v["window_id"]


def leer(pid, ventana, maximo=2500):
    llamar("start_session", session=SESION)
    e = llamar("get_window_state", pid=pid, window_id=ventana, session=SESION,
               max_elements=maximo, include_screenshot=False)
    return e["snapshot_id"], e["tree_markdown"]


def pulsar(pid, ventana, patron, rol=None, indice=0, intentos=3):
    """Pulsa el control que dice «patron»; reintenta si la app estaba ocupada."""
    for intento in range(intentos):
        try:
            return _pulsar(pid, ventana, patron, rol, indice)
        except ErrorControl as e:
            # -25204: la app no atendió y la pulsación no llegó a hacerse.
            if "-25204" not in str(e) or intento == intentos - 1:
                raise
            time.sleep(1.5)


def _pulsar(pid, ventana, patron, rol, indice):
    foto, arbol = leer(pid, ventana)
    halladas = buscar(arbol, patron, rol)
    if len(halladas) <= indice:
        raise ErrorControl(f"No hay control que diga «{patron}»")
    control = halladas[indice]
    if INTERRUPTOR_EXTENSION.search(control["texto"]):
        raise ErrorControl("interruptor de extensión de Safari: volver a encenderla exige la "
                           "huella de la persona; pídela antes o reinicia Safari para recargar reglas")
    datos = {"pid": pid, "window_id": ventana, "session": SESION,
             "element_token": f"{foto}:{control['fila']}"}
    try:
        return control, llamar("click", **datos)
    except ErrorControl as e:
        # Las emergentes de extensiones solo aceptan la pulsación en primer plano.
        if "element_outside_target_window" not in str(e):
            raise
        return control, llamar("click", delivery_mode="foreground", **datos)


def foto(ventana, ruta, ancho=1100):
    """Captura local de una ventana, aunque otra la tape."""
    subprocess.run(["screencapture", "-x", "-o", "-l", str(ventana), ruta], check=True)
    subprocess.run(["sips", "-Z", str(ancho), ruta], capture_output=True, check=True)
    return ruta


def desplazar(pid, ventana, cantidad=1, direccion="down"):
    """Desplaza la página; el controlador exige una captura previa de la ventana."""
    llamar("start_session", session=SESION)
    e = llamar("get_window_state", pid=pid, window_id=ventana, session=SESION,
               max_elements=1, screenshot_out_file="/dev/null")
    x, y = e.get("screenshot_width", 1000) // 2, e.get("screenshot_height", 800) // 2
    return llamar("scroll", pid=pid, window_id=ventana, session=SESION, by="page",
                  direction=direccion, amount=cantidad, x=x, y=y)
