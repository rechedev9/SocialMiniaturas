#!/usr/bin/env python3
"""Render crisp transparent RGBA PNG overlay layers for GIMP 3 using Chrome/Edge headless.

Supports:
  - Modern condensed bold hook typography (16:9 and 9:16 safe zones)
  - Optional CS2-style perspective killfeed overlay

Requires zero npm packages: uses local Chrome, Edge, or Chromium binary directly.
"""

import argparse
import html as html_lib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


def find_browser() -> str:
    candidates = [
        shutil.which("chrome"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("msedge"),
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for path in candidates:
        if path and os.path.exists(path):
            return path
    raise FileNotFoundError("Could not find Chrome, Chromium, or Edge binary.")


AK47_SVG = """
<svg viewBox="0 0 120 38" width="76" height="24" fill="#ffffff" xmlns="http://www.w3.org/2000/svg">
  <path d="M2 18 L24 14 L32 14 L36 12 L52 12 L54 9 L58 9 L59 12 L84 12 L86 9 L90 9 L91 12 L117 12 L117 16 L95 16 L93 19 L84 19 L82 21 L69 21 L75 35 L66 37 L59 22 L49 22 L48 27 L44 27 L45 21 L39 21 L35 31 L29 30 L32 21 L24 21 L4 27 Z"/>
</svg>"""

HS_SVG = """
<svg viewBox="0 0 44 36" width="32" height="26" fill="#ffffff" xmlns="http://www.w3.org/2000/svg">
  <circle cx="15" cy="17" r="10"/>
  <rect x="9" y="24" width="12" height="7" rx="2"/>
  <circle cx="11.5" cy="16" r="2.3" fill="#18080a"/>
  <circle cx="18.5" cy="16" r="2.3" fill="#18080a"/>
  <polygon points="15,19 13.5,22 16.5,22" fill="#18080a"/>
  <line x1="25" y1="14" x2="39" y2="14" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>
  <line x1="27" y1="9" x2="36" y2="5" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <line x1="27" y1="19" x2="36" y2="23" stroke="#ffffff" stroke-width="2.2" stroke-linecap="round"/>
  <circle cx="40" cy="14" r="2" fill="#ffffff"/>
</svg>"""


def build_hook_html(w: int, h: int, vertical: bool, white_text: str, accent_text: str, accent_color: str) -> str:
    if vertical:
        pos = "top: 76px; left: 0; width: 100%; align-items: center; text-align: center;"
        fs = "158px"
    else:
        pos = "left: 42px; bottom: 32px; align-items: flex-start; text-align: left;"
        fs = "116px"
    w_esc = html_lib.escape(white_text)
    a_esc = html_lib.escape(accent_text)
    accent_span = f' <span class="accent">{a_esc}</span>' if a_esc else ""
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"/>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:ital,wght@1,900&family=Montserrat:ital,wght@1,900&display=swap" rel="stylesheet">
<style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:{w}px; height:{h}px; background:transparent !important; overflow:hidden; }}
  .wrap {{ position:absolute; {pos} display:flex; flex-direction:column; }}
  .hook {{
    font-family: 'Barlow Condensed', 'Montserrat', 'Segoe UI', sans-serif;
    font-style: italic; font-weight: 900; font-size: {fs};
    line-height: 0.88; letter-spacing: -1px; text-transform: uppercase;
    color: #ffffff;
    text-shadow: 0 6px 24px rgba(0,0,0,0.92), 0 2px 6px rgba(0,0,0,0.98);
  }}
  .accent {{
    color: {accent_color};
    text-shadow: 0 6px 24px rgba(0,0,0,0.95), 0 0 28px rgba(255,45,35,0.65);
  }}
</style></head><body><div class="wrap"><div class="hook">{w_esc}{accent_span}</div></div></body></html>"""


def build_killfeed_html(w: int, h: int, vertical: bool, attacker: str, victims: list[str]) -> str:
    att = html_lib.escape(attacker)
    rows = []
    for i, victim in enumerate(victims):
        mr = (i * 6) if vertical else (i * 8)
        rows.append(
            f'<div class="kf-row" style="margin-right:{mr}px;">'
            f'<span class="attacker">{att}</span>'
            f'<span class="weapon">{AK47_SVG}</span>'
            f'<span class="hs">{HS_SVG}</span>'
            f'<span class="victim">{html_lib.escape(victim)}</span>'
            f'</div>'
        )
    if vertical:
        pos = "bottom: 255px; right: 44px; transform: perspective(900px) rotateY(-10deg) rotateZ(-1.8deg); transform-origin: right bottom; align-items: flex-end;"
        pad, fs = "10px 22px", "32px"
    else:
        pos = "top: 28px; right: 26px; transform: perspective(900px) rotateY(-14deg) rotateZ(2deg); transform-origin: right top; align-items: flex-end;"
        pad, fs = "9px 20px", "29px"
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"/><style>
  * {{ margin:0; padding:0; box-sizing:border-box; }}
  html, body {{ width:{w}px; height:{h}px; background:transparent !important; overflow:hidden; font-family:'Segoe UI','Arial Black',sans-serif; }}
  .stage {{ position:absolute; {pos} display:flex; flex-direction:column; gap:11px; }}
  .kf-row {{
    display:inline-flex; align-items:center; gap:13px; padding:{pad};
    background: linear-gradient(90deg, rgba(16,6,8,0.90) 0%, rgba(30,8,12,0.94) 100%);
    border: 2.5px solid #ff2626; border-radius: 7px;
    box-shadow: 0 0 18px rgba(255,30,30,0.82), 0 0 38px rgba(255,20,20,0.38), inset 0 0 10px rgba(255,40,40,0.22);
  }}
  .attacker {{ color:#ffd15c; font-weight:900; font-size:{fs}; text-shadow:0 2px 6px rgba(0,0,0,0.95); }}
  .victim {{ color:#6cc4ff; font-weight:800; font-size:{fs}; text-shadow:0 2px 6px rgba(0,0,0,0.95); }}
  .weapon, .hs {{ display:inline-flex; align-items:center; filter:drop-shadow(0 0 6px rgba(255,255,255,0.45)); }}
</style></head><body><div class="stage">{''.join(rows)}</div></body></html>"""


def render_html(browser: str, html_str: str, width: int, height: int, out_png: Path) -> None:
    out_png.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=f".gimp_overlay_{os.getpid()}_", dir=str(out_png.parent)) as tmp:
        html_file = Path(tmp) / "overlay.html"
        tmp_png = Path(tmp) / "overlay.png"
        html_file.write_text(html_str, encoding="utf-8")
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--default-background-color=00000000",
            "--force-device-scale-factor=1",
            "--virtual-time-budget=3000",
            f"--window-size={width},{height}",
            f"--screenshot={tmp_png}",
            html_file.resolve().as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=45)
        if res.returncode != 0 or not tmp_png.exists() or tmp_png.stat().st_size == 0:
            raise RuntimeError(f"Headless render failed (rc={res.returncode}): {res.stderr}")
        os.replace(tmp_png, out_png)


def main() -> int:
    parser = argparse.ArgumentParser(description="Render transparent RGBA overlay PNGs for GIMP 3.")
    parser.add_argument("--mode", choices=["hook", "killfeed"], required=True)
    parser.add_argument("--format", choices=["16x9", "9x16"], default="16x9")
    parser.add_argument("--output", required=True, help="Output PNG path")
    parser.add_argument("--text", default="NO", help="Primary white hook word(s)")
    parser.add_argument("--accent", default="MERCY.", help="Optional colored accent word(s)")
    parser.add_argument("--accent-color", default="#ff3b30")
    parser.add_argument("--attacker", default="player")
    parser.add_argument("--victims", default="enemy1,enemy2,enemy3,enemy4")
    args = parser.parse_args()

    vertical = args.format == "9x16"
    w, h = (1080, 1920) if vertical else (1280, 720)
    browser = find_browser()

    if args.mode == "hook":
        doc = build_hook_html(w, h, vertical, args.text, args.accent, args.accent_color)
    else:
        victims = [v.strip() for v in args.victims.split(",") if v.strip()]
        doc = build_killfeed_html(w, h, vertical, args.attacker, victims)

    out_path = Path(args.output).resolve()
    render_html(browser, doc, w, h, out_path)
    print(f"Rendered {out_path} ({w}x{h})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
