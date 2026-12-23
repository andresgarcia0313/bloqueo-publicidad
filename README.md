# Bloqueo de publicidad: uBlock Origin y AdGuard juntos

Guía probada para dejar los dos bloqueadores funcionando a la vez en **Windows, Linux y macOS**, solo con funciones gratuitas y sin dañar los sitios. Incluye un medidor propio que funciona en los tres sistemas y 49 reglas adicionales.

**¿Lo va a hacer un agente de IA?** Empieza por [AGENTS.md](AGENTS.md).

| Navegador | Sistemas | Sección |
|---|---|---|
| Chrome, Edge, Brave, Chromium | Windows, Linux, macOS | [Chrome y similares](#chrome-y-similares) |
| Firefox | Windows, Linux, macOS | [Firefox](#firefox) |
| Safari | macOS | [Safari](#safari) |

## Chrome y similares

Los pasos son iguales en los tres sistemas.

1. Instala [uBlock Origin Lite](https://chromewebstore.google.com/detail/ddkjiahejlhfcafbddmgiahcphecmpfh) y [AdGuard AdBlocker](https://chromewebstore.google.com/detail/bgnkhhnnamicmpeenaelnjfhikgbkllg). En Edge, acepta antes "Permitir extensiones de otras tiendas".
2. **uBlock Origin Lite**, en su panel de configuración: modo **Óptimo**, todas las listas predeterminadas y además Cookie Notices, Overlay Notices, Notifications y las de tu idioma.
3. **AdGuard > Filtros:** enciende **Bloqueo de anuncios, Privacidad y Seguridad**. Deja apagados "Widgets de redes sociales" y "Elementos molestos".
4. **AdGuard > Reglas del usuario:** pulsa el lápiz, pega [reglas/adguard-reglas.txt](reglas/adguard-reglas.txt) y guarda.

## Firefox

Firefox admite la versión completa de uBlock Origin, más potente que la Lite. **Esta sección no está medida todavía.**

1. Instala [uBlock Origin](https://addons.mozilla.org/firefox/addon/ublock-origin/) y [AdGuard AdBlocker](https://addons.mozilla.org/firefox/addon/adguard-adblocker/).
2. En uBlock Origin conserva las listas predeterminadas y agrega las de avisos de cookies y las de tu idioma.
3. En AdGuard sigue los pasos 3 y 4 de Chrome.

## Safari

1. Instala [uBlock Origin Lite](https://apps.apple.com/app/id6745342698) y [AdGuard Mini](https://apps.apple.com/app/id1440147259) desde la App Store.
2. **Abre AdGuard Mini y termina su bienvenida.** Hasta que aceptes su licencia no filtra nada.
3. En Safari > Ajustes > Extensiones, marca uBlock Origin Lite y todas las de AdGuard. Safari pide Touch ID.
4. En el panel de uBlock Origin Lite:
   - Modo de filtrado: **Óptimo**.
   - **Apaga** "uBlock filters - Ads, trackers, and more" (ver [problemas conocidos](#problemas-conocidos)).
   - Enciende EasyList, EasyPrivacy, Cookie Notices, Overlay Notices, Notifications y las listas de tu idioma.
5. En AdGuard Mini enciende todo **menos "Bloquear widgets"**, que quita los chats de soporte.
6. **Cierra Safari por completo y vuelve a abrirlo.** Sin esto muestra las listas activas, pero no las aplica.

## Medir

Solo necesita Python 3.9 o posterior. En Windows usa `python`; en Linux y macOS, `python3`.

```sh
python medir.py                       # navegador predeterminado
python medir.py --navegador chrome    # chrome, edge, brave, chromium, firefox o safari
python medir.py --json                # para programas y agentes
python medir.py --probadores          # abre los probadores públicos
```

Pide 15 direcciones reales de publicidad y rastreo. Sirve para comparar antes y después:

| Situación medida | Protegidos | Publicidad real activada |
|---|---|---|
| Chrome sin bloqueadores (Windows) | 0 de 15 | Sí |
| Chrome con los dos, sin aplicar esta guía (Linux) | 7 de 15 | No |
| Chrome con esta guía (macOS) | **14 de 15** | No |
| Safari con esta guía (macOS) | **14 de 15** | No |

- **Sustituidos:** el bloqueador entregó un archivo inerte para que el sitio no se dañe. Es normal y cuenta como protegido.
- **Pasaron:** el navegador llegó al servidor de publicidad. No siempre significa que veas un anuncio.
- **Publicidad real activada:** esta es la señal grave.

### Probadores públicos

macOS 27.3.1, Safari 27.3.1 y Chrome 159, diciembre de 2026, en un solo equipo:

| Probador | Safari antes | Safari después | Chrome antes | Chrome después |
|---|---|---|---|---|
| [turtlecute](https://adblock.turtlecute.org/) | 60 % | **97 %** | 100 % | **100 %** |
| [AdBlock Tester](https://adblock-tester.com/) | sin medir | **100/100** | 22 de 22 | sin repetir |
| [Super Ad Block Test](https://superadblocktest.com/) | sin medir | **80 %** | 75 % | **90 %** |

**No persigas el 100 % en Super Ad Block Test.** Parte de lo que falta es el inicio de sesión de Facebook, el video de YouTube y los chats de soporte.

## Problemas conocidos

| Síntoma | Causa | Solución |
|---|---|---|
| AdGuard Mini instalado, pero no filtra | Sigue en su pantalla de bienvenida | Abrirla y terminarla |
| Listas activas en Safari, pero pasan anuncios | Safari usa las reglas anteriores | Cerrar Safari y volver a abrirlo |
| En Safari pasan los anuncios de Google con los dos encendidos | La lista "uBlock filters" los deja pasar aunque AdGuard los bloquee; turtlecute baja de 97 % a 93 % | Apagarla solo en Safari |
| Desaparecen los chats de soporte | "Bloquear widgets" de AdGuard | Apagarlo |
| No se puede reactivar una extensión de Safari por control remoto | Safari exige Touch ID | No apagarla de forma remota |
| Un sitio pide desactivar el bloqueador | Detección del sitio | Apagar los dos solo en ese sitio, desde su icono |

## Contenido

| Ruta | Qué es | Sistemas |
|---|---|---|
| `medir.py` y `pagina/` | Medidor de bloqueo | Windows, Linux, macOS |
| `reglas/adguard-reglas.txt` | 49 reglas para redes de publicidad que las listas dejaron pasar | Windows, Linux, macOS |
| `AGENTS.md` | Procedimiento para un agente de IA | Windows, Linux, macOS |
| `mcp/` y `bin/` | Servidor MCP opcional para manejar Safari y Chrome; requiere [cua-driver](https://github.com/trycua/cua) | macOS |

## Qué falta por probar

- La configuración completa se aplicó y midió en macOS. En Windows y Linux se probó el medidor, no la guía de principio a fin.
- Edge, Brave, Chromium y Firefox no se han medido.
- Las 49 reglas se probaron en Chrome, no en Safari ni en Firefox.
- No se probaron pagos, ni todos los inicios de sesión, ni Cover Your Tracks.
