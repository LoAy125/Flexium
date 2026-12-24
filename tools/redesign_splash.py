import ctypes
import os
import shutil
import struct
from capstone import Cs, CS_ARCH_X86, CS_MODE_32
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = r"c:\Users\loay\Desktop\flexium"
EXE_PATH = os.path.join(BASE_DIR, "flexium install det", "FLEXIUM.exe")
BACKUP_EXE = os.path.join(BASE_DIR, "tools", "FLEXIUM_pre_splash.exe")
SRC_DFM = os.path.join(BASE_DIR, "tools", "form_splash.dfm")
OUT_DFM = os.path.join(BASE_DIR, "tools", "form_splash_v2.dfm")
OUT_BG = os.path.join(BASE_DIR, "tools", "splash_bg_v2.jpg")

# White / Swiss Minimalist Palette (matching FleXium brand mark!)
W_BG = (255, 255, 255)        # #FFFFFF pure white
W_BORDER = (216, 224, 232)    # #D8E0E8 crisp light slate border
W_TRACK = (238, 242, 246)     # #EEF2F6 progress track
W_DIV = (241, 245, 249)       # #F1F5F9 soft divider
W_ARC = (236, 242, 248)       # #ECF2F8 whisper-quiet hairline arc
W_TXT_1 = (15, 23, 42)        # #0F172A deep ink
W_TXT_2 = (100, 116, 139)     # #64748B cool slate secondary
W_TXT_3 = (148, 163, 184)     # #94A3B8 muted slate
W_BAR_1 = (203, 213, 225)     # #CBD5E1 signal bar 1
W_BAR_2 = (100, 116, 139)     # #64748B signal bar 2
W_EMERALD = (16, 185, 129)    # #10B981 brand accent
W_AMBER = (229, 169, 60)      # #E5A93C Djezzy
W_CRIMSON = (217, 95, 95)     # #D95F5F Ooredoo


def load_font(names, size):
    for nm in names:
        try:
            return ImageFont.truetype(nm, size)
        except Exception:
            pass
    return ImageFont.load_default()


# ------------------------------------------------------------
# 1. Generate Crisp Pure White Splash Background (536 x 282 @ 1:1)
# ------------------------------------------------------------
def generate_splash_bg():
    W, H = 536, 282
    S = 3  # 3x supersampling for ultra-sharp curves and text
    im = Image.new("RGB", (W * S, H * S), W_BG)
    d = ImageDraw.Draw(im)

    # Whisper-quiet architectural concentric arcs on the far right (minimalist, non-slop)
    cx, cy = 480 * S, 96 * S
    for rad in (64, 108, 152):
        r = rad * S
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=W_ARC, width=S)

    # Subtle dot accent along right margin for the 3 DZ operators (quiet, editorial)
    for idx, (col, dy) in enumerate([(W_EMERALD, 62), (W_AMBER, 84), (W_CRIMSON, 106)]):
        dx = 486 * S
        y = dy * S
        d.ellipse([dx - 3 * S, y - 3 * S, dx + 3 * S, y + 3 * S], fill=col)

    # Tiny subtle top-left brand accent hairline (3px emerald strip, calm Swiss touch)
    d.rectangle([0, 0, W * S, 3 * S], fill=W_EMERALD)

    # Flat geometric FleXium signal mark (3 ascending rounded bars — matches main console!)
    mx, my = 40 * S, 64 * S
    bw, bg = 7 * S, 5 * S
    d.rounded_rectangle([mx, my + 20 * S, mx + bw, my + 38 * S], radius=2 * S, fill=W_BAR_1)
    d.rounded_rectangle([mx + bw + bg, my + 10 * S, mx + 2 * bw + bg, my + 38 * S], radius=2 * S, fill=W_BAR_2)
    d.rounded_rectangle([mx + 2 * (bw + bg), my, mx + 3 * bw + 2 * bg, my + 38 * S], radius=2 * S, fill=W_EMERALD)

    f_logo = load_font(["seguisb.ttf", "segoeuib.ttf", "arialbd.ttf"], 42 * S)
    f_sub = load_font(["segoeui.ttf", "arial.ttf"], 13 * S)

    # Crisp dark ink wordmark (ZERO glow, ZERO mirror reflection, ZERO gradient)
    d.text((86 * S, 53 * S), "FleXium", font=f_logo, fill=W_TXT_1)
    d.text((40 * S, 118 * S), "Serveur de recharge · Version Détail", font=f_sub, fill=W_TXT_2)

    # Subtle status badge (clean light border, neutral)
    d.rounded_rectangle([40 * S, 148 * S, 178 * S, 172 * S], radius=5 * S, fill=(248, 250, 252), outline=(226, 232, 240), width=S)
    d.ellipse([50 * S, 157 * S, 56 * S, 163 * S], fill=W_EMERALD)
    d.text((64 * S, 152 * S), "Démarrage local", font=load_font(["segoeui.ttf", "arial.ttf"], 12 * S), fill=W_TXT_2)

    # Soft divider above loading zone
    d.line([(40 * S, 194 * S), (496 * S, 194 * S)], fill=W_DIV, width=S)

    # Rounded background track for the animated loading bar (matches Win32 thread coords: x=40..496, y=212..217)
    d.rounded_rectangle([40 * S, 212 * S, 496 * S, 217 * S], radius=3 * S, fill=W_TRACK)

    f_cred = load_font(["segoeui.ttf", "arial.ttf"], 11 * S)
    d.text((40 * S, 258 * S), "LoaY Dev  ·  lloay8945@gmail.com", font=f_cred, fill=W_TXT_3)

    im = im.resize((W, H), Image.Resampling.LANCZOS)
    im.save(OUT_BG, "JPEG", quality=98, subsampling=0)
    print(f"Generated white splash BG: {OUT_BG} ({im.size}, {os.path.getsize(OUT_BG)} bytes)")


# ------------------------------------------------------------
# 2. DFM Binary Prop Helpers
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
    r, g, b = rgb
    return p_int(name, (b << 16) | (g << 8) | r)


def p_bin(name, raw):
    nb = name.encode("latin1")
    return bytes([len(nb)]) + nb + b"\x0a" + struct.pack("<I", len(raw)) + raw


def build_splash_dfm():
    with open(SRC_DFM, "rb") as f:
        dfm = f.read()
    with open(OUT_BG, "rb") as f:
        jpg = f.read()

    # Exact verified offsets in form_splash.dfm:
    # Header + Form_splash props: 0x0 .. 0x173
    # Image2: 0x173 .. 0x10621
    # Label3: 0x10621 .. 0x10724
    # Label_progress: 0x10724 .. 0x107f2
    # ValueListEditor1 + ADOConnection1 + end: 0x107f2 .. end
    assert dfm[0x172:0x17a] == b"\x00\x06TImage", f"Bad Image2: {dfm[0x172:0x180]!r}"
    assert dfm[0x10620:0x10628] == b"\x00\x06TLabel", f"Bad Label3: {dfm[0x10620:0x10630]!r}"
    assert dfm[0x10723:0x1072b] == b"\x00\x06TLabel", f"Bad Label_progress: {dfm[0x10723:0x10735]!r}"
    assert dfm[0x107f1:0x10803] == b"\x00\x10TValueListEditor", f"Bad ValueListEditor1: {dfm[0x107f1:0x10808]!r}"

    # Rebuild Form_splash header (solid white, AlphaBlendValue=255, crisp #D8E0E8 1px border instead of lime green!)
    hdr = (
        b"TPF0\x0cTForm_splash\x0bForm_splash"
        + p_int("Left", 733)
        + p_int("Top", 104)
        + p_bool("AlphaBlend", False)
        + p_int("AlphaBlendValue", 255)
        + p_ident("BorderStyle", "bsNone")
        + p_int("BorderWidth", 1)
        + p_str("Caption", "FleXium")
        + p_int("ClientHeight", 282)
        + p_int("ClientWidth", 536)
        + p_color("Color", W_BORDER)
        + p_ident("Font.Charset", "DEFAULT_CHARSET")
        + p_ident("Font.Color", "clWindowText")
        + p_int("Font.Height", -11)
        + p_str("Font.Name", "Segoe UI")
        + p_set("Font.Style", [])
        + p_bool("OldCreateOrder", False)
        + p_ident("Position", "poScreenCenter")
        + p_ident("OnCreate", "FormCreate")
        + p_ident("OnShow", "FormShow")
        + p_int("PixelsPerInch", 96)
        + p_int("TextHeight", 13)
    )

    pic_inner = b"\x0aTJPEGImage" + struct.pack("<I", len(jpg)) + jpg
    image2 = (
        b"\x00\x06TImage\x06Image2"
        + p_int("Left", 0) + p_int("Top", 0) + p_int("Width", 536) + p_int("Height", 282)
        + p_ident("Align", "alClient")
        + p_bool("AutoSize", False)
        + p_bool("Center", False)
        + p_bool("IncrementalDisplay", True)
        + p_bin("Picture.Data", pic_inner)
        + p_bool("Stretch", True)
        + p_bool("Transparent", False)
        + b"\x00"
    )

    label3 = (
        b"\x00\x06TLabel\x06Label3"
        + p_int("Left", 40) + p_int("Top", 232) + p_int("Width", 260) + p_int("Height", 17)
        + p_str("Caption", "Chargement en cours...")
        + p_color("Color", W_BG)
        + p_ident("Font.Charset", "ANSI_CHARSET")
        + p_color("Font.Color", (71, 85, 105))  # #475569 crisp slate
        + p_int("Font.Height", -12)
        + p_str("Font.Name", "Segoe UI")
        + p_set("Font.Style", [])
        + p_bool("ParentColor", False)
        + p_bool("ParentFont", False)
        + p_bool("Transparent", True)
        + b"\x00"
    )

    label_progress = (
        b"\x00\x06TLabel\x0eLabel_progress"
        + p_int("Left", 280) + p_int("Top", 232) + p_int("Width", 216) + p_int("Height", 17)
        + p_ident("Alignment", "taRightJustify")
        + p_bool("AutoSize", False)
        + p_str("Caption", "Initialisation")
        + p_ident("Font.Charset", "ANSI_CHARSET")
        + p_color("Font.Color", W_TXT_3)  # #94A3B8 readable muted slate
        + p_int("Font.Height", -12)
        + p_str("Font.Name", "Segoe UI")
        + p_set("Font.Style", [])
        + p_bool("ParentFont", False)
        + p_bool("Transparent", True)
        + b"\x00"
    )

    # Note: hdr ends without trailing \x00 for props because image2 starts with \x00 (end form props!)
    new_dfm = hdr + image2 + label3 + label_progress + dfm[0x107f1:]

    with open(OUT_DFM, "wb") as f:
        f.write(new_dfm)
    print(f"Built splash DFM: {OUT_DFM} ({len(new_dfm)} bytes)")
    return new_dfm


# ------------------------------------------------------------
# 3. Assemble Clean 60 FPS Win32 Animated Loading Bar in CODE Cave
#    Cave: VA 0x7b66c0..0x7b6800 (320 zero bytes)
#    Hook: VA 0x7b5f36 (5 bytes: mov eax, [0x7c38d8] -> jmp Launcher)
# ------------------------------------------------------------
def va_to_off(va):
    # CODE section: VA=0x401000, RawOff=0x400
    return (va - 0x401000) + 0x400


def emit_rel32(op, from_va, target_va, size):
    return op + struct.pack("<i", target_va - (from_va + size))


def build_anim_shellcode():
    # IAT addresses verified by check_iat_cave.py:
    IAT_CreateSolidBrush = 0x7ca730
    IAT_DeleteObject     = 0x7ca724
    IAT_FillRect         = 0x7caa08
    IAT_GetDC            = 0x7ca9cc
    IAT_ReleaseDC        = 0x7ca864
    IAT_IsWindow         = 0x7ca8d8
    IAT_IsWindowVisible  = 0x7ca8d0
    IAT_Sleep            = 0x7caaec
    IAT_CreateThread     = 0x7ca584
    IAT_CloseHandle      = 0x7ca5ac
    IAT_FindWindowA      = 0x7caa04

    CAVE_START  = 0x7b66bd
    CAVE_END    = 0x7b6800  # 323 bytes total available!

    buf = bytearray()
    labels = {}
    fixups = []  # (offset, kind, target_label)

    def cur(): return CAVE_START + len(buf)
    def label(nm): labels[nm] = cur()
    def call_iat(addr): buf.extend(b"\xff\x15" + struct.pack("<I", addr))

    # --- Compact DrawRect helper (eax=l, ecx=r, edx=brush) ---
    # Expects: ebp frame has RECT at [ebp-16], esi = hdc
    label("draw_bar")
    buf += b"\x83\xf8\x28\x7d\x03\x6a\x28\x58"                      # if l < 40: l = 40
    buf += b"\x81\xf9\xf0\x01\x00\x00\x7e\x05\xb9\xf0\x01\x00\x00"  # if r > 496: r = 496
    buf += b"\x3b\xc8\x7e\x0c"                                      # if r <= l: return
    buf_body = b"\x89\x45\xf0\x89\x4d\xf8\x52\x8d\x45\xf0\x50\x56\xff\x15" + struct.pack("<I", IAT_FillRect)
    buf[-1] = len(buf_body)
    buf += buf_body
    buf += b"\xc3"

    # --- AnimProc(HWND hwnd) ---
    label("anim")
    buf += b"\x55\x8b\xec\x83\xec\x1c\x53\x56\x57"                  # frame 28B + save ebx,esi,edi
    buf += b"\x8b\x7d\x08"                                          # edi = hwnd
    buf += b"\xb8\xd4\x00\x00\x00\x89\x45\xf4\x04\x05\x89\x45\xfc"  # rc.top = 212, rc.bottom = 217 (13B)
    # 3 brushes: [ebp-20]=#EEF2F6, [ebp-24]=#A7F3D0, [ebp-28]=#10B981
    buf += b"\x68" + struct.pack("<I", 0x00F6F2EE); call_iat(IAT_CreateSolidBrush); buf += b"\x89\x45\xec"
    buf += b"\x68" + struct.pack("<I", 0x00D0F3A7); call_iat(IAT_CreateSolidBrush); buf += b"\x89\x45\xe8"
    buf += b"\x68" + struct.pack("<I", 0x0081B910); call_iat(IAT_CreateSolidBrush); buf += b"\x89\x45\xe4"
    buf += b"\x33\xdb"                                              # ebx = pos = 0

    label("loop")
    # IsWindowVisible returns FALSE for both hidden and destroyed HWNDs!
    buf += b"\x57"; call_iat(IAT_IsWindowVisible); buf += b"\x85\xc0"; fixups.append((len(buf), "rel8", "done")); buf += b"\x74\x00"
    buf += b"\x57"; call_iat(IAT_GetDC); buf += b"\x85\xc0"; fixups.append((len(buf), "rel8", "done")); buf += b"\x74\x00"
    buf += b"\x8b\xf0"                                              # esi = hdc

    # 1) Track [40, 496]
    buf += b"\x6a\x28\x58\xb9\xf0\x01\x00\x00\x8b\x55\xec"
    fixups.append((len(buf), "rel32", "draw_bar")); buf += b"\xe8\x00\x00\x00\x00"
    # 2) Soft mint trail [pos-130, pos+40]
    buf += b"\x8d\x83" + struct.pack("<i", -130)
    buf += b"\x8d\x4b\x28\x8b\x55\xe8"
    fixups.append((len(buf), "rel32", "draw_bar")); buf += b"\xe8\x00\x00\x00\x00"
    # 3) Crisp emerald core [pos-60, pos+40]
    buf += b"\x8d\x43\xc4\x8d\x4b\x28\x8b\x55\xe4"
    fixups.append((len(buf), "rel32", "draw_bar")); buf += b"\xe8\x00\x00\x00\x00"

    buf += b"\x56\x57"; call_iat(IAT_ReleaseDC)
    # pos += 8; wrap at 660
    buf += b"\x83\xc3\x08\x81\xfb\x94\x02\x00\x00\x76\x02\x33\xdb"
    buf += b"\x6a\x10"; call_iat(IAT_Sleep)
    fixups.append((len(buf), "rel8", "loop")); buf += b"\xeb\x00"

    label("done")
    for disp in (-20, -24, -28):
        buf += bytes([0xff, 0x75, disp & 0xff]); call_iat(IAT_DeleteObject)
    buf += b"\x5f\x5e\x5b\x8b\xe5\x5d\xc2\x04\x00"

    # --- Launcher @ "launch" ---
    label("launch")
    str_fixup_off = len(buf) + 3
    buf += b"\x6a\x00\x68\x00\x00\x00\x00"
    call_iat(IAT_FindWindowA)
    buf += b"\x85\xc0"
    jz1 = len(buf); buf += b"\x74\x00"
    buf += b"\x6a\x00\x6a\x00\x50"
    buf += b"\x68" + struct.pack("<I", labels["anim"])
    buf += b"\x6a\x00\x6a\x00"
    call_iat(IAT_CreateThread)
    buf += b"\x85\xc0"
    jz2 = len(buf); buf += b"\x74\x00"
    buf += b"\x50"; call_iat(IAT_CloseHandle)
    skip_pos = len(buf)
    buf[jz1 + 1] = skip_pos - (jz1 + 2)
    buf[jz2 + 1] = skip_pos - (jz2 + 2)
    buf += b"\xa1" + struct.pack("<I", 0x7c38d8)
    buf += emit_rel32(b"\xe9", cur(), 0x7b5f3b, 5)

    # --- String "TForm_splash\0" ---
    label("cls_str")
    buf += b"TForm_splash\x00"
    struct.pack_into("<I", buf, str_fixup_off, labels["cls_str"])

    for off, kind, nm in fixups:
        tgt = labels[nm]
        if kind == "rel32":
            struct.pack_into("<i", buf, off + 1, tgt - (CAVE_START + off + 5))
        elif kind == "rel8":
            disp = tgt - (CAVE_START + off + 2)
            assert -128 <= disp <= 127, f"rel8 overflow for {nm}: {disp}"
            struct.pack_into("<b", buf, off + 1, disp)

    assert CAVE_START + len(buf) <= CAVE_END, f"Total shellcode too big: {len(buf)} bytes (max {CAVE_END-CAVE_START})"
    print(f"Total cave used: {len(buf)} / {CAVE_END - CAVE_START} bytes! (launch @ {hex(labels['launch'])}, anim @ {hex(labels['anim'])})")

    md = Cs(CS_ARCH_X86, CS_MODE_32)
    print("\n--- Disassembly check (draw_bar..launch) ---")
    for ins in md.disasm(bytes(buf[:labels["cls_str"] - CAVE_START]), CAVE_START):
        print(f"  {ins.address:#x}: {ins.mnemonic} {ins.op_str}")

    return bytes(buf), labels["launch"]


def apply_all():
    generate_splash_bg()
    new_dfm = build_splash_dfm()
    cave_bytes, launch_va = build_anim_shellcode()

    if not os.path.exists(BACKUP_EXE):
        shutil.copy2(EXE_PATH, BACKUP_EXE)
        print(f"Backed up executable to {BACKUP_EXE}")

    # Step A: Update TFORM_SPLASH RCDATA resource via Win32 Resource API
    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.BeginUpdateResourceW.argtypes = [ctypes.c_wchar_p, ctypes.c_bool]
    k32.BeginUpdateResourceW.restype = ctypes.c_void_p
    k32.UpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_ushort, ctypes.c_void_p, ctypes.c_uint]
    k32.UpdateResourceW.restype = ctypes.c_bool
    k32.EndUpdateResourceW.argtypes = [ctypes.c_void_p, ctypes.c_bool]
    k32.EndUpdateResourceW.restype = ctypes.c_bool

    hUpd = k32.BeginUpdateResourceW(EXE_PATH, False)
    if not hUpd:
        raise RuntimeError(f"BeginUpdateResourceW failed: {ctypes.get_last_error()}")
    if not k32.UpdateResourceW(hUpd, ctypes.c_void_p(10), "TFORM_SPLASH", 0, new_dfm, len(new_dfm)):
        err = ctypes.get_last_error()
        k32.EndUpdateResourceW(hUpd, True)
        raise RuntimeError(f"UpdateResourceW failed: {err}")
    if not k32.EndUpdateResourceW(hUpd, False):
        raise RuntimeError(f"EndUpdateResourceW failed: {ctypes.get_last_error()}")
    print("Updated TFORM_SPLASH resource successfully!")

    # Step B: Write 60 FPS animated bar thread + hook at 0x7b5f36 (exact file offsets!)
    with open(EXE_PATH, "r+b") as f:
        f.seek(va_to_off(0x7b5f36))
        orig = f.read(5)
        expected_orig = b"\xa1" + struct.pack("<I", 0x7c38d8)
        assert orig == expected_orig, f"Unexpected bytes at 0x7b5f36: {orig.hex()} (expected {expected_orig.hex()})"

        f.seek(va_to_off(0x7b66bd))
        f.write(cave_bytes)

        f.seek(va_to_off(0x7b5f36))
        f.write(emit_rel32(b"\xe9", 0x7b5f36, launch_va, 5))

    print("Patched 60 FPS animated loading bar into FLEXIUM.exe cleanly!")


if __name__ == "__main__":
    apply_all()
