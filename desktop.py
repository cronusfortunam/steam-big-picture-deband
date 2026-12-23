"""Portable, bilingual Steam Big Picture Deband desktop application."""
import os
from pathlib import Path
import queue
import subprocess
import sys
import tempfile
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import deband
import portable_encoder as pe

STRINGS = {
    "en": {
        "intro": "Smoother dark gradients in your Steam startup movie.\nThe original is never changed.",
        "folder": "Steam installation", "browse": "Browse…", "preview": "Preview",
        "install": "Install", "undo": "Restore original", "original": "Play original",
        "corrected": "Play preview", "ready": "Original video detected. Ready to preview.",
        "installed": "The corrected intro is installed.",
        "foreign": "An existing custom intro or receipt was found. Install and restore are blocked.",
        "missing": "Steam's original intro was not found. Choose the correct Steam folder.",
        "download": "First use: download FFmpeg (about 31 MB) directly from PyPI?\n"
                    "The app verifies both the download and executable. No Python installation is required.",
        "downloading": "Downloading and verifying FFmpeg…",
        "processing": "Processing the video. This may take a few minutes…",
        "working": "Working…", "done_preview": "Preview is ready. Play both videos to compare.",
        "done_install": "Installed. Start Steam and select its default startup movie.",
        "done_undo": "Restored. Start Steam to see the original intro.",
        "steam_open": "Close Steam completely, then try again.",
        "details": "Windows 64-bit · No Steam login · Local processing\n"
                   "Only the startup movie is affected, not HDR or games.",
        "confirm_install": "Install the processed video as a Steam override? The original remains intact.",
        "confirm_undo": "Remove only the verified override created by Deband?",
        "error": "Operation stopped", "choose": "Select the Steam installation folder",
        "ffmpeg_info": "FFmpeg info / source",
    },
    "es": {
        "intro": "Degradados oscuros más suaves en la animación de Steam.\nEl vídeo original nunca se modifica.",
        "folder": "Instalación de Steam", "browse": "Buscar…", "preview": "Previsualizar",
        "install": "Instalar", "undo": "Restaurar original", "original": "Ver original",
        "corrected": "Ver vista previa", "ready": "Vídeo original detectado. Listo para previsualizar.",
        "installed": "El vídeo corregido está instalado.",
        "foreign": "Hay un vídeo personalizado o registro previo. No se modificará ni eliminará.",
        "missing": "No se encontró el vídeo original. Selecciona la carpeta de Steam.",
        "download": "Primer uso: ¿descargar FFmpeg (unos 31 MB) directamente de PyPI?\n"
                    "Se verificará la huella de la descarga y del ejecutable. No necesitas instalar Python.",
        "downloading": "Descargando y verificando FFmpeg…",
        "processing": "Procesando el vídeo. Puede tardar unos minutos…",
        "working": "Trabajando…", "done_preview": "Vista previa lista. Reproduce ambos vídeos para comparar.",
        "done_install": "Instalado. Abre Steam con su animación de inicio predeterminada.",
        "done_undo": "Restaurado. Abre Steam para ver la animación original.",
        "steam_open": "Cierra Steam por completo y vuelve a intentarlo.",
        "details": "Windows 64 bits · Sin iniciar sesión · Procesamiento local\n"
                   "Solo cambia la animación de inicio, no el HDR ni los juegos.",
        "confirm_install": "¿Instalar el vídeo procesado? El vídeo original se conserva.",
        "confirm_undo": "¿Retirar solo la modificación verificada que creó Deband?",
        "error": "Operación detenida", "choose": "Selecciona la carpeta de instalación de Steam",
        "ffmpeg_info": "Información de FFmpeg / código fuente",
    },
}


def button_states(source_exists, state, busy=False):
    if not source_exists or busy:
        return False, False, False
    return True, state == "original", state == "installed"


class App:
    def __init__(self, root, steam=None):
        self.root = root
        self.root.title("Steam Big Picture Deband")
        self.root.minsize(630, 405)
        self.root.configure(bg="#101827")
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.language = tk.StringVar(value="en")
        self.folder = tk.StringVar(value=str(steam or deband.steam_dir()))
        self.events = queue.Queue()
        self.busy = False
        self.preview = None
        self.preview_root = None
        self.temp = tempfile.TemporaryDirectory(prefix="steam-deband-", ignore_cleanup_errors=True)
        self.labels = {}
        self.buttons = {}
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#101827")
        style.configure("TLabel", background="#101827", foreground="#e6edf7", font=("Segoe UI", 11))
        style.configure("Title.TLabel", font=("Segoe UI", 22, "bold"), foreground="#f2f6ff")
        style.configure("Muted.TLabel", foreground="#a7b6cb", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10), padding=(12, 9))
        style.configure("Accent.TButton", background="#8bd3ff", foreground="#122235", font=("Segoe UI", 11, "bold"))
        style.map("Accent.TButton", background=[("disabled", "#546579"), ("active", "#b3e3ff")])
        panel = ttk.Frame(root, padding=24)
        panel.pack(fill="both", expand=True)
        top = ttk.Frame(panel)
        top.pack(fill="x")
        ttk.Label(top, text="Big Picture Deband", style="Title.TLabel").pack(side="left")
        language = ttk.Combobox(top, textvariable=self.language, state="readonly", values=("en", "es"), width=5)
        language.pack(side="right")
        language.bind("<<ComboboxSelected>>", lambda _: self.translate())
        self.labels["intro"] = ttk.Label(panel, justify="left")
        self.labels["intro"].pack(fill="x", pady=(8, 24))
        self.labels["folder"] = ttk.Label(panel, style="Muted.TLabel")
        self.labels["folder"].pack(anchor="w")
        row = ttk.Frame(panel)
        row.pack(fill="x", pady=(4, 18))
        self.entry = ttk.Entry(row, textvariable=self.folder)
        self.entry.pack(side="left", fill="x", expand=True)
        self.buttons["browse"] = ttk.Button(row, command=self.browse)
        self.buttons["browse"].pack(side="right", padx=(8, 0))
        actionrow = ttk.Frame(panel)
        actionrow.pack(fill="x")
        for key in ("preview", "install", "undo"):
            button = ttk.Button(actionrow, style="Accent.TButton" if key == "preview" else "TButton",
                                command=lambda key=key: self.start(key))
            button.pack(side="left", fill="x", expand=True, padx=(0, 6))
            self.buttons[key] = button
        compare = ttk.Frame(panel)
        compare.pack(fill="x", pady=(12, 0))
        for key, command in (("original", self.play_original), ("corrected", self.play_preview)):
            self.buttons[key] = ttk.Button(compare, command=command)
            self.buttons[key].pack(side="left", padx=(0, 6))
        self.status = ttk.Label(panel, wraplength=565, justify="left")
        self.status.pack(fill="x", pady=(14, 8))
        self.progress = ttk.Progressbar(panel, mode="indeterminate")
        self.progress.pack(fill="x")
        self.labels["details"] = ttk.Label(panel, style="Muted.TLabel")
        self.labels["details"].pack(anchor="w", pady=(14, 4))
        self.buttons["ffmpeg_info"] = ttk.Button(panel, command=self.ffmpeg_info)
        self.buttons["ffmpeg_info"].pack(anchor="w")
        self.folder.trace_add("write", self.folder_changed)
        self.translate()
        self.root.after(100, self.poll)

    def tr(self, key):
        return STRINGS[self.language.get()][key]

    def translate(self):
        for key, widget in self.labels.items():
            widget.configure(text=self.tr(key))
        for key, widget in self.buttons.items():
            widget.configure(text=self.tr(key))
        if not self.busy:
            self.refresh()

    def steam(self):
        return Path(self.folder.get()).expanduser()

    def folder_changed(self, *_):
        self.preview = None
        self.preview_root = None
        if not self.busy:
            self.refresh()

    def browse(self):
        folder = filedialog.askdirectory(title=self.tr("choose"))
        if folder:
            self.folder.set(folder)

    def report(self):
        try:
            return deband.inspect(self.steam())
        except (OSError, ValueError):
            return {"source_exists": False, "state": "foreign"}

    def refresh(self, message=None):
        report = self.report()
        found, state = report["source_exists"], report["state"]
        for key, enabled in zip(("preview", "install", "undo"), button_states(found, state, self.busy)):
            self.buttons[key].configure(state="normal" if enabled else "disabled")
        for key, enabled in (("original", found), ("corrected", self.preview is not None and self.preview.is_file()),
                             ("browse", True)):
            self.buttons[key].configure(state="normal" if enabled and not self.busy else "disabled")
        self.entry.configure(state="disabled" if self.busy else "normal")
        label = "missing" if not found else {"original": "ready", "foreign": "foreign", "installed": "installed"}[state]
        self.status.configure(text=message or self.tr(label))

    def start(self, action):
        if self.busy:
            return
        steam = self.steam()
        try:
            if action != "preview" and deband.steam_running():
                messagebox.showwarning("Deband", self.tr("steam_open"))
                return
            if action in ("install", "undo") and not messagebox.askyesno("Deband", self.tr("confirm_" + action)):
                return
            if action != "undo" and not pe.cached_encoder(pe.cache_dir()):
                if not messagebox.askyesno("FFmpeg", self.tr("download")):
                    return
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror(self.tr("error"), str(exc))
            return
        self.busy = True
        self.refresh(self.tr("working"))
        self.progress.start(12)
        # Unique preview names mean no existing files are overwritten.
        preview = Path(self.temp.name) / f"preview-{os.urandom(8).hex()}.webm"
        threading.Thread(target=self.worker, args=(action, steam, preview), daemon=True).start()

    def worker(self, action, steam, preview):
        try:
            encoder = None
            if action != "undo":
                self.events.put(("status", "downloading"))
                encoder = pe.ensure_encoder(progress=lambda count: self.events.put(("bytes", count)))
            self.events.put(("status", "processing"))
            output = deband.run_action(action, steam, preview=preview, ffmpeg=encoder)
            self.events.put(("done", (action, steam, output)))
        except (Exception, SystemExit) as exc:
            self.events.put(("error", str(exc)))

    def poll(self):
        while True:
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "status":
                self.status.configure(text=self.tr(value))
            elif kind == "bytes":
                self.status.configure(text=f"{self.tr('downloading')} {value / 1000000:.1f} MB")
            else:
                self.busy = False
                self.progress.stop()
                if kind == "done":
                    action, steam, output = value
                    if action == "preview":
                        self.preview, self.preview_root = output, steam
                    self.refresh(self.tr("done_" + action))
                else:
                    self.refresh()
                    messagebox.showerror(self.tr("error"), value)
        self.root.after(100, self.poll)

    def play_original(self):
        self.play(deband.paths(self.steam())[0])

    def play_preview(self):
        if self.preview and self.preview_root == self.steam():
            self.play(self.preview)

    def play(self, path):
        try:
            os.startfile(str(path))
        except (OSError, AttributeError) as exc:
            messagebox.showerror(self.tr("error"), str(exc))

    def ffmpeg_info(self):
        import webbrowser
        webbrowser.open("https://pypi.org/project/imageio-ffmpeg/0.6.0/")

    def close(self):
        if self.busy:
            return
        self.temp.cleanup()
        self.root.destroy()


def smoke_test():
    # An isolated, synthetic video tests the actually packaged application.
    # No real Steam paths, settings, or processes are modified.
    with tempfile.TemporaryDirectory(prefix="deband-smoke-") as temp:
        folder = Path(temp)
        source, target, marker = deband.paths(folder)
        source.parent.mkdir(parents=True)
        encoder = pe.ensure_encoder(folder / "encoder")
        subprocess.run([str(encoder), "-nostdin", "-v", "error", "-f", "lavfi",
                        "-i", "testsrc2=size=128x128:rate=12", "-f", "lavfi",
                        "-i", "anullsrc", "-t", "1", "-c:v", "libvpx-vp9",
                        "-c:a", "libopus", str(source)], check=True,
                       creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        original = deband.digest(source)
        preview = folder / "test-preview.webm"
        deband.run_action("preview", folder, preview=preview, ffmpeg=encoder)
        deband.run_action("install", folder, ffmpeg=encoder)
        assert deband.inspect(folder)["state"] == "installed"
        deband.run_action("undo", folder)
        assert deband.digest(source) == original and not target.exists() and not marker.exists()
        root = tk.Tk()
        app = App(root, steam=folder)
        root.update_idletasks()
        assert str(app.buttons["preview"].cget("state")) == "normal"
        app.close()


if __name__ == "__main__":
    if "--smoke-test" in sys.argv:
        smoke_test()
    else:
        root = tk.Tk()
        App(root)
        root.mainloop()
