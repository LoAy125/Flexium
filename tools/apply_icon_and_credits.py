import ctypes
import io
import os
import re
import struct
from PIL import Image, ImageDraw

BASE_DIR = r"c:\Users\loay\Desktop\flexium"
EXE_PATH = os.path.join(BASE_DIR, "flexium install det", "FLEXIUM.exe")
OUT_ICO = os.path.join(BASE_DIR, "flexium_icon.ico")
OUT_PREV = os.path.join(BASE_DIR, "tools", "icon_preview.png")

# Also load helpers from existing scripts
import sys
sys.path.insert(0, os.path.join(BASE_DIR, "tools"))


def render_icon_master(sz=1024):
    """Crisp White + Deep/Signal Emerald squircle icon matching the FleXium brand mark."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))

    # Full rounded squircle pad: tiny margin so anti-aliased edge never clips
    pad = int(sz * 0.04)
    rad = int(sz * 0.225)
    box = [pad, pad, sz - pad - 1, sz - pad - 1]

    # Single-hue subtle emerald gradient (top #10B981 -> bottom #047857) — zero neon/rainbow
    grad = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    y0, y1 = box[1], box[3]
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, (y1 - y0))
        r = int(16 + (4 - 16) * t)     # 0x10 -> 0x04
        g = int(185 + (120 - 185) * t) # 0xB9 -> 0x78
        b = int(129 + (87 - 129) * t)  # 0x81 -> 0x57
        gd.line([(0, y), (sz, y)], fill=(r, g, b, 255))

    mask = Image.new("L", (sz, sz), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(box, radius=rad, fill=255)

    im.paste(grad, (0, 0), mask)

    # Subtle 1px-equivalent top/inner rim for machined material weight (no glossy blob)
    rim = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rim)
    rim_w = max(2, int(sz * 0.012))
    rd.rounded_rectangle(
        [box[0] + rim_w // 2, box[1] + rim_w // 2, box[2] - rim_w // 2, box[3] - rim_w // 2],
        radius=rad - rim_w // 2,
        outline=(255, 255, 255, 48),
        width=rim_w,
    )
    im = Image.alpha_composite(im, rim)

    # Pure Crisp White Geometric Mark: 3 Ascending Rounded Signal Bars (iconic FleXium mark!)
    d = ImageDraw.Draw(im)
    # Optical centering inside the squircle
    bar_w = int(sz * 0.135)
    gap = int(sz * 0.072)
    total_w = bar_w * 3 + gap * 2
    x_start = (sz - total_w) // 2
    baseline = int(sz * 0.745)

    heights = [int(sz * 0.23), int(sz * 0.37), int(sz * 0.51)]
    alphas = [205, 232, 255]  # subtle stepped pure white opacity for refined depth
    br = int(bar_w * 0.32)

    mark_layer = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    mld = ImageDraw.Draw(mark_layer)
    for i, (bh, al) in enumerate(zip(heights, alphas)):
        x0 = x_start + i * (bar_w + gap)
        x1 = x0 + bar_w
        y0_b = baseline - bh
        mld.rounded_rectangle([x0, y0_b, x1, baseline], radius=br, fill=(255, 255, 255, al))

    # Crisp subtle shadow under white bars (grounded, neutral dark emerald @ 18% alpha)
    sh = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    off_y = int(sz * 0.018)
    for i, bh in enumerate(heights):
        x0 = x_start + i * (bar_w + gap)
        x1 = x0 + bar_w
        y0_b = baseline - bh
        sd.rounded_rectangle([x0, y0_b + off_y, x1, baseline + off_y], radius=br, fill=(2, 44, 34, 46))

    im = Image.alpha_composite(im, sh)
    im = Image.alpha_composite(im, mark_layer)
    return im


def make_dib_icon_bytes(rgba_img):
    """Encode an RGBA square image as a classic 32bpp Win32 RT_ICON DIB + 1bpp AND mask."""
    w, h = rgba_img.size
    # BITMAPINFOHEADER (40 bytes): height is 2*h (XOR + AND)
    hdr = struct.pack("<IIIHHIIIIII", 40, w, h * 2, 1, 32, 0, w * h * 4, 0, 0, 0, 0)
    # Bottom-up BGRA pixels
    px = rgba_img.load()
    xor_buf = bytearray(w * h * 4)
    for y in range(h):
        dst_y = h - 1 - y
        for x in range(w):
            r, g, b, a = px[x, y]
            pos = (dst_y * w + x) * 4
            xor_buf[pos] = b
            xor_buf[pos + 1] = g
            xor_buf[pos + 2] = r
            xor_buf[pos + 3] = a
    # Bottom-up 1bpp AND mask (padded to 4-byte rows)
    row_b = ((w + 31) // 32) * 4
    and_buf = bytearray(row_b * h)
    for y in range(h):
        dst_y = h - 1 - y
        for x in range(w):
            if px[x, y][3] < 16:
                and_buf[dst_y * row_b + (x // 8)] |= (0x80 >> (x % 8))
    return hdr + bytes(xor_buf) + bytes(and_buf)


def build_icons():
    master = render_icon_master(1024)

    # Preview strip on dark + light backdrop so we verify both taskbars!
    prev = Image.new("RGB", (620, 300), (245, 247, 250))
    pd = ImageDraw.Draw(prev)
    pd.rectangle([310, 0, 620, 300], fill=(15, 19, 26))

    s256 = master.resize((256, 256), Image.Resampling.LANCZOS)
    s64 = master.resize((64, 64), Image.Resampling.LANCZOS)
    s48 = master.resize((48, 48), Image.Resampling.LANCZOS)
    s32 = master.resize((32, 32), Image.Resampling.LANCZOS)
    s16 = master.resize((16, 16), Image.Resampling.LANCZOS)

    prev.paste(s256, (27, 22), s256)
    prev.paste(s64, (335, 36), s64)
    prev.paste(s48, (420, 44), s48)
    prev.paste(s32, (488, 52), s32)
    prev.paste(s16, (540, 60), s16)
    # Also show 128 on dark side
    s128 = master.resize((128, 128), Image.Resampling.LANCZOS)
    prev.paste(s128, (396, 130), s128)
    prev.save(OUT_PREV)
    print(f"Saved icon preview: {OUT_PREV}")

    # Save standalone multi-size .ICO (for Desktop shortcut / Setup Wizard!)
    s256.save(OUT_ICO, format="ICO", sizes=[(256, 256), (64, 64), (48, 48), (32, 32), (16, 16)])
    print(f"Saved standalone ICO: {OUT_ICO} ({os.path.getsize(OUT_ICO)} bytes)")

    # Build RT_ICON entries matching MAINICON IDs 1, 2, 3, 4:
    png_buf = io.BytesIO()
    s256.save(png_buf, "PNG", optimize=True)
    png256 = png_buf.getvalue()

    entries = [
        (1, 0, 0, 32, png256),                     # 256x256 PNG (Windows Vista/7/10/11 standard)
        (2, 48, 48, 32, make_dib_icon_bytes(s48)), # 48x48 32bpp DIB
        (3, 32, 32, 32, make_dib_icon_bytes(s32)), # 32x32 32bpp DIB
        (4, 16, 16, 32, make_dib_icon_bytes(s16)), # 16x16 32bpp DIB
    ]

    # Build GRPICONDIR structure for MAINICON
    grp = bytearray(struct.pack("<HHH", 0, 1, len(entries)))
    for nid, w, h, bpp, data in entries:
        grp += struct.pack("<BBBBHHIH", w, h, 0, 0, 1, bpp, len(data), nid)
    return entries, bytes(grp)


def replace_old_copyright_in_exe():
    """Replace the final remaining old copyright string in-place (EXACT same byte length!)."""
    with open(EXE_PATH, "r+b") as f:
        data = f.read()
        old = b"    Tel: 05 60 27 11 62           Email: djnaoufel@yahoo.fr"
        idx = data.find(old)
        if idx == -1:
            print("Old copyright string already removed or not found.")
            return
        new = b"    Dev: LoaY Dev      Email: lloay8945@gmail.com          "
        assert len(new) == len(old), f"Len mismatch: {len(new)} vs {len(old)}"
        f.seek(idx)
        f.write(new)
        print(f"Replaced old copyright @ {hex(idx)} -> {new.decode().strip()!r}")

    # Double-check zero remaining hits for old author
    with open(EXE_PATH, "rb") as f:
        chk = f.read()
    for pat in [b"Naoufel", b"djnaoufel", b"05 60 27 11 62", b"Djeha"]:
        hits = re.findall(pat, chk, re.IGNORECASE)
        print(f"  Verify '{pat.decode()}' remaining: {len(hits)}")


def update_ui_credits():
    """Add clean, subtle 'LoaY Dev · lloay8945@gmail.com' to BOTH Form_SOURCE and Form_splash!"""
    # 1. Main Console (source_bg_v2.jpg -> TFORM_SOURCE)
    src_script = os.path.join(BASE_DIR, "tools", "redesign_source_ui.py")
    with open(src_script, "r", encoding="utf-8") as f:
        code = f.read()
    if "LoaY Dev" not in code:
        code = code.replace(
            'd.text((rx, 509 * S), "Accès direct · Serveur local", font=f_foot, fill=C_TXT_3)',
            'd.text((rx, 509 * S), "LoaY Dev  ·  lloay8945@gmail.com", font=f_foot, fill=C_TXT_2)'
        )
        with open(src_script, "w", encoding="utf-8") as f:
            f.write(code)
    import redesign_source_ui
    redesign_source_ui.main()

    # 2. Splash Screen (splash_bg_v2.jpg -> TFORM_SPLASH, WITHOUT re-patching code cave!)
    sp_script = os.path.join(BASE_DIR, "tools", "redesign_splash.py")
    with open(sp_script, "r", encoding="utf-8") as f:
        scode = f.read()
    if "LoaY Dev" not in scode:
        scode = scode.replace(
            'im = im.resize((W, H), Image.Resampling.LANCZOS)',
            'f_cred = load_font(["segoeui.ttf", "arial.ttf"], 11 * S)\n'
            '    d.text((40 * S, 258 * S), "LoaY Dev  ·  lloay8945@gmail.com", font=f_cred, fill=W_TXT_3)\n\n'
            '    im = im.resize((W, H), Image.Resampling.LANCZOS)'
        )
        with open(sp_script, "w", encoding="utf-8") as f:
            f.write(scode)
    import redesign_splash
    redesign_splash.generate_splash_bg()
    new_sp_dfm = redesign_splash.build_splash_dfm()
    return new_sp_dfm


def apply_resources(icon_entries, mainicon_grp, new_sp_dfm):
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.BeginUpdateResourceW.argtypes = [ctypes.c_wchar_p, ctypes.c_bool]
    k32.BeginUpdateResourceW.restype = ctypes.c_void_p
    k32.UpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_ushort, ctypes.c_void_p, ctypes.c_uint]
    k32.UpdateResourceW.restype = ctypes.c_bool
    k32.EndUpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    k32.EndUpdateResourceW.restype = ctypes.c_bool

    hUpd = k32.BeginUpdateResourceW(EXE_PATH, False)
    if not hUpd:
        raise RuntimeError(f"BeginUpdateResourceW failed: {ctypes.get_last_error()}")

    # Update TFORM_SPLASH
    ok = k32.UpdateResourceW(hUpd, ctypes.c_void_p(10), ctypes.c_wchar_p("TFORM_SPLASH"), 0, new_sp_dfm, len(new_sp_dfm))
    if not ok:
        k32.EndUpdateResourceW(hUpd, True)
        raise RuntimeError(f"Update TFORM_SPLASH failed: {ctypes.get_last_error()}")

    # Update RT_ICON (3) IDs 1..4 — exact original language ID 1036 (French)!
    for nid, w, h, bpp, data in icon_entries:
        ok = k32.UpdateResourceW(hUpd, ctypes.c_void_p(3), ctypes.c_void_p(nid), 1036, data, len(data))
        if not ok:
            k32.EndUpdateResourceW(hUpd, True)
            raise RuntimeError(f"Update RT_ICON {nid} failed: {ctypes.get_last_error()}")

    # Update RT_GROUP_ICON (14) MAINICON — exact original language ID 1036!
    ok = k32.UpdateResourceW(hUpd, ctypes.c_void_p(14), ctypes.c_wchar_p("MAINICON"), 1036, mainicon_grp, len(mainicon_grp))
    if not ok:
        k32.EndUpdateResourceW(hUpd, True)
        raise RuntimeError(f"Update MAINICON failed: {ctypes.get_last_error()}")

    if not k32.EndUpdateResourceW(hUpd, False):
        raise RuntimeError(f"EndUpdateResourceW failed: {ctypes.get_last_error()}")
    print("Successfully updated MAINICON + RT_ICON(1..4) + TFORM_SPLASH in FLEXIUM.exe!")


def main():
    icon_entries, mainicon_grp = build_icons()
    new_sp_dfm = update_ui_credits()
    apply_resources(icon_entries, mainicon_grp, new_sp_dfm)
    replace_old_copyright_in_exe()


if __name__ == "__main__":
    main()
