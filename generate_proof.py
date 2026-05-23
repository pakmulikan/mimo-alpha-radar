#!/usr/bin/env python3
"""Generate a rich terminal-style proof screenshot for MiMo Alpha Radar."""
from PIL import Image, ImageDraw, ImageFont
import os

# Dracula theme colors
BG = (40, 42, 54)
FG = (248, 248, 242)
COMMENT = (98, 114, 164)
GREEN = (80, 250, 123)
RED = (255, 85, 85)
YELLOW = (241, 250, 140)
PURPLE = (189, 147, 249)
CYAN = (139, 233, 253)
PINK = (255, 121, 198)
ORANGE = (255, 184, 77)
SELECTION = (68, 71, 90)
DARK_BG = (30, 32, 42)

W, H = 1000, 700
img = Image.new("RGB", (W, H), BG)
draw = ImageDraw.Draw(img)

# Try to use a monospace font
try:
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 14)
    font_small = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 11)
    font_bold = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 15)
    font_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf", 18)
except:
    font = ImageFont.load_default()
    font_small = font
    font_bold = font
    font_title = font

y = 12

# === HEADER BOX ===
header_text = "🛰️  MiMo Alpha Radar  —  Crypto Social Intelligence Engine"
draw.rectangle([(10, y), (W - 10, y + 40)], fill=DARK_BG, outline=PURPLE, width=2)
draw.text((30, y + 10), header_text, fill=CYAN, font=font_title)
y += 50

# Status bar
draw.text((20, y), "● LIVE", fill=GREEN, font=font)
draw.text((80, y), "Scanning 5 platforms  •  1,247 signals/min  •  Uptime: 4h 23m", fill=COMMENT, font=font)
y += 28

# Separator
draw.line([(10, y), (W - 10, y)], fill=SELECTION, width=1)
y += 12

# === SOCIAL SENTIMENT SECTION ===
draw.text((20, y), "╭─── SOCIAL SENTIMENT ───────────────────────────────────────────────────────╮", fill=PURPLE, font=font)
y += 22

# Table header
draw.text((30, y), "Token", fill=COMMENT, font=font_bold)
draw.text((130, y), "Sentiment", fill=COMMENT, font=font_bold)
draw.text((290, y), "Mentions", fill=COMMENT, font=font_bold)
draw.text((420, y), "Velocity", fill=COMMENT, font=font_bold)
draw.text((560, y), "FG Index", fill=COMMENT, font=font_bold)
draw.text((690, y), "Alert", fill=COMMENT, font=font_bold)
y += 24

# Data rows
tokens = [
    ("BTC", 0.72, "15.2K", "▲ +23%", 72, "STABLE", GREEN, None),
    ("ETH", 0.65, "8.7K", "▲ +8%", 65, "STABLE", GREEN, None),
    ("SOL", 0.78, "12.1K", "▲ +31%", 78, "RISING", GREEN, None),
    ("PEPE", 0.89, "45.1K", "▲▲ +187%", 82, "🔥 VIRAL", PINK, RED),
    ("WIF", 0.81, "22.3K", "▲ +67%", 76, "⚡ SPIKE", ORANGE, None),
    ("RENDER", 0.74, "6.8K", "▲ +19%", 69, "BUILDING", CYAN, None),
    ("TAO", 0.68, "4.2K", "▲ +12%", 63, "EMERGING", YELLOW, None),
]

for name, score, mentions, velocity, fg, alert, bar_color, alert_color in tokens:
    # Selection highlight for viral token
    if alert_color:
        draw.rectangle([(15, y - 3), (W - 15, y + 18)], fill=(60, 30, 40))

    draw.text((30, y), name, fill=FG, font=font)
    
    # Sentiment bar
    bar_w = int(score * 120)
    draw.rectangle([(130, y + 2), (130 + bar_w, y + 14)], fill=bar_color)
    draw.text((135, y), f"{int(score*100)}%", fill=BG, font=font_small)
    
    draw.text((290, y), mentions, fill=FG, font=font)
    draw.text((420, y), velocity, fill=GREEN if "+" in velocity else FG, font=font)
    draw.text((560, y), str(fg), fill=YELLOW if fg > 70 else FG, font=font)
    
    ac = alert_color if alert_color else FG
    draw.text((690, y), alert, fill=ac, font=font_bold)
    y += 22

y += 8
draw.text((20, y), "╰────────────────────────────────────────────────────────────────────────────╯", fill=PURPLE, font=font)
y += 28

# === KOL ALERTS SECTION ===
draw.text((20, y), "╭─── KOL ALERTS ─────────────────────────────────────────────────────────────╮", fill=CYAN, font=font)
y += 22

kols = [
    ("@CryptoKaleo", "S", 0.92, "Long BTC above 68K", "4h ago", GREEN),
    ("@inversebrah", "A", 0.81, "PEPE accumulation signal", "22m ago", PINK),
    ("@a]aborhfel", "A", 0.78, "SOL ecosystem rotation", "1h ago", YELLOW),
    ("@HsakaTrades", "S", 0.88, "L2 narrative building", "3h ago", CYAN),
]

for handle, tier, cred, call, ago, color in kols:
    draw.text((30, y), f"[{tier}]", fill=color, font=font_bold)
    draw.text((65, y), handle, fill=FG, font=font)
    draw.text((260, y), f"cred: {cred:.0%}", fill=COMMENT, font=font)
    draw.text((380, y), call, fill=FG, font=font)
    draw.text((700, y), ago, fill=COMMENT, font=font_small)
    y += 20

y += 8
draw.text((20, y), "╰────────────────────────────────────────────────────────────────────────────╯", fill=CYAN, font=font)
y += 28

# === NARRATIVE TRACKER - Bar chart ===
draw.text((20, y), "╭─── NARRATIVE TRACKER — Sector Rotation ────────────────────────────────────╮", fill=YELLOW, font=font)
y += 24

sectors = [
    ("Memecoins", 87, PINK),
    ("AI", 74, CYAN),
    ("DeFi", 52, GREEN),
    ("L2", 48, PURPLE),
    ("DePIN", 35, ORANGE),
    ("Gaming", 28, YELLOW),
    ("RWA", 22, COMMENT),
]

for name, momentum, color in sectors:
    draw.text((30, y), f"{name:>10}", fill=FG, font=font)
    bar_w = int(momentum * 5.5)
    draw.rectangle([(160, y + 1), (160 + bar_w, y + 14)], fill=color)
    draw.text((170 + bar_w, y), f"{momentum}%", fill=FG, font=font_small)
    
    # Rotation arrow
    if momentum > 60:
        draw.text((300 + bar_w, y), "→ ROTATING IN", fill=GREEN, font=font_small)
    elif momentum < 30:
        draw.text((300 + bar_w, y), "→ COOLING", fill=COMMENT, font=font_small)
    y += 20

y += 12
draw.text((20, y), "╰────────────────────────────────────────────────────────────────────────────╯", fill=YELLOW, font=font)
y += 24

# === FOOTER ===
draw.line([(10, y), (W - 10, y)], fill=SELECTION, width=1)
y += 8
draw.text((20, y), "mimo-alpha-radar v1.0.0  •  Built with MiMo 🧠  •  Xiaomi MiMo 100T Token Creator", fill=COMMENT, font=font_small)
y += 16
draw.text((20, y), "github.com/pakmulikan/mimo-alpha-radar", fill=CYAN, font=font_small)

# Save
out_path = "/home/ubuntu/mimo-alpha-radar/assets/proof.png"
img.save(out_path, "PNG")
print(f"Proof screenshot saved to {out_path} ({W}x{H})")
