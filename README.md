# Bloqueo de publicidad en Mac: uBlock Origin Lite y AdGuard juntos

Guía probada para dejar los dos bloqueadores funcionando a la vez en Safari y Chrome, solo con funciones gratuitas y sin dañar los sitios. Incluye una página de diagnóstico propia, 49 reglas adicionales y un servidor MCP opcional para que un agente mida y ajuste.

**¿Lo va a hacer un agente de IA?** Empieza por [AGENTS.md](AGENTS.md).

## Resultado medido

macOS 27.3.1, Safari 27.3.1 y Chrome 159, diciembre de 2026, en un solo equipo:

| Probador | Safari antes | Safari después | Chrome antes | Chrome después |
|---|---|---|---|---|
| [turtlecute](https://adblock.turtlecute.org/) | 60 % | **97 %** | 100 % | **100 %** |
| [AdBlock Tester](https://adblock-tester.com/) | sin medir | **100/100** | 22 de 22 | sin repetir |
| [Super Ad Block Test](https://superadblocktest.com/) | sin medir | **80 %** | 75 % | **90 %** |

"Antes" en Safari es con los bloqueadores instalados pero sin configurar. En Chrome ya estaban activos con sus ajustes iniciales. Once sitios populares siguieron cargando bien, entre ellos YouTube, Google, Mercado Libre, CNN y un banco.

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

## Chrome

1. Instala [uBlock Origin Lite](https://chromewebstore.google.com/detail/ddkjiahejlhfcafbddmgiahcphecmpfh) y [AdGuard AdBlocker](https://chromewebstore.google.com/detail/bgnkhhnnamicmpeenaelnjfhikgbkllg).
2. uBlock Origin Lite: modo **Óptimo**, todas las listas predeterminadas, y además Cookie Notices, Overlay Notices, Notifications y las de tu idioma. Aquí la lista "uBlock filters" no estorba.
3. AdGuard > Filtros: enciende **Bloqueo de anuncios, Privacidad y Seguridad**. Deja apagados "Widgets de redes sociales" y "Elementos molestos".
4. AdGuard > Reglas del usuario: pulsa el lápiz, pega [reglas/adguard-reglas.txt](reglas/adguard-reglas.txt) y guarda.

## Comprobar

```sh
bin/abrir-probadores Safari            # abre los cinco probadores
bin/medir Safari                       # página de diagnóstico propia
bin/medir "Google Chrome"
```

Cómo leer la página de diagnóstico:

- `fetch=bloqueado script=bloqueado`: bien.
- `script=PASA` con `gpt=sustituto`, `ga=sustituto` o "sustituto o ausente": también bien. uBlock entrega un archivo vacío para que el sitio no se dañe.
- `REAL`: se está cargando publicidad o medición de verdad.
- `example.com` debe decir `fetch=PASA`. Si no, la medición no vale: no hay conexión.

**No persigas el 100 % en Super Ad Block Test.** Parte de lo que falta es el inicio de sesión de Facebook, el video de YouTube y los chats de soporte.

## Problemas conocidos

| Síntoma | Causa | Solución |
|---|---|---|
| AdGuard Mini instalado, pero no filtra | Sigue en su pantalla de bienvenida | Abrirla y terminarla |
| Listas activas en Safari, pero pasan anuncios | Safari usa las reglas anteriores | Cerrar Safari y volver a abrirlo |
| En Safari pasan los anuncios de Google con los dos encendidos | La lista "uBlock filters" los deja pasar aunque AdGuard los bloquee; turtlecute baja de 97 % a 93 % | Apagarla solo en Safari |
| Desaparecen los chats de soporte | "Bloquear widgets" de AdGuard | Apagarlo |
| No se puede reactivar una extensión por control remoto | Safari exige Touch ID | No apagarla de forma remota |
| Un sitio pide desactivar el bloqueador | Detección del sitio | Apagar los dos solo en ese sitio, desde su icono |

## Contenido

| Ruta | Qué es |
|---|---|
| `AGENTS.md` | Procedimiento para un agente de IA |
| `reglas/adguard-reglas.txt` | 49 reglas para redes de publicidad que las listas dejaron pasar |
| `pagina/index.html` | Diagnóstico con 15 archivos reales de publicidad y rastreo |
| `bin/` | Medir, abrir probadores y arrancar el servidor MCP |
| `mcp/` | Servidor MCP opcional para Safari y Chrome; requiere [cua-driver](https://github.com/trycua/cua) |

## Límites

- Las 49 reglas se probaron en Chrome, no en Safari.
- No se probaron pagos, ni todos los inicios de sesión, ni Cover Your Tracks.
- Los puntajes cambian con las versiones de las listas y de los probadores.
