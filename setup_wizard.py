import ctypes
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import filedialog, messagebox
import zipfile

APP_NAME = "FleXium"
APP_VERSION = "v1.0.0"
APP_SUBTITLE = "Serveur de recharge · Version Détail"
DEVELOPER = "LoaY Dev"
EMAIL = "lloay8945@gmail.com"
DEFAULT_INSTALL_DIR = r"C:\Flexium"

# Palette matching FleXium splash screen (White + Emerald)
C_BG = "#FFFFFF"
C_SIDE = "#F8FAFC"
C_BORDER = "#E2E8F0"
C_TEXT = "#0F172A"
C_MUTED = "#64748B"
C_FAINT = "#94A3B8"
C_EMERALD = "#10B981"
C_EMERALD_DARK = "#059669"
C_TRACK = "#EEF2F6"
C_BTN_SEC = "#F1F5F9"
C_BTN_SEC_HOVER = "#E2E8F0"


def resource_path(rel_path):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, rel_path)


def create_desktop_shortcut(target_exe, work_dir, icon_path, shortcut_name="FleXium.lnk"):
    desktop = os.path.join(os.path.expanduser("~"), "Desktop")
    if not os.path.isdir(desktop):
        return False
    lnk_path = os.path.join(desktop, shortcut_name)
    try:
        import win32com.client
        shell = win32com.client.Dispatch("WScript.Shell")
        sc = shell.CreateShortCut(lnk_path)
        sc.TargetPath = target_exe
        sc.WorkingDirectory = work_dir
        sc.IconLocation = icon_path if os.path.isfile(icon_path) else f"{target_exe},0"
        sc.Description = f"{APP_NAME} {APP_VERSION} - {DEVELOPER}"
        sc.save()
        return True
    except Exception:
        # Fallback via PowerShell WScript.Shell
        ps = (
            f'$s=(New-Object -ComObject WScript.Shell).CreateShortcut("{lnk_path}");'
            f'$s.TargetPath="{target_exe}";'
            f'$s.WorkingDirectory="{work_dir}";'
            f'$s.IconLocation="{icon_path if os.path.isfile(icon_path) else target_exe + ",0"}";'
            f'$s.Save()'
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
            check=False,
            creationflags=0x08000000,
        )
        return os.path.isfile(lnk_path)


class SetupWizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"Installation de {APP_NAME} {APP_VERSION}")
        self.geometry("600x420")
        self.resizable(False, False)
        self.configure(bg=C_BG)

        # Center on screen
        self.update_idletasks()
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"600x420+{(sw - 600) // 2}+{(sh - 420) // 2}")

        # Set window icon if available
        ico = resource_path("flexium_icon.ico")
        if os.path.isfile(ico):
            try:
                self.iconbitmap(ico)
            except Exception:
                pass

        # Crisp DPI rendering on Windows
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass

        self.install_dir = tk.StringVar(value=DEFAULT_INSTALL_DIR)
        self.create_shortcut = tk.BooleanVar(value=True)
        self.launch_after = tk.BooleanVar(value=True)
        self.installing = False
        self.cancel_flag = False
        self.step = 0

        self.protocol("WM_DELETE_WINDOW", self.on_close)

        # Top emerald brand strip
        tk.Frame(self, bg=C_EMERALD, height=4).pack(side="top", fill="x")

        # Main container (sidebar + content)
        main = tk.Frame(self, bg=C_BG)
        main.pack(side="top", fill="both", expand=True)

        # Left quiet sidebar
        self.sidebar = tk.Frame(main, bg=C_SIDE, width=172)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        tk.Frame(main, bg=C_BORDER, width=1).pack(side="left", fill="y")

        self._build_sidebar()

        # Right content area
        self.content = tk.Frame(main, bg=C_BG, padx=28, pady=24)
        self.content.pack(side="left", fill="both", expand=True)

        # Footer divider & button bar
        tk.Frame(self, bg=C_BORDER, height=1).pack(side="top", fill="x")
        footer = tk.Frame(self, bg=C_SIDE, height=58, padx=20)
        footer.pack(side="bottom", fill="x")
        footer.pack_propagate(False)

        tk.Label(
            footer,
            text=f"{DEVELOPER} · {EMAIL}",
            font=("Segoe UI", 8),
            bg=C_SIDE,
            fg=C_FAINT,
        ).pack(side="left", pady=18)

        self.btn_cancel = tk.Button(
            footer, text="Annuler", font=("Segoe UI", 9),
            bg=C_BTN_SEC, fg=C_TEXT, activebackground=C_BTN_SEC_HOVER,
            bd=0, padx=16, pady=6, cursor="hand2", command=self.on_close,
        )
        self.btn_cancel.pack(side="right", padx=(8, 0), pady=13)

        self.btn_next = tk.Button(
            footer, text="Suivant  →", font=("Segoe UI Semibold", 9),
            bg=C_EMERALD, fg="#FFFFFF", activebackground=C_EMERALD_DARK,
            activeforeground="#FFFFFF", bd=0, padx=18, pady=6,
            cursor="hand2", command=self.on_next,
        )
        self.btn_next.pack(side="right", padx=(8, 0), pady=13)

        self.btn_back = tk.Button(
            footer, text="←  Retour", font=("Segoe UI", 9),
            bg=C_BTN_SEC, fg=C_TEXT, activebackground=C_BTN_SEC_HOVER,
            bd=0, padx=14, pady=6, cursor="hand2", command=self.on_back,
        )
        self.btn_back.pack(side="right", pady=13)

        self.show_step(0)

    def _build_sidebar(self):
        # Geometric 3-bar FleXium logo mark on Canvas
        c = tk.Canvas(self.sidebar, width=130, height=50, bg=C_SIDE, highlightthickness=0)
        c.pack(anchor="w", padx=20, pady=(26, 6))
        c.create_rectangle(2, 26, 9, 44, fill="#CBD5E1", outline="")
        c.create_rectangle(14, 17, 21, 44, fill="#64748B", outline="")
        c.create_rectangle(26, 8, 33, 44, fill=C_EMERALD, outline="")
        c.create_text(42, 26, text="FleXium", anchor="w", font=("Segoe UI Semibold", 17), fill=C_TEXT)

        tk.Label(
            self.sidebar, text=f"Version {APP_VERSION}", font=("Segoe UI", 9),
            bg=C_SIDE, fg=C_MUTED,
        ).pack(anchor="w", padx=22)

        tk.Frame(self.sidebar, bg=C_BORDER, height=1).pack(fill="x", padx=20, pady=18)

        self.step_labels = []
        steps = ["1.  Bienvenue", "2.  Emplacement", "3.  Installation", "4.  Terminé"]
        for s in steps:
            lbl = tk.Label(
                self.sidebar, text=s, font=("Segoe UI", 9),
                bg=C_SIDE, fg=C_FAINT, anchor="w",
            )
            lbl.pack(fill="x", padx=22, pady=6)
            self.step_labels.append(lbl)

    def _highlight_step(self, idx):
        for i, lbl in enumerate(self.step_labels):
            if i == idx:
                lbl.configure(fg=C_EMERALD_DARK, font=("Segoe UI Semibold", 9))
            elif i < idx:
                lbl.configure(fg=C_TEXT, font=("Segoe UI", 9))
            else:
                lbl.configure(fg=C_FAINT, font=("Segoe UI", 9))

    def _clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    def show_step(self, idx):
        self.step = idx
        self._highlight_step(idx)
        self._clear_content()

        if idx == 0:
            self.btn_back.configure(state="disabled")
            self.btn_next.configure(text="Suivant  →", state="normal")
            self.btn_cancel.configure(text="Annuler", state="normal")

            tk.Label(
                self.content, text="Bienvenue dans FleXium",
                font=("Segoe UI Semibold", 16), bg=C_BG, fg=C_TEXT, anchor="w",
            ).pack(fill="x", pady=(10, 4))
            tk.Label(
                self.content, text=APP_SUBTITLE,
                font=("Segoe UI", 10), bg=C_BG, fg=C_EMERALD_DARK, anchor="w",
            ).pack(fill="x", pady=(0, 18))

            tk.Label(
                self.content,
                text=(
                    "Cet assistant va installer FleXium sur votre ordinateur\n"
                    "avec tous les fichiers nécessaires, prêt à l'emploi."
                ),
                font=("Segoe UI", 9), bg=C_BG, fg=C_MUTED, justify="left", anchor="w",
            ).pack(fill="x", pady=(0, 18))

            card = tk.Frame(self.content, bg=C_SIDE, highlightbackground=C_BORDER, highlightthickness=1, padx=16, pady=12)
            card.pack(fill="x")
            items = [
                "•  Interface principale modernisée (Mode Sombre Pro)",
                "•  Écran de démarrage blanc fluide et animé",
                "•  Accès direct sans code d'activation",
                "•  Opérateurs : Mobilis · Djezzy · Ooredoo",
            ]
            for it in items:
                tk.Label(card, text=it, font=("Segoe UI", 9), bg=C_SIDE, fg=C_TEXT, anchor="w").pack(fill="x", pady=2)

        elif idx == 1:
            self.btn_back.configure(state="normal")
            self.btn_next.configure(text="Installer", state="normal")
            self.btn_cancel.configure(text="Annuler", state="normal")

            tk.Label(
                self.content, text="Dossier d'installation",
                font=("Segoe UI Semibold", 15), bg=C_BG, fg=C_TEXT, anchor="w",
            ).pack(fill="x", pady=(10, 6))
            tk.Label(
                self.content,
                text="Choisissez l'emplacement où installer FleXium sur votre disque :",
                font=("Segoe UI", 9), bg=C_BG, fg=C_MUTED, anchor="w",
            ).pack(fill="x", pady=(0, 14))

            row = tk.Frame(self.content, bg=C_BG)
            row.pack(fill="x", pady=(0, 18))
            entry = tk.Entry(
                row, textvariable=self.install_dir, font=("Segoe UI", 10),
                bg="#FFFFFF", fg=C_TEXT, relief="solid", bd=1,
                highlightbackground=C_BORDER, highlightthickness=1,
            )
            entry.pack(side="left", fill="x", expand=True, ipady=5)
            tk.Button(
                row, text="Parcourir...", font=("Segoe UI", 9),
                bg=C_BTN_SEC, fg=C_TEXT, activebackground=C_BTN_SEC_HOVER,
                bd=0, padx=14, pady=6, cursor="hand2", command=self.browse_dir,
            ).pack(side="left", padx=(8, 0))

            tk.Frame(self.content, bg=C_BORDER, height=1).pack(fill="x", pady=(4, 16))

            tk.Checkbutton(
                self.content, text="Créer un raccourci sur le Bureau",
                variable=self.create_shortcut, font=("Segoe UI", 9),
                bg=C_BG, fg=C_TEXT, activebackground=C_BG, selectcolor="#FFFFFF",
            ).pack(anchor="w", pady=4)
            tk.Checkbutton(
                self.content, text="Lancer FleXium à la fin de l'installation",
                variable=self.launch_after, font=("Segoe UI", 9),
                bg=C_BG, fg=C_TEXT, activebackground=C_BG, selectcolor="#FFFFFF",
            ).pack(anchor="w", pady=4)

        elif idx == 2:
            self.btn_back.configure(state="disabled")
            self.btn_next.configure(state="disabled")
            self.btn_cancel.configure(state="normal")

            tk.Label(
                self.content, text="Installation en cours...",
                font=("Segoe UI Semibold", 15), bg=C_BG, fg=C_TEXT, anchor="w",
            ).pack(fill="x", pady=(10, 8))
            self.lbl_status = tk.Label(
                self.content, text="Préparation des fichiers...",
                font=("Segoe UI", 9), bg=C_BG, fg=C_MUTED, anchor="w",
            )
            self.lbl_status.pack(fill="x", pady=(0, 14))

            # Clean custom flat emerald progress bar
            self.pb_canvas = tk.Canvas(self.content, width=370, height=10, bg=C_TRACK, highlightthickness=0)
            self.pb_canvas.pack(fill="x", pady=(0, 10))
            self.pb_rect = self.pb_canvas.create_rectangle(0, 0, 0, 10, fill=C_EMERALD, outline="")

            self.lbl_pct = tk.Label(
                self.content, text="0 %", font=("Segoe UI Semibold", 9),
                bg=C_BG, fg=C_EMERALD_DARK, anchor="e",
            )
            self.lbl_pct.pack(fill="x")

            self.installing = True
            self.cancel_flag = False
            threading.Thread(target=self.run_install, daemon=True).start()

        elif idx == 3:
            self.btn_back.configure(state="disabled")
            self.btn_next.configure(text="Terminer", state="normal")
            self.btn_cancel.configure(state="disabled")

            badge = tk.Canvas(self.content, width=48, height=48, bg=C_BG, highlightthickness=0)
            badge.pack(anchor="w", pady=(12, 12))
            badge.create_oval(2, 2, 46, 46, fill=C_EMERALD, outline="")
            badge.create_line(14, 25, 21, 32, 34, 17, fill="#FFFFFF", width=4, capstyle="round", joinstyle="round")

            tk.Label(
                self.content, text="Installation terminée",
                font=("Segoe UI Semibold", 16), bg=C_BG, fg=C_TEXT, anchor="w",
            ).pack(fill="x", pady=(0, 6))
            tk.Label(
                self.content,
                text=f"FleXium {APP_VERSION} a été installé avec succès dans :",
                font=("Segoe UI", 9), bg=C_BG, fg=C_MUTED, anchor="w",
            ).pack(fill="x", pady=(0, 8))

            path_box = tk.Frame(self.content, bg=C_SIDE, highlightbackground=C_BORDER, highlightthickness=1, padx=12, pady=8)
            path_box.pack(fill="x", pady=(0, 14))
            tk.Label(
                path_box, text=self.install_dir.get().strip(),
                font=("Consolas", 9), bg=C_SIDE, fg=C_TEXT, anchor="w",
            ).pack(fill="x")

            tk.Label(
                self.content,
                text=f"Développé par {DEVELOPER} ({EMAIL})",
                font=("Segoe UI", 8), bg=C_BG, fg=C_FAINT, anchor="w",
            ).pack(fill="x")

    def browse_dir(self):
        chosen = filedialog.askdirectory(initialdir=self.install_dir.get() or "C:\\", title="Choisir le dossier d'installation")
        if chosen:
            self.install_dir.set(os.path.normpath(chosen))

    def _set_progress(self, pct, status_text):
        def _upd():
            if not self.winfo_exists() or not hasattr(self, "pb_canvas"):
                return
            w = max(self.pb_canvas.winfo_width(), 370)
            self.pb_canvas.coords(self.pb_rect, 0, 0, int(w * pct / 100.0), 10)
            self.lbl_status.configure(text=status_text)
            self.lbl_pct.configure(text=f"{int(pct)} %")
        self.after(0, _upd)

    def run_install(self):
        try:
            dest = self.install_dir.get().strip()
            if not dest:
                raise ValueError("Le dossier d'installation est vide.")
            os.makedirs(dest, exist_ok=True)
            for sub in ("DB", "LOGS", "STORE", "ARCHIVE", "SOUNDS"):
                os.makedirs(os.path.join(dest, sub), exist_ok=True)

            payload_zip = resource_path("payload.zip")
            if not os.path.isfile(payload_zip):
                raise FileNotFoundError(f"Archive introuvable : {payload_zip}")

            with zipfile.ZipFile(payload_zip, "r") as zf:
                members = zf.infolist()
                total = max(len(members), 1)
                for i, info in enumerate(members):
                    if self.cancel_flag:
                        return
                    zf.extract(info, dest)
                    pct = ((i + 1) / total) * 92.0
                    self._set_progress(pct, f"Extraction : {info.filename}")

            exe_path = os.path.join(dest, "FLEXIUM.exe")
            ico_path = os.path.join(dest, "flexium_icon.ico")
            if self.create_shortcut.get():
                self._set_progress(96, "Création du raccourci sur le Bureau...")
                create_desktop_shortcut(exe_path, dest, ico_path, "FleXium.lnk")

            self._set_progress(100, "Terminé !")
            self.installing = False
            self.after(300, lambda: self.show_step(3))
        except Exception as e:
            self.installing = False
            self.after(0, lambda: messagebox.showerror("Erreur d'installation", str(e)))
            self.after(0, lambda: self.show_step(1))

    def on_back(self):
        if self.step > 0 and not self.installing:
            self.show_step(self.step - 1)

    def on_next(self):
        if self.step == 0:
            self.show_step(1)
        elif self.step == 1:
            dest = self.install_dir.get().strip()
            if not dest:
                messagebox.showwarning("Attention", "Veuillez indiquer un dossier d'installation valide.")
                return
            self.show_step(2)
        elif self.step == 3:
            if self.launch_after.get():
                dest = self.install_dir.get().strip()
                exe_path = os.path.join(dest, "FLEXIUM.exe")
                if os.path.isfile(exe_path):
                    try:
                        subprocess.Popen([exe_path], cwd=dest)
                    except Exception:
                        pass
            self.destroy()

    def on_close(self):
        if self.installing:
            if messagebox.askyesno("Quitter l'installation", "L'installation est en cours. Voulez-vous vraiment annuler ?"):
                self.cancel_flag = True
                self.destroy()
        else:
            self.destroy()


if __name__ == "__main__":
    app = SetupWizard()
    app.mainloop()
