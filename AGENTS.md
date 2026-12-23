# Procedimiento para un agente

Objetivo: uBlock Origin Lite y AdGuard encendidos **a la vez** en Safari y Chrome, solo con funciones gratuitas y sin dañar sitios. Los ajustes exactos están en [README.md](README.md); aquí va el orden que evita esperas.

## 1. Pide todo a la persona en un solo mensaje, al empezar

Estos pasos son suyos. No los hagas ni los rodees:

- Aceptar la licencia de AdGuard Mini en su bienvenida.
- Autorizar la instalación de las extensiones, que leen datos de todos los sitios.
- Touch ID para encender extensiones de Safari.
- "Abrir" en el aviso de macOS, si Chrome es nuevo.
- Permisos de Accesibilidad y Grabación de pantalla, si usarás el servidor MCP.
- Permiso para reiniciar Safari. Anota antes sus pestañas y vuelve a abrirlas.

## 2. Orden de trabajo

1. Mide antes de tocar: `medir_bloqueo` del MCP, o `bin/medir`. Guarda el resultado.
2. Safari: pasos 2 a 6 del README. Reinicia **una sola vez**, al final.
3. Chrome: pasos 2 a 4. Las opciones de cada extensión están en:
   - `chrome-extension://ddkjiahejlhfcafbddmgiahcphecmpfh/dashboard.html`
   - `chrome-extension://bgnkhhnnamicmpeenaelnjfhikgbkllg/pages/options.html`
4. Mide de nuevo. Si un cambio baja el resultado, reviértelo.
5. Abre sitios que la persona use y comprueba que carguen, reproduzcan video y conserven el chat.

## 3. Criterio de terminado

- [ ] Los dos bloqueadores activos en cada navegador.
- [ ] `anuncios_reales` vacío y `control_ok` verdadero.
- [ ] turtlecute en 95 % o más.
- [ ] Sitios de uso diario sin fallas.
- [ ] Ninguna función de pago ni periodo de prueba activado.

## 4. Trampas ya resueltas

- **Nunca apagues una extensión de Safari para recargarla.** Volver a encenderla exige Touch ID. Reinicia Safari. El MCP se niega a tocar ese interruptor.
- Las ventanas emergentes de extensiones de Safari no aparecen en su propia ventana: sus controles están en el árbol de accesibilidad de la ventana que las aloja, y solo aceptan clic en primer plano.
- Un aviso de macOS sin responder puede impedir los clics en primer plano. Pide a la persona que lo atienda.
- Chrome puede traducir los probadores: busca los textos en español y en inglés.
- El editor de reglas de AdGuard en Chrome no aparece como campo de texto: haz clic dentro y luego escribe.
- Chrome rechaza HTML cargado como script; por eso el control de `example.com` se mira con `fetch`.
- Los archivos de Google que "pasan" en Chrome suelen ser sustitutos vacíos de uBlock. Mira `anuncios_reales`, no solo `pasan`.
- No leas las carpetas de datos de Safari ni de las extensiones: macOS las protege. Usa la interfaz.

## 5. Servidor MCP (opcional)

Requiere macOS y [cua-driver](https://github.com/trycua/cua). No tiene otras dependencias.

```json
{"mcpServers": {"bloqueo-publicidad-mac": {"command": "/ruta/al/repo/bin/servidor-mcp"}}}
```

| Herramienta | Uso |
|---|---|
| `medir_bloqueo(app)` | Pide 15 archivos reales de publicidad y dice cuáles pasan |
| `leer_controles(filtro, app)` | Controles visibles, también de emergentes de extensiones |
| `pulsar_control(texto, rol, app)` | Pulsa por texto |
| `abrir_url(url, app)` | Abre una dirección |
| `capturar(app)` | Captura la ventana en un archivo local |
| `ventanas()` | Lista las ventanas visibles |

`app` es `Safari` o `Google Chrome`. Pruebas: `/usr/bin/python3 pruebas/test_navegador.py`.
