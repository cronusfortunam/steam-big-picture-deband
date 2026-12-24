"""Portable, bilingual Steam Big Picture Deband desktop application."""
import os
import http.client
import ssl
import urllib.error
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
        "intro": "Keep the intro. Lose the harsh bands.",
        "folder": "Steam installation", "browse": "Browse…", "preview": "Preview",
        "install": "Install", "undo": "Restore original", "original": "Play original",
        "corrected": "Play preview", "ready": "Ready to preview. Your original video stays untouched.",
        "installed": "The corrected intro is installed.",
        "foreign": "An existing custom intro or receipt was found. Install and restore are blocked.",
        "missing": "Steam's original intro was not found. Choose the correct Steam folder.",
        "download": "First use: download FFmpeg (about 31 MB) directly from PyPI?\n"
                    "The app verifies both the download and executable. No Python installation is required.",
        "downloading": "Downloading and verifying FFmpeg…",
        "processing": "Processing the video. This may take a few minutes…",
        "working": "Working…", "done_preview": "Preview ready. Play both videos to compare.",
        "done_install": "Installed. Start Steam and select its default startup movie.",
        "done_undo": "Restored. Start Steam to see the original intro.",
        "steam_open": "Exit Steam completely: Steam → Exit, or right-click its icon next to the Windows clock and choose Exit. Closing the window alone may leave Steam running.",
        "details": "Local processing  ·  No Steam login  ·  Windows x64",
        "confirm_install": "Install the processed video as a Steam override? The original remains intact.",
        "confirm_undo": "Remove only the verified override created by Deband?",
        "error": "Operation stopped", "choose": "Select the Steam installation folder",
        "ffmpeg_info": "FFmpeg options",
        "ffmpeg_options": "Yes: open the official FFmpeg package download in your browser.\nNo: select the downloaded .whl file.\nCancel: go back.\nThe exact package and executable are verified before use.",
        "choose_package": "Choose the downloaded FFmpeg package (.whl)",
        "package_ready": "Package selected. It will be verified before processing.",
        "network_error": "The automatic download could not complete. You can retry or download the package in your browser.",
    },
    "es": {
        "intro": "La misma animación, con degradados más suaves.",
        "folder": "Instalación de Steam", "browse": "Buscar…", "preview": "Previsualizar",
        "install": "Instalar", "undo": "Restaurar original", "original": "Ver original",
        "corrected": "Ver vista previa", "ready": "Listo para previsualizar. El vídeo original se conserva.",
        "installed": "El vídeo corregido está instalado.",
        "foreign": "Hay un vídeo personalizado o registro previo. No se modificará ni eliminará.",
        "missing": "No se encontró el vídeo original. Selecciona la carpeta de Steam.",
        "download": "Primer uso: ¿descargar FFmpeg (unos 31 MB) directamente de PyPI?\n"
                    "Se verificará la huella de la descarga y del ejecutable. No necesitas instalar Python.",
        "downloading": "Descargando y verificando FFmpeg…",
        "processing": "Procesando el vídeo. Puede tardar unos minutos…",
        "working": "Trabajando…", "done_preview": "Vista previa lista. Compara los dos vídeos.",
        "done_install": "Instalado. Abre Steam con su animación de inicio predeterminada.",
        "done_undo": "Restaurado. Abre Steam para ver la animación original.",
        "steam_open": "Sal de Steam por completo: Steam → Salir, o clic derecho en su icono junto al reloj de Windows y Salir. Cerrar solo la ventana puede dejarlo en segundo plano.",
        "details": "Procesamiento local  ·  Sin iniciar sesión  ·  Windows x64",
        "confirm_install": "¿Instalar el vídeo procesado? El vídeo original se conserva.",
        "confirm_undo": "¿Retirar solo la modificación verificada que creó Deband?",
        "error": "Operación detenida", "choose": "Selecciona la carpeta de instalación de Steam",
        "ffmpeg_info": "Opciones de FFmpeg",
        "ffmpeg_options": "Sí: abrir la descarga oficial de FFmpeg en el navegador.\nNo: seleccionar el archivo .whl descargado.\nCancelar: volver.\nSe verificará el paquete y el ejecutable antes de usarlos.",
        "choose_package": "Selecciona el paquete de FFmpeg descargado (.whl)",
        "package_ready": "Paquete seleccionado. Se verificará antes de procesar.",
        "network_error": "La descarga automática no se pudo completar. Puedes reintentar o descargar el paquete en el navegador.",
    },
}


def button_states(source_exists, state, busy=False):
    if not source_exists or busy:
        return False, False, False
    return True, state == "original", state == "installed"


BG = "#08111f"
CARD = "#11243a"
ICE = "#9adfff"


class App:
    def __init__(self, root, steam=None):
        self.root = root
        self.root.title("Steam Big Picture Deband")
        self.root.configure(bg=BG)
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.language = tk.StringVar(value="en")
        self.folder = tk.StringVar(value=str(steam or deband.steam_dir()))
        self.events = queue.Queue()
        self.busy = False
        self.preview = self.preview_root = None
        self.encoder_package = None
        self.temp = tempfile.TemporaryDirectory(prefix="steam-deband-", ignore_cleanup_errors=True)
        self.labels = {}
        self.buttons = {}
        self.style = ttk.Style(root)
        self.style.theme_use("clam")
        self.setup_styles()
        self.build_banner()
        panel = ttk.Frame(root, padding=(30, 18, 30, 12))
        panel.pack(fill="both", expand=True)

        def label(parent, key, style="TLabel"):
            widget = ttk.Label(parent, style=style)
            self.labels[key] = widget
            return widget

        def button(parent, key, command, style="TButton"):
            widget = ttk.Button(parent, command=command, style=style)
            self.buttons[key] = widget
            return widget

        label(panel, "folder", "Section.TLabel").pack(anchor="w")
        row = ttk.Frame(panel)
        row.pack(fill="x", pady=(8, 16))
        self.entry = ttk.Entry(row, textvariable=self.folder, font=("Segoe UI", -15))
        self.entry.pack(side="left", fill="both", expand=True)
        button(row, "browse", self.browse).pack(side="right", padx=(10, 0))

        card = ttk.Frame(panel, style="Card.TFrame", padding=(18, 14))
        card.pack(fill="x")
        self.status = ttk.Label(card, style="Status.TLabel", wraplength=604, justify="left")
        self.status.pack(anchor="w")
        self.progress = ttk.Progressbar(card, mode="indeterminate", maximum=100)
        compare = ttk.Frame(card, style="Card.TFrame")
        compare.pack(fill="x", pady=(12, 0))
        button(compare, "original", self.play_original).pack(side="left", expand=True, fill="x", padx=(0, 5))
        button(compare, "corrected", self.play_preview).pack(side="left", expand=True, fill="x", padx=(5, 0))
        self.compare = compare
        actions = ttk.Frame(panel)
        actions.pack(fill="x", pady=(18, 15))
        for index, key in enumerate(("preview", "install", "undo")):
            actions.columnconfigure(index, weight=1, uniform="action")
            button(actions, key, lambda k=key: self.start(k)).grid(
                row=0, column=index, sticky="ew", padx=((0 if index == 0 else 5), (0 if index == 2 else 5)))
        footer = ttk.Frame(panel)
        footer.pack(fill="x", side="bottom")
        label(footer, "details", "Muted.TLabel").pack(side="left")
        button(footer, "ffmpeg_info", self.ffmpeg_info, "Link.TButton").pack(side="right")
        self.folder.trace_add("write", self.folder_changed)
        self.translate()
        self.root.update_idletasks()
        self.root.minsize(720, max(510, root.winfo_reqheight()))
        self.root.after(100, self.poll)

    def setup_styles(self):
        style = self.style
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD)
        style.configure("TLabel", background=BG, foreground="#edf6ff", font=("Segoe UI", -16))
        style.configure("Section.TLabel", font=("Segoe UI", -16, "bold"))
        style.configure("Muted.TLabel", foreground="#a5bbd1", font=("Segoe UI", -13))
        style.configure("Status.TLabel", background=CARD, foreground=ICE, font=("Segoe UI", -16, "bold"))
        style.configure("TEntry", padding=9, fieldbackground="#0e1e32", foreground="#f2f8ff",
                        insertcolor=ICE, bordercolor="#324d69", lightcolor=CARD, darkcolor=CARD)
        style.map("TEntry", bordercolor=[("focus", ICE)], fieldbackground=[("disabled", CARD)])
        style.configure("Horizontal.TProgressbar", troughcolor="#233c57", background=ICE,
                        borderwidth=0, lightcolor=ICE, darkcolor=ICE, thickness=5)
        for name, base, hover, ink in (
            ("TButton", "#203b58", "#31587d", "#eef8ff"),
            ("Accent.TButton", ICE, "#c3ebff", "#071b2e"),
            ("Link.TButton", BG, CARD, ICE),
            ("Lang.TButton", "#122941", "#254768", ICE),
        ):
            style.configure(name, background=base, foreground=ink, relief="flat", borderwidth=0,
                            font=("Segoe UI", -14 if name in ("Link.TButton", "Lang.TButton") else -15, "bold"),
                            padding=(10, 6 if name == "Lang.TButton" else 10), anchor="center")
            style.map(name, background=[("disabled", "#16283c"), ("pressed", "#598fb5"), ("active", hover)],
                      foreground=[("disabled", "#879fb6")], focuscolor=[("focus", ink)])

    def build_banner(self):
        banner = tk.Canvas(self.root, width=720, height=154, highlightthickness=0, bg="#0c192a")
        banner.pack(fill="x")
        # Draw the header motif locally. No image library or external assets needed.
        self.glow = tk.PhotoImage(width=300, height=154)
        rows = []
        for y in range(154):
            row = []
            for x in range(300):
                v = max(0, 1 - ((x - 150)**2 + (y - 77)**2)**0.5 / 150)**2
                row.append("#%02x%02x%02x" % (12 + int(41*v), 25 + int(88*v), 42 + int(119*v)))
            rows.append("{" + " ".join(row) + "}")
        self.glow.put(" ".join(rows))
        banner.create_image(544, 77, image=self.glow, tags="art")
        for r, color in zip((39, 53, 68, 84, 101, 120), ("#62afd9", "#4584af", "#346489", "#284d6b", "#1e3b56", "#162e44")):
            banner.create_oval(544-r, 77-r, 544+r, 77+r, outline=color, tags="art")
        banner.create_line(486,77,508,77,520,63,534,94,550,53,563,77,602,77,
                           fill="#b3e6ff", width=3, joinstyle="round", tags="art")
        banner.create_oval(599,74,605,80, fill=ICE, outline="", tags="art")
        banner.create_text(30, 18, anchor="nw", text="Steam Big Picture", font=("Segoe UI", -22, "bold"), fill="#ecf7ff")
        banner.create_text(28, 40, anchor="nw", text="Deband", font=("Segoe UI", -49, "bold"), fill=ICE)
        self.tagline = banner.create_text(31, 114, anchor="nw", font=("Segoe UI", -16), fill="#c1d3e6")
        self.banner = banner
        self.lang = ttk.Button(banner, style="Lang.TButton", width=4, command=self.switch_language)
        self.lang.place(relx=1, x=-24, y=18, anchor="ne")
        banner.bind("<Configure>", lambda event: self.align_art(event.width))

    def align_art(self, width):
        x, _ = self.banner.coords(self.banner.find_withtag("art")[0])
        self.banner.move("art", width - 176 - x, 0)

    def switch_language(self):
        self.language.set("es" if self.language.get() == "en" else "en")
        self.translate()

    def tr(self, key):
        return STRINGS[self.language.get()][key]

    def translate(self):
        self.banner.itemconfigure(self.tagline, text=self.tr("intro"))
        self.lang.configure(text="ES" if self.language.get() == "en" else "EN")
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
        preview_ready = self.preview is not None and self.preview.is_file()
        if found and state == "original" and preview_ready:
            label = "done_preview"
        primary = "install" if preview_ready and state == "original" else "preview"
        for key in ("preview", "install"):
            self.buttons[key].configure(style="Accent.TButton" if key == primary else "TButton")
        self.status.configure(text=message or self.tr(label))
        self.lang.configure(state="disabled" if self.busy else "normal")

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
            if action != "undo" and self.encoder_package is None and not pe.cached_encoder(pe.cache_dir()):
                if not messagebox.askyesno("FFmpeg", self.tr("download")):
                    return
        except (OSError, subprocess.SubprocessError) as exc:
            messagebox.showerror(self.tr("error"), str(exc))
            return
        self.busy = True
        self.refresh(self.tr("working"))
        self.progress.pack(fill="x", pady=(5, 0), before=self.compare)
        self.progress.configure(mode="indeterminate", value=0)
        self.progress.start(12)
        # Unique preview names mean no existing files are overwritten.
        preview = Path(self.temp.name) / f"preview-{os.urandom(8).hex()}.webm"
        threading.Thread(target=self.worker, args=(action, steam, preview), daemon=True).start()

    def worker(self, action, steam, preview):
        try:
            encoder = None
            if action != "undo":
                encoder = pe.ensure_encoder(progress=lambda count: self.events.put(("bytes", count)), wheel_path=self.encoder_package)
            self.events.put(("status", "processing"))
            output = deband.run_action(action, steam, preview=preview, ffmpeg=encoder)
            self.events.put(("done", (action, steam, output)))
        except (pe.NetworkDownloadError, urllib.error.URLError, ConnectionError, TimeoutError, ssl.SSLError, http.client.IncompleteRead):
            self.events.put(("network_error", None))
        except (Exception, SystemExit) as exc:
            self.events.put(("error", str(exc)))

    def poll(self):
        while True:
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == "status":
                if value == "processing":
                    self.progress.stop()
                    self.progress.configure(mode="indeterminate", value=0)
                    self.progress.start(12)
                self.status.configure(text=self.tr(value))
            elif kind == "bytes":
                self.progress.stop()
                percent = min(100, value * 100 // pe.WHEEL_BYTES)
                self.progress.configure(mode="determinate", value=percent)
                self.status.configure(text=f"{self.tr('downloading')} {percent}%")
            else:
                self.busy = False
                self.progress.stop()
                self.progress.pack_forget()
                if kind == "done":
                    action, steam, output = value
                    if action == "preview":
                        self.preview, self.preview_root = output, steam
                    self.refresh(self.tr("done_" + action))
                elif kind == "network_error":
                    self.refresh()
                    self.ffmpeg_info(network_error=True)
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

    def ffmpeg_info(self, network_error=False):
        if self.busy:
            return
        import webbrowser
        prompt = (self.tr("network_error") + "\n\n" if network_error else "") + self.tr("ffmpeg_options")
        answer = messagebox.askyesnocancel("FFmpeg", prompt)
        if answer is True:
            webbrowser.open(pe.URL)
        elif answer is False:
            filename = filedialog.askopenfilename(title=self.tr("choose_package"), filetypes=[("FFmpeg package", "*.whl"), ("All files", "*.*")])
            if filename:
                self.encoder_package = Path(filename)
                self.refresh(self.tr("package_ready"))

    def close(self):
        if self.busy:
            return
        self.temp.cleanup()
        self.root.destroy()


def smoke_test(force_native=False):
    # An isolated, synthetic video tests the actually packaged application.
    # No real Steam paths, settings, or processes are modified.
    with tempfile.TemporaryDirectory(prefix="deband-smoke-") as temp:
        folder = Path(temp)
        source, target, marker = deband.paths(folder)
        source.parent.mkdir(parents=True)
        if force_native:
            curl = pe.native_curl()
            if curl is None:
                raise RuntimeError("Windows native curl unavailable")
            wheel = folder / "encoder.whl"
            wheel.write_bytes(pe.download_native(curl, lambda count: None))
            encoder = pe.ensure_encoder(folder / "encoder", wheel_path=wheel)
        else:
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
    if "--smoke-test-native-download" in sys.argv:
        smoke_test(force_native=True)
    elif "--smoke-test" in sys.argv:
        smoke_test()
    else:
        root = tk.Tk()
        App(root)
        root.mainloop()
