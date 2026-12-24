import os
import sys
import zipfile

BASE_DIR = r"c:\Users\loay\Desktop\flexium"
SRC_DIR = os.path.join(BASE_DIR, "flexium install det")
OUT_ZIP = os.path.join(BASE_DIR, "payload.zip")

files_to_pack = [
    "FLEXIUM.exe",
    "Fct.dll",
    "flexium.mdb",
    "CLIENT.mdb",
    "log.mdb",
    "PARAM.INI",
]

subdirs = ["DB", "SOUNDS", "STORE", "ARCHIVE", "LOGS", "BMP"]

with zipfile.ZipFile(OUT_ZIP, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
    for f in files_to_pack:
        fp = os.path.join(SRC_DIR, f)
        if os.path.isfile(fp):
            zf.write(fp, f)
            print(f"Added: {f} ({os.path.getsize(fp)} B)")

    for sub in subdirs:
        sp = os.path.join(SRC_DIR, sub)
        if not os.path.isdir(sp):
            continue
        # Ensure empty folders are created via directory entries if needed
        items_added = 0
        for root, _, files in os.walk(sp):
            for fn in files:
                # Skip temporary Jet/Access lock files and session logs
                if fn.lower().endswith(".ldb"):
                    continue
                if sub == "LOGS":
                    continue
                full_p = os.path.join(root, fn)
                rel_p = os.path.relpath(full_p, SRC_DIR)
                zf.write(full_p, rel_p)
                print(f"Added: {rel_p} ({os.path.getsize(full_p)} B)")
                items_added += 1
        if items_added == 0:
            zf.writestr(sub + "/", b"")
            print(f"Added empty dir: {sub}/")

    # Also pack the standalone icon
    ico_p = os.path.join(BASE_DIR, "flexium_icon.ico")
    if os.path.isfile(ico_p):
        zf.write(ico_p, "flexium_icon.ico")
        print(f"Added: flexium_icon.ico ({os.path.getsize(ico_p)} B)")

print(f"\nBuilt {OUT_ZIP}: {os.path.getsize(OUT_ZIP)} bytes")
