# GIMP 3 + MCP para Miniaturas Virales de YouTube (Guía para Codex y Agentes)

Flujo completo y 100 por cien open source en el lado de composición para que un agente de IA como **OpenAI Codex** instale GIMP 3, conecte el servidor MCP oficial de GIMP y produzca miniaturas editables por capas para **vídeos largos (16:9, 1280x720)** y **YouTube Shorts (9:16, 1080x1920)**.

Sin pagar Photoshop, sin instalar modelos de IA locales pesados en tu GPU y dejando siempre un archivo `.xcf` editable por capas abierto en GIMP 3 por si quieres mover un texto o apagar una capa a mano en cinco segundos.

---

## Arranque rápido para tu amigo con Codex

Clona este repositorio (o abre la carpeta en Codex) y pega este prompt tal cual en Codex:

```text
Lee AGENTS.md en este repositorio y ejecuta paso a paso las fases 1 a 4 para instalar GIMP 3, el plugin gimp-mcp con arranque automático en el puerto 9877 y registrar el servidor MCP gimp en mi configuración de Codex. Verifica que el puente responda antes de terminar.
```

Cuando Codex termine y recargues la sesión con `/mcp`, ya podrás pedirle miniaturas en 16:9 y 9:16 siguiendo la Fase 5 de `AGENTS.md`.

---

## Cómo funciona el flujo en 3 fases

1. **Escena base cinematográfica sin texto ni HUD**
   - El agente genera o edita la escena principal usando referencias reales de cara, personaje, arma o escenario.
   - Regla de oro: nunca pedir texto pequeño, números de ELO ni interfaces de juego a la IA generativa. Solo iluminación coherente, expresión fuerte, profundidad de campo y aire libre para las capas.
2. **Capas transparentes nítidas generadas por código**
   - Con `scripts/render_overlay.py` se generan PNG transparentes perfectos usando Chrome o Edge headless (sin instalar dependencias de Node): titulares modernos limpios o HUDs como killfeeds en perspectiva 3D con iconos vectoriales.
3. **Montaje por capas y acabado en GIMP 3 en vivo vía MCP**
   - El agente abre la base en GIMP 3, escala a `1280x720` o `1080x1920`, aplica contraste, saturación y enfoque, importa cada overlay en su propia capa con nombre, guarda el maestro editable `.xcf` y exporta el `.jpg` final listo para YouTube.
   - Antes de darlo por bueno, el agente inspecciona visualmente el resultado para confirmar que nada pisa la cara ni cae en la franja inferior que tapa la interfaz de YouTube Shorts.

---

## Estructura del repositorio

| Ruta | Qué hace |
|---|---|
| `AGENTS.md` | Runbook técnico completo para que Codex instale GIMP 3 + `gimp-mcp` y produzca miniaturas sin errores. |
| `scripts/check_gimp_bridge.py` | Comprueba si GIMP 3 está escuchando correctamente en `127.0.0.1:9877`. |
| `scripts/render_overlay.py` | Genera capas PNG transparentes de texto moderno o killfeed CS2 usando Chrome/Edge headless. |
| `prompts/base-scene-brief.md` | Plantilla de dirección de arte para escenas base en 16:9 y 9:16. |

---

## Trucos clave que evitan los 4 fallos más típicos

- **Instala el binario con `uv tool install gimp-mcp-plugin`**: en lugar de poner `uvx gimp-mcp-plugin@latest` en `config.toml` (que puede fallar por timeout al arrancar el MCP), apunta directamente al ejecutable instalado `gimp-mcp-server`.
- **Activa `autostart: true` en `gimp-mcp.json`**: así no tienes que ir cada vez a `Tools > MCP > Start MCP Server` al abrir GIMP 3.
- **Carpeta versionada de GIMP 3**: GIMP guarda los plugins en una subcarpeta `major.minor` (por ejemplo `3.2`). Si actualizas GIMP a `3.4`, vuelve a ejecutar `gimp-mcp-plugin install-plugin`.
- **Menos texto, más historia visual**: si la imagen y un elemento visual claro (como un killfeed o una reacción) ya cuentan la jugada, deja la portada sin texto o con un gancho corto de 1 o 2 palabras en tipografía moderna limpia, nunca repitiendo el título del vídeo.

---

## Referencias open source usadas

- GIMP 3: https://www.gimp.org/
- GIMP MCP Plugin: https://github.com/gimp-mcp/gimp-mcp
- `uv` (gestor de paquetes Python): https://docs.astral.sh/uv/
