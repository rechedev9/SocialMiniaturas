# AGENTS.md — GIMP 3 + MCP Viral YouTube Thumbnails Runbook (Codex)

This repository gives an AI coding agent (such as OpenAI Codex) everything required to:
1. Install GIMP 3.2+ and `gimp-mcp-plugin` on the user's machine.
2. Enable automatic startup of the GIMP MCP bridge on `127.0.0.1:9877`.
3. Register the `gimp` MCP server in Codex (`~/.codex/config.toml`).
4. Produce high-CTR YouTube Long-Form (16:9, `1280x720`) and YouTube Shorts (9:16, `1080x1920`) thumbnails with editable `.xcf` layers in GIMP 3.

Read this file top to bottom and verify each gate before moving to the next step.

---

## Phase 1 — Install Prerequisites & GIMP 3.2+

Check OS, `uv`, and existing GIMP 3 installation before installing.

### Windows (PowerShell)

```powershell
# 1. Install uv if missing
if (-not (Get-Command uv -ErrorAction SilentlyContinue)) {
  powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
}

# 2. Install GIMP 3.2+ (user scope, silent)
winget install --id GIMP.GIMP.3 --exact --silent --accept-package-agreements --accept-source-agreements --scope user
```

### macOS

```bash
brew install uv
brew install --cask gimp
```

### Linux (Ubuntu / Debian / Flatpak)

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
flatpak install -y flathub org.gimp.GIMP
```

---

## Phase 2 — Install `gimp-mcp-plugin` & Configure Autostart

Always install `gimp-mcp-plugin` as a persistent `uv tool` so MCP clients launch the local `gimp-mcp-server` binary instantly without `uvx` network startup timeouts.

```bash
uv tool install gimp-mcp-plugin --force
```

Locate the installed `gimp-mcp-server` binary:
- Windows: `%USERPROFILE%\.local\bin\gimp-mcp-server.exe`
- macOS / Linux: `~/.local/bin/gimp-mcp-server`

### Install the GIMP Plug-in into GIMP's active `major.minor` config directory

GIMP 3 creates a versioned config folder (`3.0`, `3.2`, etc.). Ensure the `plug-ins` subfolder exists first if GIMP has never been opened yet, then install the plugin and enable autostart in `gimp-mcp.json`.

#### Windows (PowerShell, GIMP 3.2)

```powershell
$gimpDir = "$env:APPDATA\GIMP\3.2"
New-Item -ItemType Directory -Force -Path "$gimpDir\plug-ins" | Out-Null
gimp-mcp-plugin install-plugin --gimp-dir $gimpDir

@'
{
  "autostart": true,
  "port": 9877
}
'@ | Set-Content -Path "$gimpDir\gimp-mcp.json" -Encoding UTF8
```

#### macOS (GIMP 3.2)

```bash
GIMP_DIR="$HOME/Library/Application Support/GIMP/3.2"
mkdir -p "$GIMP_DIR/plug-ins"
gimp-mcp-plugin install-plugin --gimp-dir "$GIMP_DIR"
printf '{\n  "autostart": true,\n  "port": 9877\n}\n' > "$GIMP_DIR/gimp-mcp.json"
```

#### Linux (Standard or Flatpak GIMP 3.2)

```bash
# Standard install: ~/.config/GIMP/3.2
# Flatpak install: ~/.var/app/org.gimp.GIMP/config/GIMP/3.2
GIMP_DIR="$HOME/.config/GIMP/3.2"
mkdir -p "$GIMP_DIR/plug-ins"
gimp-mcp-plugin install-plugin --gimp-dir "$GIMP_DIR"
printf '{\n  "autostart": true,\n  "port": 9877\n}\n' > "$GIMP_DIR/gimp-mcp.json"
```

Note: If GIMP uses a different minor version (for example `3.0` or `3.4`), check GIMP's **Edit > Preferences > Folders > Plug-ins** and pass its parent directory to `--gimp-dir`.

---

## Phase 3 — Register `gimp` MCP in OpenAI Codex

Codex uses TOML (`~/.codex/config.toml`) with the exact table prefix `[mcp_servers.<name>]`.

### Option A — CLI (Recommended)

Windows (use full path to avoid PATH issues):
```powershell
codex mcp add gimp -- "$env:USERPROFILE\.local\bin\gimp-mcp-server.exe"
```

macOS / Linux:
```bash
codex mcp add gimp -- "$HOME/.local/bin/gimp-mcp-server"
```

### Option B — Edit `~/.codex/config.toml` directly

```toml
[mcp_servers.gimp]
command = "C:\\Users\\YOUR_USER\\.local\\bin\\gimp-mcp-server.exe"
args = []
startup_timeout_sec = 30
tool_timeout_sec = 120
```

Verify registration:
```bash
codex mcp list
```

Restart the Codex session (or run `/mcp`) so the 78+ `gimp` tools load into the active toolset.

---

## Phase 4 — Launch GIMP 3 & Verify the Live Bridge

Important Windows gotcha: spawning `gimp-3.2.exe` from a short-lived non-detached shell can close GIMP when the shell exits. Launch GIMP detached (via `explorer.exe` on Windows, `open -a GIMP` on macOS, or have the user open GIMP from their desktop), wait ~10–15 seconds on first boot, then verify port `9877`:

```bash
python scripts/check_gimp_bridge.py
```

Expected output:
```text
OK: {"status": "success", "results": {"running": true, "port": 9877}}
```

Once connected, call the `gimp` MCP tool `check_server` to confirm end-to-end MCP connectivity.

---

## Phase 5 — Viral YouTube Thumbnail Production Pipeline

Never ask an AI image generator to render small HUD elements, game killfeeds, exact scores, or crisp typography. Always split production into 3 deterministic stages:

### Stage 1 — Cinematic Base Scene (ZERO text / ZERO HUD)
- Generate or edit the base scene using your image generation/editing tool (passing real face/subject/prop reference images whenever available).
- Follow the art-direction template in `prompts/base-scene-brief.md`:
  - Dual-tone rim lighting integrating the subject naturally into the scene (no pasted studio cutout look).
  - High-emotion expression matching the video hook.
  - Clean negative space reserved for overlays (upper-right or lower-left for 16:9; top 20% sky and safe zone above bottom 20% UI for 9:16 Shorts).
  - Strict prohibition: **no text, no letters, no numbers, no logos, no HUD**.

### Stage 2 — Crisp Transparent Overlays (Zero AI Text Distortion)
- Decide whether the thumbnail needs text at all. Top viral gaming/esports thumbnails often work best with **zero headline text** (letting the visual hook + game element carry the story) or a **1–2 word curiosity hook** (never repeating the video title word-for-word).
- Render transparent RGBA overlay PNGs with `scripts/render_overlay.py` (uses system Chrome/Edge headless with `--default-background-color=00000000`, zero npm installs required):
  - Modern condensed bold typography (e.g. `Barlow Condensed 900 Italic` or `Montserrat 900`, crisp white + single accent color + soft dark drop shadow — avoid outdated Impact + orange gradient + heavy black outlines).
  - Optional game HUD/killfeed overlays in true CSS 3D perspective with clean vector icons.

### Stage 3 — Layered Assembly & Finishing in Live GIMP 3 (via `gimp` MCP)
For each format (`1280x720` for Long-Form, `1080x1920` for Shorts):
1. `open_image` on the generated base artwork.
2. `scale_image` to exact target dimensions (`1280x720` or `1080x1920`, `interpolation: "cubic"`).
3. Apply punchy final grade to the base layer:
   - `adjust_brightness_contrast` (e.g. `brightness: 3`, `contrast: 14`)
   - `adjust_hue_saturation` (e.g. `saturation: 10`)
   - `sharpen` (e.g. `amount: 0.45`, `radius: 2.0`)
4. Import each transparent PNG overlay as its own named layer with `open_image_as_layer` (`position: 0`, `offset_x: 0`, `offset_y: 0`).
5. Save the editable layered master with `save_xcf` so the human can toggle or nudge any layer in GIMP 3.
6. Export the final YouTube-ready file with `export_image` (`format: "jpg"`, `quality: 95`, `flatten: true`).
7. **Mandatory Visual QA Gate**: Inspect the exported `.jpg` (or call `get_state_snapshot`) and verify:
   - Zero overlap on the subject's eyes, face, or hair.
   - Zero clipping in YouTube Shorts bottom 20% UI zone and top 5% margin.
   - Instant legibility at small mobile feed size (320px wide).
   - If any overlap or legibility flaw exists, adjust the layer and re-export before presenting to the user.
