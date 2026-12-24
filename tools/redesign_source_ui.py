import ctypes
import io
import math
import os
import struct
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"c:\Users\loay\Desktop\flexium"
SRC_DFM = os.path.join(BASE_DIR, "tools", "form_source.dfm")
OUT_DFM = os.path.join(BASE_DIR, "tools", "form_source_v2.dfm")
EXE_PATH = os.path.join(BASE_DIR, "flexium install det", "FLEXIUM.exe")
OUT_BG = os.path.join(BASE_DIR, "tools", "source_bg_v2.jpg")
OUT_BH = os.path.join(BASE_DIR, "tools", "button_huge_v2.bmp")
OUT_PREVIEW_ICONS = os.path.join(BASE_DIR, "tools", "icons_v2_preview.png")

# Palette (Anti-AI-Slop Graphite-Slate Telecom Console)
C_BG = (12, 15, 20)           # #0C0F14 base canvas
C_LEFT = (15, 19, 26)         # #0F131A left navigation rail
C_CARD = (17, 22, 31)         # #11161F hardware card
C_DIV = (30, 37, 50)          # #1E2532 structural hairline
C_DIV_SOFT = (27, 34, 48)     # #1B2230 inner divider
C_BTN_N = (20, 25, 34)        # #141922 button normal fill
C_BTN_N_BDR = (36, 45, 60)    # #242D3C button normal border
C_BTN_N_TOP = (44, 54, 71)    # #2C3647 subtle top highlight
C_BTN_H = (28, 35, 49)        # #1C2331 button hover fill
C_BTN_H_BDR = (58, 76, 102)   # #3A4C66 button hover border
C_BTN_H_TOP = (68, 88, 118)   # #445876 hover top highlight
C_BTN_P = (16, 20, 27)        # #10141B button pressed fill
C_BTN_P_BDR = (16, 185, 129)  # #10B981 pressed emerald border
C_TXT_1 = (236, 239, 244)     # #ECEFF4 primary text
C_TXT_2 = (139, 149, 167)     # #8B95A7 secondary text
C_TXT_3 = (91, 101, 119)      # #5B6577 muted text
C_ICON = (154, 165, 184)      # #9AA5B8 monochrome icon
C_ACCENT = (16, 185, 129)     # #10B981 signal emerald
C_ACCENT_TXT = (52, 211, 153) # #34D399 emerald text/icon
C_AMBER = (229, 169, 60)      # #E5A93C Djezzy indicator
C_CRIMSON = (217, 95, 95)     # #D95F5F Ooredoo indicator


def load_font(names, size):
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except Exception:
            pass
    return ImageFont.load_default()


# ------------------------------------------------------------
# 1. Background image (1087 x 558, exact Form_SOURCE ClientSize)
# ------------------------------------------------------------
def generate_background():
    W, H = 1087, 558
    S = 2  # 2x supersampling for crisp vector anti-aliasing
    im = Image.new("RGB", (W * S, H * S), C_BG)
    d = ImageDraw.Draw(im)

    # Left rail matte panel (#0F131A)
    rail_x = 536 * S
    d.rectangle([0, 0, rail_x, H * S], fill=C_LEFT)

    # Subtle architectural hairline grid on the right panel only (barely visible, 4% contrast)
    grid_col = (18, 23, 31)
    for gx in range(536 + 44, W, 44):
        d.line([(gx * S, 0), (gx * S, H * S)], fill=grid_col, width=1)
    for gy in range(44, H, 44):
        d.line([(rail_x, gy * S), (W * S, gy * S)], fill=grid_col, width=1)

    # Crisp 1px vertical structural divider between nav rail and showcase
    d.line([(rail_x, 0), (rail_x, H * S)], fill=C_DIV, width=S)

    # Top thin subtle accent bar (only 3px emerald notch on left edge of rail header? No, cleaner: pure quiet hairline!)
    f_sec = load_font(["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"], 15 * S)
    f_sub = load_font(["segoeui.ttf", "arial.ttf"], 12 * S)
    f_logo = load_font(["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"], 46 * S)
    f_tag = load_font(["segoeui.ttf", "arial.ttf"], 15 * S)
    f_card_hdr = load_font(["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"], 13 * S)
    f_card_meta = load_font(["segoeui.ttf", "arial.ttf"], 12 * S)
    f_op = load_font(["seguisb.ttf", "arialbd.ttf"], 15 * S)
    f_mono = load_font(["consola.ttf", "cour.ttf", "segoeui.ttf"], 13 * S)
    f_foot = load_font(["segoeui.ttf", "arial.ttf"], 12 * S)

    # Left panel header (aligns precisely with Archiver button at y=36..72)
    d.text((40 * S, 35 * S), "Navigation", font=f_sec, fill=C_TXT_1)
    d.text((40 * S, 56 * S), "Serveur · Détail", font=f_sub, fill=C_TXT_3)

    # Subtle separator beneath left panel header
    d.line([(40 * S, 86 * S), (496 * S, 86 * S)], fill=C_DIV_SOFT, width=S)

    # Small quiet footer inside left rail
    d.line([(40 * S, 496 * S), (496 * S, 496 * S)], fill=C_DIV_SOFT, width=S)
    d.ellipse([40 * S, 514 * S, 48 * S, 522 * S], fill=C_ACCENT)
    d.text((56 * S, 509 * S), "Système prêt", font=f_foot, fill=C_TXT_2)
    d.text((412 * S, 509 * S), "Flexium SRV", font=f_foot, fill=C_TXT_3)

    # --------------------------------------------------------
    # Right panel: Brand lockup + Hardware Operator Status Card
    # --------------------------------------------------------
    rx = 592 * S
    card_w = 439 * S  # right edge = 1031 (56px margin matching 536+56=592!)

    # Flat geometric signal mark (3 crisp ascending rounded bars — zero glow, zero orb!)
    mark_x = rx
    mark_y = 74 * S
    bar_w = 7 * S
    bar_gap = 5 * S
    d.rounded_rectangle([mark_x, mark_y + 20 * S, mark_x + bar_w, mark_y + 38 * S], radius=2 * S, fill=C_TXT_3)
    d.rounded_rectangle([mark_x + bar_w + bar_gap, mark_y + 10 * S, mark_x + 2 * bar_w + bar_gap, mark_y + 38 * S], radius=2 * S, fill=C_TXT_2)
    d.rounded_rectangle([mark_x + 2 * (bar_w + bar_gap), mark_y, mark_x + 3 * bar_w + 2 * bar_gap, mark_y + 38 * S], radius=2 * S, fill=C_ACCENT)

    # Wordmark (crisp, zero glow, solid off-white)
    d.text((rx + 46 * S, 62 * S), "FleXium", font=f_logo, fill=C_TXT_1)
    d.text((rx, 126 * S), "Console d'opérations · Recharge & Transferts", font=f_tag, fill=C_TXT_2)

    # Subtle status pill (quiet text + hairline, NOT neon)
    pill_y = 164 * S
    d.rounded_rectangle([rx, pill_y, rx + 132 * S, pill_y + 28 * S], radius=6 * S, fill=C_CARD, outline=C_DIV, width=S)
    d.ellipse([rx + 12 * S, pill_y + 10 * S, rx + 20 * S, pill_y + 18 * S], fill=C_ACCENT)
    d.text((rx + 28 * S, pill_y + 5 * S), "Version Détail", font=f_sub, fill=C_TXT_2)

    # Main visual moment: matte hardware operator matrix card
    cy = 224 * S
    ch = 248 * S
    d.rounded_rectangle([rx, cy, rx + card_w, cy + ch], radius=12 * S, fill=C_CARD, outline=C_DIV, width=S)
    # Tiny top inner highlight line (realistic anodized edge)
    d.line([(rx + 12 * S, cy + S), (rx + card_w - 12 * S, cy + S)], fill=(38, 47, 63), width=S)

    # Card header
    d.text((rx + 24 * S, cy + 18 * S), "Opérateurs pris en charge", font=f_card_hdr, fill=C_TXT_1)
    d.text((rx + card_w - 64 * S, cy + 19 * S), "GSM / DZ", font=f_mono, fill=C_TXT_3)
    d.line([(rx + 24 * S, cy + 48 * S), (rx + card_w - 24 * S, cy + 48 * S)], fill=C_DIV_SOFT, width=S)

    operators = [
        ("Mobilis", "Flexy", "06", C_ACCENT, 4),
        ("Djezzy", "Arsselli", "07", C_AMBER, 4),
        ("Ooredoo", "Storm", "05", C_CRIMSON, 4),
    ]
    for idx, (op_name, svc, prefix, dot_col, bars) in enumerate(operators):
        ry = cy + (64 + idx * 54) * S
        # Operator color dot (semantic, muted)
        d.ellipse([rx + 24 * S, ry + 11 * S, rx + 34 * S, ry + 21 * S], fill=dot_col)
        # Name & service
        d.text((rx + 48 * S, ry + 4 * S), op_name, font=f_op, fill=C_TXT_1)
        d.text((rx + 138 * S, ry + 6 * S), svc, font=f_card_meta, fill=C_TXT_2)
        # Signal bars (minimalist, flat)
        bx0 = rx + card_w - 118 * S
        for b in range(4):
            bh = (6 + b * 4) * S
            bx = bx0 + b * 8 * S
            by = ry + 22 * S - bh
            col = dot_col if b < bars else C_DIV
            d.rounded_rectangle([bx, by, bx + 4 * S, ry + 22 * S], radius=1 * S, fill=col)
        # Prefix mono tag
        d.rounded_rectangle([rx + card_w - 72 * S, ry + 4 * S, rx + card_w - 24 * S, ry + 28 * S], radius=5 * S, fill=C_BTN_N, outline=C_DIV, width=S)
        d.text((rx + card_w - 57 * S, ry + 8 * S), prefix, font=f_mono, fill=C_TXT_2)
        if idx < 2:
            d.line([(rx + 24 * S, ry + 42 * S), (rx + card_w - 24 * S, ry + 42 * S)], fill=C_DIV_SOFT, width=S)

    # Bottom subtle routing line inside card
    ly = cy + ch - 28 * S
    d.line([(rx + 24 * S, cy + ch - 42 * S), (rx + card_w - 24 * S, cy + ch - 42 * S)], fill=C_DIV_SOFT, width=S)
    d.text((rx + 24 * S, ly - 3 * S), "Gestion des puces, clients et transferts centralisée", font=f_sub, fill=C_TXT_3)

    # Ultra-quiet right footer
    d.text((rx, 509 * S), "LoaY Dev  ·  lloay8945@gmail.com", font=f_foot, fill=C_TXT_2)

    # Downsample with Lanczos for razor-sharp output
    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im.save(OUT_BG, "JPEG", quality=98, subsampling=0)
    print(f"Generated background: {OUT_BG} ({im.size}, {os.path.getsize(OUT_BG)} bytes)")


# ------------------------------------------------------------
# 2. AlphaSkins BUTTON_HUGE 3-state rounded bitmap (288x192 24bpp BMP)
#    EXACT size = 165,942 bytes (matches original slot byte-for-byte!)
# ------------------------------------------------------------
def generate_button_huge_bmp():
    W, H = 288, 192
    cell_w, cell_h = 96, 96
    S = 4
    top = Image.new("RGB", (W * S, cell_h * S), C_LEFT)
    td = ImageDraw.Draw(top)

    states = [
        # (fill, border, top_sheen)
        (C_BTN_N, C_BTN_N_BDR, C_BTN_N_TOP),  # Normal
        (C_BTN_H, C_BTN_H_BDR, C_BTN_H_TOP),  # Hover
        (C_BTN_P, C_BTN_P_BDR, C_BTN_P),      # Pressed
    ]

    r = 10 * S  # crisp modern 10px radius (stays exact when WL=WR=WT=WB=32!)
    for idx, (fill, bdr, sheen) in enumerate(states):
        x0 = idx * cell_w * S
        x1 = (idx + 1) * cell_w * S - 1
        y0 = 0
        y1 = cell_h * S - 1
        # Outer 1px border (rounded rectangle)
        td.rounded_rectangle([x0 + 0, y0 + 0, x1 - 0, y1 - 0], radius=r, fill=bdr)
        # Inner body fill (inset by 1px logical = S px)
        td.rounded_rectangle([x0 + S, y0 + S, x1 - S, y1 - S], radius=r - S, fill=fill)
        # Subtle 1px top inner highlight line for realistic machined edge (not glossy!)
        if idx < 2:
            td.line([(x0 + r + 2 * S, y0 + S), (x1 - r - 2 * S, y0 + S)], fill=sheen, width=S)

    top_rs = top.resize((W, cell_h), Image.Resampling.LANCZOS)
    # Bottom half is AlphaSkins mask: pure BLACK (0,0,0) = 100% opaque so
    # anti-aliased rounded corners blend cleanly against #0F131A rail!
    sheet = Image.new("RGB", (W, H), (0, 0, 0))
    sheet.paste(top_rs, (0, 0))

    buf = io.BytesIO()
    sheet.save(buf, "BMP")
    bmp_bytes = buf.getvalue()
    assert len(bmp_bytes) == 165942, f"Unexpected BMP size: {len(bmp_bytes)}"
    with open(OUT_BH, "wb") as f:
        f.write(bmp_bytes)
    print(f"Generated BUTTON_HUGE BMP: {OUT_BH} ({len(bmp_bytes)} bytes)")
    return bmp_bytes


# ------------------------------------------------------------
# 3. Crisp Monochrome Vector Line Icons (4x supersampled)
# ------------------------------------------------------------
def draw_icon_canvas(size=48):
    S = 4
    im = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im), S


def icon_sliders(size=48, col=C_ICON):
    # Clean settings / parametrage sliders
    im, d, S = draw_icon_canvas(size)
    w = max(2, int(2.2 * S))
    c = col + (255,)
    rows = [(14, 20), (24, 32), (34, 18)]
    for y, kx in rows:
        d.line([(10 * S, y * S), ((kx - 4) * S, y * S)], fill=c, width=w)
        d.line([((kx + 4) * S, y * S), (38 * S, y * S)], fill=c, width=w)
        d.ellipse([(kx - 4) * S, (y - 4) * S, (kx + 4) * S, (y + 4) * S], outline=c, width=w)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def icon_users(size=48, col=C_ICON):
    # Clean user outline icon
    im, d, S = draw_icon_canvas(size)
    w = max(2, int(2.2 * S))
    c = col + (255,)
    # Primary head
    d.ellipse([16 * S, 10 * S, 30 * S, 24 * S], outline=c, width=w)
    # Shoulders arc
    d.arc([10 * S, 27 * S, 36 * S, 51 * S], start=180, end=360, fill=c, width=w)
    d.line([(10 * S, 39 * S), (10 * S, 38 * S)], fill=c, width=w)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def icon_activity(size=48, col=C_ICON):
    # Clean tracking bars / suivi clients icon
    im, d, S = draw_icon_canvas(size)
    w = max(2, int(2.2 * S))
    c = col + (255,)
    # Rounded square frame
    d.rounded_rectangle([10 * S, 10 * S, 38 * S, 38 * S], radius=5 * S, outline=c, width=w)
    # Pulse line inside
    pts = [(14 * S, 25 * S), (19 * S, 25 * S), (22 * S, 17 * S), (26 * S, 31 * S), (29 * S, 25 * S), (34 * S, 25 * S)]
    d.line(pts, fill=c, width=w, joint="curve")
    return im.resize((size, size), Image.Resampling.LANCZOS)


def icon_transfer(size=48, col=C_ICON):
    # Clean bidirectional transfer arrows
    im, d, S = draw_icon_canvas(size)
    w = max(2, int(2.2 * S))
    c = col + (255,)
    # Top arrow ->
    d.line([(11 * S, 18 * S), (36 * S, 18 * S)], fill=c, width=w)
    d.line([(30 * S, 12 * S), (36 * S, 18 * S), (30 * S, 24 * S)], fill=c, width=w, joint="curve")
    # Bottom arrow <-
    d.line([(37 * S, 30 * S), (12 * S, 30 * S)], fill=c, width=w)
    d.line([(18 * S, 24 * S), (12 * S, 30 * S), (18 * S, 36 * S)], fill=c, width=w, joint="curve")
    return im.resize((size, size), Image.Resampling.LANCZOS)


def icon_bolt_phone(size=48, col=C_ACCENT_TXT):
    # Clean smartphone + crisp lightning bolt (FLEXY-ARSSELLI-STORM primary!)
    im, d, S = draw_icon_canvas(size)
    w = max(2, int(2.3 * S))
    c = col + (255,)
    d.rounded_rectangle([13 * S, 8 * S, 35 * S, 40 * S], radius=4 * S, outline=c, width=w)
    # Home notch line
    d.line([(21 * S, 35 * S), (27 * S, 35 * S)], fill=c, width=w)
    # Crisp lightning bolt inside screen
    bolt = [(25 * S, 14 * S), (19 * S, 23 * S), (24 * S, 23 * S), (22 * S, 30 * S), (29 * S, 20 * S), (24 * S, 20 * S)]
    d.polygon(bolt, fill=c)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def icon_archive(size=30, col=(180, 190, 208)):
    # Clean archive box (30x30 for SpeedButton3.Glyph)
    im, d, S = draw_icon_canvas(size)
    w = max(2, int(1.9 * S))
    c = col + (255,)
    d.rounded_rectangle([4 * S, 6 * S, 26 * S, 11 * S], radius=1.5 * S, outline=c, width=w)
    d.rounded_rectangle([6 * S, 11 * S, 24 * S, 24 * S], radius=1.5 * S, outline=c, width=w)
    d.line([(12 * S, 16 * S), (18 * S, 16 * S)], fill=c, width=w)
    return im.resize((size, size), Image.Resampling.LANCZOS)


def build_imagelist_blob(orig_il_bytes):
    """Replace slots 0..4 in the exact 192x144 32bpp DIB + 1bpp AND mask."""
    assert orig_il_bytes[:4] == b"IL\x01\x01"
    il = bytearray(orig_il_bytes)
    icons = [
        icon_sliders(48, C_ICON),
        icon_users(48, C_ICON),
        icon_activity(48, C_ICON),
        icon_transfer(48, C_ICON),
        icon_bolt_phone(48, C_ACCENT_TXT),
    ]

    # Preview sheet for debugging
    prev = Image.new("RGB", (48 * 5 + 24, 60), C_BTN_N)
    for i, ic in enumerate(icons):
        prev.paste(ic, (4 + i * 50, 6), ic)
    prev.save(OUT_PREVIEW_ICONS)

    # Color DIB: 192x144 32bpp bottom-up BGRA at offset 0x1c + 54
    W, H = 192, 144
    color_sheet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    mask_sheet = Image.new("1", (W, H), 1)  # 1 = transparent in Windows AND mask

    for idx, ic in enumerate(icons):
        gx = (idx % 4) * 48
        gy = (idx // 4) * 48
        # Blend icon over normal button color so anti-aliased edge has zero halo
        bg = Image.new("RGB", (48, 48), C_BTN_N)
        bg.paste(ic, (0, 0), ic)
        color_sheet.paste(bg.convert("RGBA"), (gx, gy))
        # Mask: 0 (draw) wherever alpha > 28
        a = ic.split()[3]
        mp = mask_sheet.load()
        ap = a.load()
        for yy in range(48):
            for xx in range(48):
                if ap[xx, yy] > 28:
                    mp[gx + xx, gy + yy] = 0

    # Write bottom-up BGRA bytes (alpha = 0x00 to match original Delphi TImageList)
    c_off = 0x1c + 54
    raw_bgra = bytearray(W * H * 4)
    cp = color_sheet.load()
    for y in range(H):
        dst_y = H - 1 - y
        for x in range(W):
            r, g, b, _ = cp[x, y]
            pos = (dst_y * W + x) * 4
            raw_bgra[pos] = b
            raw_bgra[pos + 1] = g
            raw_bgra[pos + 2] = r
            raw_bgra[pos + 3] = 0
    il[c_off : c_off + len(raw_bgra)] = raw_bgra

    # Write bottom-up 1bpp AND mask at 0x1b052 + 62
    m_off = 0x1b052 + 62
    row_bytes = W // 8  # 24 bytes per row (DWORD aligned!)
    raw_mask = bytearray(row_bytes * H)
    mp = mask_sheet.load()
    for y in range(H):
        dst_y = H - 1 - y
        for x in range(W):
            if mp[x, y]:
                raw_mask[dst_y * row_bytes + (x // 8)] |= (0x80 >> (x % 8))
    il[m_off : m_off + len(raw_mask)] = raw_mask
    print(f"Rebuilt ImageList1 ({len(il)} bytes, exact match={len(il)==len(orig_il_bytes)})")
    return bytes(il)


def build_archive_glyph_bmp():
    ic = icon_archive(30, (190, 200, 216))
    # Delphi TSpeedButton/TsBitBtn Glyph uses bottom-left pixel as transparent key!
    key = (255, 0, 255)
    canvas = Image.new("RGB", (30, 30), key)
    # Blend semi-transparent edges against button bg first, then keep only shape pixels
    bg = Image.new("RGB", (30, 30), C_BTN_N)
    bg.paste(ic, (0, 0), ic)
    a = ic.split()[3].load()
    bp = bg.load()
    cp = canvas.load()
    for y in range(30):
        for x in range(30):
            if a[x, y] > 32:
                cp[x, y] = bp[x, y]
    buf = io.BytesIO()
    canvas.save(buf, "BMP")
    return buf.getvalue()


# ------------------------------------------------------------
# 4. Binary DFM Prop Helpers (Delphi 7 exact encoding)
# ------------------------------------------------------------
def p_int(name, val):
    nb = name.encode("latin1")
    if -128 <= val <= 127:
        return bytes([len(nb)]) + nb + b"\x02" + struct.pack("<b", val)
    if -32768 <= val <= 32767:
        return bytes([len(nb)]) + nb + b"\x03" + struct.pack("<h", val)
    return bytes([len(nb)]) + nb + b"\x04" + struct.pack("<i", val)


def p_str(name, val):
    nb = name.encode("latin1")
    vb = val.encode("latin1")
    return bytes([len(nb)]) + nb + b"\x06" + bytes([len(vb)]) + vb


def p_ident(name, val):
    nb = name.encode("latin1")
    vb = val.encode("latin1")
    return bytes([len(nb)]) + nb + b"\x07" + bytes([len(vb)]) + vb


def p_bool(name, val):
    nb = name.encode("latin1")
    return bytes([len(nb)]) + nb + (b"\x09" if val else b"\x08")


def p_set(name, items):
    nb = name.encode("latin1")
    out = bytes([len(nb)]) + nb + b"\x0b"
    for it in items:
        ib = it.encode("latin1")
        out += bytes([len(ib)]) + ib
    return out + b"\x00"


def p_color(name, rgb):
    # Delphi TColor is BGR (0x00BBGGRR)
    r, g, b = rgb
    tcol = (b << 16) | (g << 8) | r
    return p_int(name, tcol)


def p_bin(name, raw):
    nb = name.encode("latin1")
    return bytes([len(nb)]) + nb + b"\x0a" + struct.pack("<I", len(raw)) + raw


def build_sbitbtn(name, left, top, width, height, caption, font_h, font_rgb, bold, tab_order, onclick, margin=None, spacing=16, align=None, image_index=None, glyph_bmp=None):
    out = b"\x00" + bytes([len("TsBitBtn")]) + b"TsBitBtn" + bytes([len(name)]) + name.encode("latin1")
    out += p_int("Left", left)
    out += p_int("Top", top)
    out += p_int("Width", width)
    out += p_int("Height", height)
    out += p_ident("Cursor", "crHandPoint")
    out += p_str("Caption", caption)
    out += p_ident("Font.Charset", "ANSI_CHARSET")
    out += p_color("Font.Color", font_rgb)
    out += p_int("Font.Height", font_h)
    out += p_str("Font.Name", "Segoe UI")
    out += p_set("Font.Style", ["fsBold"] if bold else [])
    out += p_bool("ParentFont", False)
    out += p_int("TabOrder", tab_order)
    out += p_ident("OnClick", onclick)
    if glyph_bmp is not None:
        out += p_bin("Glyph.Data", struct.pack("<I", len(glyph_bmp)) + glyph_bmp)
    if margin is not None:
        out += p_int("Margin", margin)
    out += p_int("Spacing", spacing)
    out += p_ident("OnMouseEnter", "SpeedButton1MouseEnter")
    out += p_set("AnimatEvents", ["aeMouseEnter", "aeMouseLeave", "aeMouseDown", "aeMouseUp", "aeGlobalDef"])
    if align is not None:
        out += p_ident("Alignment", align)
    out += p_bool("SkinData.CustomFont", True)
    out += p_str("SkinData.SkinSection", "BUTTON_HUGE")
    if image_index is not None:
        out += p_int("ImageIndex", image_index)
        out += p_ident("Images", "ImageList1")
    out += b"\x00"  # end props + no children (end object)
    return out


# ------------------------------------------------------------
# 5. Verify Caption Widths (zero clipping guaranteed!)
# ------------------------------------------------------------
def check_caption_fit():
    f20 = load_font(["segoeui.ttf"], 20)
    f19b = load_font(["segoeuib.ttf", "arialbd.ttf"], 19)
    f14 = load_font(["segoeui.ttf"], 14)
    tmp = ImageDraw.Draw(Image.new("RGB", (600, 100)))
    # Available text width inside 456px button: 456 - margin(24) - icon(48) - spacing(18) - right_pad(20) = 346px
    avail = 456 - 24 - 48 - 18 - 20
    for lbl, font in [
        ("Parametrage", f20),
        ("Clients", f20),
        ("Suivi Clients", f20),
        ("Suivi Chargement & Transferts", f20),
        ("FLEXY-ARSSELLI-STORM", f19b),
    ]:
        w = tmp.textbbox((0, 0), lbl, font=font)[2]
        print(f"Caption '{lbl}': {w}px / {avail}px avail {'OK' if w <= avail else 'TOO WIDE!'}")
    w_arch = tmp.textbbox((0, 0), "Archiver", font=f14)[2]
    print(f"Caption 'Archiver': {w_arch}px / {156 - 14 - 30 - 8 - 12}px avail")


# ------------------------------------------------------------
# 6. Strict Recursive DFM Validator
# ------------------------------------------------------------
def validate_dfm(raw):
    assert raw[:4] == b"TPF0"
    i = 4
    def u8():
        nonlocal i; v = raw[i]; i += 1; return v
    def sstr():
        nonlocal i; n = u8(); s = raw[i:i+n].decode("latin1", "replace"); i += n; return s
    def val():
        nonlocal i
        t = u8()
        if t == 1:
            while raw[i] != 0: val()
            i += 1
        elif t == 2: i += 1
        elif t == 3: i += 2
        elif t == 4: i += 4
        elif t == 5: i += 10
        elif t in (6, 7): n = u8(); i += n
        elif t in (8, 9): pass
        elif t == 10: n = struct.unpack_from("<I", raw, i)[0]; i += 4 + n
        elif t == 11:
            while True:
                n = u8()
                if n == 0: break
                i += n
        elif t == 12: n = struct.unpack_from("<I", raw, i)[0]; i += 4 + n
        elif t == 14:
            while raw[i] != 0:
                if raw[i] in (2, 3, 4): val()
                else:
                    if raw[i] == 1: i += 1
                    while raw[i] != 0: sstr(); val()
                    i += 1
            i += 1
        elif t == 18: n = struct.unpack_from("<I", raw, i)[0]; i += 4 + n * 2
        elif t == 20: n = struct.unpack_from("<I", raw, i)[0]; i += 4 + n
        else:
            raise ValueError(f"Unknown DFM value type {t} at {i-1:#x}")
    count = 0
    def obj():
        nonlocal i, count
        count += 1
        if raw[i] & 0xF0 == 0xF0: i += 1
        cls = sstr(); name = sstr()
        while raw[i] != 0:
            sstr(); val()
        i += 1
        while i < len(raw) and raw[i] != 0:
            obj()
        if i < len(raw): i += 1
        return cls, name
    root = obj()
    print(f"DFM validation OK! Root={root}, objects={count}, parsed={i}/{len(raw)} bytes")


# ------------------------------------------------------------
# 7. Assemble Complete New DFM & Update FLEXIUM.exe
# ------------------------------------------------------------
def patch_button_huge_section(skin_chunk):
    """Force BUTTON_HUGE to render our 24bpp 3-state bitmap directly (no gloss/gradient)."""
    pos = skin_chunk.find(b"SectionName\x06\x0bBUTTON_HUGE")
    assert pos != -1
    end = skin_chunk.find(b"\x00\x01\x0bSectionName", pos + 10)
    assert end != -1
    sec = bytearray(skin_chunk[pos:end])
    replacements = [
        (b"\x0cTransparency\x02d", b"\x0cTransparency\x02\x00"),
        (b"\x0fGradientPercent\x02d", b"\x0fGradientPercent\x02\x00"),
        (b"\x0cImagePercent\x02\x00", b"\x0cImagePercent\x02d"),
        (b"\x0fHotTransparency\x02d", b"\x0fHotTransparency\x02\x00"),
        (b"\x12HotGradientPercent\x02d", b"\x12HotGradientPercent\x02\x00"),
        (b"\x0fHotImagePercent\x02\x00", b"\x0fHotImagePercent\x02d"),
    ]
    for old, new in replacements:
        assert old in sec, f"Missing {old!r} in BUTTON_HUGE!"
        sec = sec.replace(old, new, 1)
    return skin_chunk[:pos] + bytes(sec) + skin_chunk[end:]


def main():
    check_caption_fit()
    generate_background()
    bh_bmp = generate_button_huge_bmp()
    arch_glyph = build_archive_glyph_bmp()

    with open(OUT_BG, "rb") as f:
        new_jpg = f.read()
    with open(SRC_DFM, "rb") as f:
        dfm = f.read()

    # Exact offsets verified from DFM parser:
    # Header + Form props: 0x0 .. 0x172
    # Label1: 0x172 .. 0x2bb
    # Image1: 0x2bb .. 0xeac6
    # Buttons (SpeedButton3,5,1,6,2) + MediaPlayer1 + SpeedButton7: 0xeac6 .. 0x1011b
    # Label2: 0x1011b .. 0x10284
    # ValueListEditor1 .. sSkinManager1 .. ImageList1 .. end: 0x10284 .. end
    assert dfm[0x172:0x17a] == b"\x00\x06TLabel", f"Bad Label1 offset: {dfm[0x172:0x180]!r}"
    assert dfm[0x2bb:0x2c3] == b"\x00\x06TImage", f"Bad Image1 offset: {dfm[0x2bb:0x2c8]!r}"
    assert dfm[0xeac6:0xead0] == b"\x00\x08TsBitBtn", f"Bad SpeedButton3 offset: {dfm[0xeac6:0xead8]!r}"
    assert dfm[0xff16:0xff24] == b"\x00\x0cTMediaPlayer", f"Bad MediaPlayer1 offset: {dfm[0xff16:0xff28]!r}"
    assert dfm[0xff7e:0xff88] == b"\x00\x08TsBitBtn", f"Bad SpeedButton7 offset: {dfm[0xff7e:0xff90]!r}"
    assert dfm[0x1011b:0x10128] == b"\x00\x0bTStaticText", f"Bad Label2 offset: {dfm[0x1011b:0x10130]!r}"
    assert dfm[0x10284:0x10296] == b"\x00\x10TValueListEditor", f"Bad ValueListEditor1 offset: {dfm[0x10284:0x10298]!r}"

    # 1. Clean Label1 (no copyright!)
    clean_label1 = (
        b"\x00\x06TLabel\x06Label1"
        + p_int("Left", 0) + p_int("Top", 0) + p_int("Width", 0) + p_int("Height", 0)
        + p_str("Caption", "") + p_bool("Visible", False) + p_bool("Transparent", True)
        + b"\x00"
    )

    # 2. Clean Image1 (exact 0,0,1087,558, AutoSize=False, Center=False, Stretch=True!)
    pic_inner = b"\x0aTJPEGImage" + struct.pack("<I", len(new_jpg)) + new_jpg
    new_image1 = (
        b"\x00\x06TImage\x06Image1"
        + p_int("Left", 0) + p_int("Top", 0) + p_int("Width", 1087) + p_int("Height", 558)
        + p_ident("Align", "alClient")
        + p_bool("AutoSize", False)
        + p_bool("Center", False)
        + p_bool("IncrementalDisplay", True)
        + p_bin("Picture.Data", pic_inner)
        + p_bool("Stretch", True)
        + b"\x00"
    )

    # 3. Clean redesigned TsBitBtn buttons (exact uniform 4px grid, modern Segoe UI, rounded BUTTON_HUGE skin!)
    btn_x, btn_w, btn_h = 40, 456, 64
    media_player = dfm[0xff16:0xff7e]
    new_buttons = (
        build_sbitbtn("SpeedButton3", 340, 35, 156, 38, "Archiver", -14, (199, 208, 222), False, 1, "SpeedButton3Click",
                      margin=14, spacing=8, align="taLeftJustify", glyph_bmp=arch_glyph)
        + build_sbitbtn("SpeedButton5", btn_x, 180, btn_w, btn_h, "Clients", -20, C_TXT_1, False, 2, "SpeedButton5Click",
                        margin=24, spacing=18, align="taLeftJustify", image_index=1)
        + build_sbitbtn("SpeedButton1", btn_x, 104, btn_w, btn_h, "Parametrage", -20, C_TXT_1, False, 3, "SpeedButton1Click",
                        margin=24, spacing=18, align="taLeftJustify", image_index=0)
        + build_sbitbtn("SpeedButton6", btn_x, 332, btn_w, btn_h, "Suivi Chargement && Transferts", -18, C_TXT_1, False, 4, "SpeedButton6Click",
                        margin=24, spacing=18, align="taLeftJustify", image_index=3)
        + build_sbitbtn("SpeedButton2", btn_x, 408, btn_w, btn_h, "FLEXY-ARSSELLI-STORM", -19, C_ACCENT_TXT, True, 0, "SpeedButton2Click",
                        margin=24, spacing=18, align="taLeftJustify", image_index=4)
        + media_player
        + build_sbitbtn("SpeedButton7", btn_x, 256, btn_w, btn_h, "Suivi Clients", -20, C_TXT_1, False, 5, "SpeedButton7Click",
                        margin=24, spacing=18, align="taLeftJustify", image_index=2)
    )

    # 4. Clean Label2 (no copyright!)
    clean_label2 = (
        b"\x00\x0bTStaticText\x06Label2"
        + p_int("Left", 0) + p_int("Top", 0) + p_int("Width", 0) + p_int("Height", 0)
        + p_str("Caption", "") + p_bool("Visible", False)
        + b"\x00"
    )

    # 5. Rest of DFM from ValueListEditor1 onward:
    #    - Replace BUTTON_HUGE BMP (exact same size 165,942 bytes!)
    #    - Update BUTTON_HUGE section props to use ImagePercent=100, GradientPercent=0, Transparency=0
    #    - Replace ImageList1 icons 0..4 with crisp monochrome line icons (exact same size 114,214 bytes!)
    rest = bytearray(dfm[0x10284:])

    bh_rel = 0x1cc34 - 0x10284
    assert rest[bh_rel:bh_rel + 2] == b"BM"
    rest[bh_rel : bh_rel + 165942] = bh_bmp

    il_rel = 0xa71ab - 0x10284
    il_len = struct.unpack_from("<I", rest, il_rel - 4)[0]
    assert il_len == 114214
    rest[il_rel : il_rel + il_len] = build_imagelist_blob(bytes(rest[il_rel : il_rel + il_len]))

    # Also fix BUTTON_HUGE 9-slice border margins from 32 -> 12 so compact buttons (e.g. Archiver Height=38) keep all 4 rounded borders!
    tail_old = b"BUTTONHUGE24.BMP\x0cPropertyName\x06\x0bBORDERSMASK\x04Left\x02\x00\x03Top\x02\x00\x05Right\x03 \x01\x06Bottom\x03\xc0\x00\nImageCount\x02\x03\x08MaskType\x02\x01\x0bBorderWidth\x02\x00\x0bStretchMode\x02\x00\x07ImgType\x07\x0bitisaBorder\x02WL\x02 \x02WR\x02 \x02WT\x02 \x02WB\x02 "
    tail_new = b"BUTTONHUGE24.BMP\x0cPropertyName\x06\x0bBORDERSMASK\x04Left\x02\x00\x03Top\x02\x00\x05Right\x03 \x01\x06Bottom\x03\xc0\x00\nImageCount\x02\x03\x08MaskType\x02\x01\x0bBorderWidth\x02\x00\x0bStretchMode\x02\x00\x07ImgType\x07\x0bitisaBorder\x02WL\x02\x0c\x02WR\x02\x0c\x02WT\x02\x0c\x02WB\x02\x0c"
    assert tail_old in rest, "BUTTON_HUGE MaskData WL/WR/WT/WB block not found!"
    rest = rest.replace(tail_old, tail_new, 1)

    rest_bytes = patch_button_huge_section(bytes(rest))

    # Assemble Form_SOURCE DFM
    new_dfm = dfm[:0x172] + clean_label1 + new_image1 + new_buttons + clean_label2 + rest_bytes
    validate_dfm(new_dfm)

    with open(OUT_DFM, "wb") as f:
        f.write(new_dfm)
    print(f"Saved new DFM: {OUT_DFM} ({len(new_dfm)} bytes)")

    # Apply resource directly into FLEXIUM.exe
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    BeginUpdateResourceW = kernel32.BeginUpdateResourceW
    BeginUpdateResourceW.argtypes = [ctypes.c_wchar_p, ctypes.c_bool]
    BeginUpdateResourceW.restype = ctypes.c_void_p
    UpdateResourceW = kernel32.UpdateResourceW
    UpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_ushort, ctypes.c_void_p, ctypes.c_uint]
    UpdateResourceW.restype = ctypes.c_bool
    EndUpdateResourceW = kernel32.EndUpdateResourceW
    EndUpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    EndUpdateResourceW.restype = ctypes.c_bool

    hUpd = BeginUpdateResourceW(EXE_PATH, False)
    if not hUpd:
        raise RuntimeError(f"BeginUpdateResourceW failed: {ctypes.get_last_error()}")
    if not UpdateResourceW(hUpd, ctypes.c_void_p(10), "TFORM_SOURCE", 0, new_dfm, len(new_dfm)):
        err = ctypes.get_last_error()
        EndUpdateResourceW(hUpd, True)
        raise RuntimeError(f"UpdateResourceW failed: {err}")
    if not EndUpdateResourceW(hUpd, False):
        raise RuntimeError(f"EndUpdateResourceW failed: {ctypes.get_last_error()}")
    print(f"Successfully updated TFORM_SOURCE in {EXE_PATH}!")


if __name__ == "__main__":
    main()

