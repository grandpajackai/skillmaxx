#!/usr/bin/env python3
"""Generate static per-page Open Graph images (1200x630, no numbers so they never go stale) into src/assets/og/.
Matches src/assets/og.png (logo cropped from it). Needs Pillow and the Inter variable font.
Usage: python3 growth/seo/make_og_images.py   (re-run only when agents, categories or kinds change)"""
import os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "src/assets/og"); os.makedirs(OUT, exist_ok=True)
FONT = "/usr/share/fonts/truetype/sand-box/google/Inter/Inter-VariableFont_opsz,wght.ttf"
base = Image.open(os.path.join(ROOT, "src/assets/og.png")).convert("RGB")
logo = base.crop((60, 60, 322, 140))      # mark + wordmark
def _bg():
    import numpy as np
    yy, xx = np.mgrid[0:630, 0:1200]
    r = np.sqrt((xx - 820) ** 2 + (yy - 200) ** 2) / 620.0
    w = np.clip(1 - r, 0, 1) ** 2                      # soft falloff, 0 at the edge
    base_c = np.array([10, 10, 11], float); glow_c = np.array([30, 34, 14], float)
    arr = base_c + (glow_c - base_c) * w[..., None]
    return Image.fromarray(arr.astype("uint8"), "RGB")
bg = _bg()
LIME, WHITE, GREY = (198, 244, 50), (245, 245, 246), (150, 152, 158)
def font(sz, w):
    f = ImageFont.truetype(FONT, sz)
    try: f.set_variation_by_axes([14, w])
    except Exception: pass
    return f
def make(name, kicker, headline, hi, sub):
    im = bg.copy(); im.paste(logo, (60, 60)); d = ImageDraw.Draw(im)
    d.text((62, 168), kicker.upper(), font=font(24, 600), fill=LIME)
    # wrap headline to 3 lines max, highlight word hi
    HI = set(hi.lower().replace("?", "").split()); words = headline.split(); lines = []; cur = ""
    f = font(70, 800)
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > 1070 and cur: lines.append(cur); cur = w
        else: cur = t
    lines.append(cur)
    y = 218
    for ln in lines[:3]:
        x = 62
        for w in ln.split():
            col = LIME if w.strip(".,?").lower() in HI else WHITE
            d.text((x, y), w, font=f, fill=col); x += d.textlength(w, font=f) + d.textlength(" ", font=f)
        y += 86
    d.text((62, y + 24), sub, font=font(28, 500), fill=GREY)
    im.save(os.path.join(OUT, name + ".png"), optimize=True)
AG = {"claude-code": "Claude Code", "codex": "Codex", "grok-build": "Grok Build", "cursor": "Cursor", "pi": "Pi"}
for s, n in AG.items():
    make(f"works-in-{s}", "Tested nightly", f"What actually works in {n}.", n, "Skills, plugins and MCP servers, installed for real")
    make(f"best-for-{s}", "Install-tested", f"Best add-ons for {n}.", n, "Ranked from real nightly installs")
CATS = {"development": "development", "productivity": "productivity", "database": "database", "mcp-servers": "MCP servers", "monitoring": "monitoring", "security": "security", "design": "design", "deployment": "deployment"}
for s, n in CATS.items():
    make(f"best-{s}", "Install-tested", f"Best {n} add-ons that actually install.", "actually", "Claude Code · Codex · Grok Build · Cursor · Pi")
make("best-which-mcp-servers-install-cleanly", "Install-tested", "Which MCP servers install cleanly?", "cleanly?", "Claude Code · Codex · Grok Build · Cursor · Pi")
make("best-plugins", "Install-tested", "Best agent plugins that actually install.", "actually", "Claude Code · Codex · Grok Build · Cursor · Pi")
make("compare-agents", "Compared", "Which coding agent installs the most add-ons?", "most", "Claude Code · Codex · Grok Build · Cursor · Pi")
print(len(os.listdir(OUT)), "images in", OUT)
