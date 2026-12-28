#!/usr/bin/env python3
"""Generate QR cards for the quest server on your local network."""

import argparse
import re
from pathlib import Path

import qrcode
from PIL import Image, ImageDraw, ImageFont

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--host", default="raspberrypi.local", help="LAN hostname or IPv4 address")
parser.add_argument("--port", type=int, default=3000, help="Match PORT in server.js")
args = parser.parse_args()
if not 1 <= args.port <= 65535:
    parser.error("Port must be between 1 and 65535")
if len(args.host) > 253 or not all(
    re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?", label)
    for label in args.host.split(".")
):
    parser.error("Use a hostname or IP address without a URL scheme, port or path")
base = f"http://{args.host}:{args.port}"
OUT = Path(__file__).resolve().parent / "public" / "qr"
OUT.mkdir(parents=True, exist_ok=True)

# (slug, url_path, label, subtitle, fg_colour)
PAGES = [
    ("start",       "/",              "QUEST START",     "Hand to the player to begin",          "#FFD700", "#050A14"),
    ("stop1",       "/stop/1",        "WAYPOINT 1",      "Fridge / Kitchen",                "#00D4C8", "#050A14"),
    ("stop2",       "/stop/2",        "WAYPOINT 2",      "Coffee Table / Living Room",      "#00D4C8", "#050A14"),
    ("stop3",       "/stop/3",        "WAYPOINT 3",      "Stairs / Hallway",                "#00D4C8", "#050A14"),
    ("stop4",       "/stop/4",        "WAYPOINT 4",      "Garden / Back Door",              "#00D4C8", "#050A14"),
    ("stop5",       "/stop/5",        "WAYPOINT 5",      "Bathroom / Mirror",               "#7B2FBE", "#050A14"),
    ("stop6",       "/stop/6",        "WAYPOINT 6",      "Airing Cupboard / Linen",         "#FF6B35", "#050A14"),
    ("stop7",       "/stop/7",        "WAYPOINT 7",      "Oven / Kitchen",                  "#FF6B35", "#050A14"),
    ("stop8",       "/stop/8",        "WAYPOINT 8",      "Kitchen Hob",                     "#00D4C8", "#050A14"),
    ("stop9",       "/stop/9",        "WAYPOINT 9",      "Living Room / Sofa",              "#FFD700", "#050A14"),
    ("stop10",      "/stop/10",       "WAYPOINT 10",     "Bedroom",                         "#FFD700", "#050A14"),
    ("certificate", "/certificate",   "CERTIFICATE",     "Atlas Seal of the Traveller",     "#FFD700", "#050A14"),
]

try:
    FONT_BOLD  = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 16)
    FONT_REG   = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
except OSError:
    FONT_BOLD  = ImageFont.load_default()
    FONT_REG   = ImageFont.load_default()

for (slug, path, label, subtitle, fg, bg) in PAGES:
    url = f"{base}{path}"

    qr = qrcode.QRCode(
        version=3,
        error_correction=qrcode.constants.ERROR_CORRECT_H,
        box_size=10,
        border=5,
    )
    qr.add_data(url)
    qr.make(fit=True)

    # Keep high contrast and a quiet zone even after adding the border.
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")

    w, h = img.size
    panel_h = 72
    total = Image.new("RGB", (w, h + panel_h), color=bg)
    total.paste(img, (0, 0))

    draw = ImageDraw.Draw(total)

    # Divider line
    draw.rectangle([(0, h), (w, h + 2)], fill=fg)

    # Label
    draw.text((w // 2, h + 14), label,    fill=fg,      font=FONT_BOLD, anchor="mm")
    draw.text((w // 2, h + 36), subtitle, fill="#4a6a80", font=FONT_REG,  anchor="mm")
    draw.text((w // 2, h + 56), url,      fill="#b0c8d4", font=FONT_REG,  anchor="mm")

    # Border
    draw.rectangle([(0, 0), (w - 1, h + panel_h - 1)], outline=fg, width=2)

    out_path = OUT / f"qr_{slug}.png"
    total.save(out_path)
    print(f"  {out_path.name}  {url}")

print(f"Generated {len(PAGES)} QR codes for {base}")
print("Test one on your phone before printing.")
print("Where to hide each QR code")
locations = [
    ("qr_start.png",       "Glue onto the printed Starting Clue Card and hand to the player"),
    ("qr_stop1.png",       "Hide near or on the FRIDGE"),
    ("qr_stop2.png",       "Hide near the COFFEE TABLE / LIVING ROOM FLOOR"),
    ("qr_stop3.png",       "Hide near the STAIRS or HALLWAY"),
    ("qr_stop4.png",       "Hide near the BACK DOOR or GARDEN"),
    ("qr_stop5.png",       "Hide near the BATHROOM MIRROR"),
    ("qr_stop6.png",       "Hide in or near the AIRING CUPBOARD / LINEN"),
    ("qr_stop7.png",       "Hide near the OVEN"),
    ("qr_stop8.png",       "Hide near the KITCHEN HOB"),
    ("qr_stop9.png",       "Hide under a SOFA CUSHION"),
    ("qr_stop10.png",      "Hide in / under the BED or BEDROOM"),
    ("qr_certificate.png", "Optional: include with the final prize pile"),
]
for fname, loc in locations:
    print(f"  {fname:<22}  {loc}")
