import ctypes
import hashlib
import importlib
import io
import json
import os
import shutil
import sys
import tempfile
import threading
import tkinter as tk
import urllib.request
import zipfile
from tkinter import filedialog, messagebox, ttk


UPDATE_DIR = os.path.join(
    os.getenv("LOCALAPPDATA", os.path.expanduser("~")),
    "PumpkinDownloader",
    "yt_dlp_update",
)


def import_yt_dlp():
    """Leggero, usato all'avvio: importa la copia di yt-dlp già presente, senza usare la rete."""
    os.makedirs(UPDATE_DIR, exist_ok=True)
    if UPDATE_DIR not in sys.path:
        sys.path.insert(0, UPDATE_DIR)

    import yt_dlp
    return yt_dlp


def update_yt_dlp(on_status):
    """Pesante, usato al primo Download: scarica l'ultima versione da GitHub se ce n'è una nuova."""
    try:
        current_ver = import_yt_dlp().version.__version__
    except Exception:
        current_ver = "0.0.0"

    try:
        on_status("checking for engine updates")
        api_url = "https://api.github.com/repos/yt-dlp/yt-dlp/releases/latest"
        with urllib.request.urlopen(api_url, timeout=3) as resp:
            latest_ver = json.loads(resp.read().decode("utf-8"))["tag_name"].strip()

        if latest_ver != current_ver:
            on_status("updating download engine")
            _install_yt_dlp(UPDATE_DIR, latest_ver)

            # Ricarica i moduli già in memoria per usare subito la nuova versione
            for mod_name in list(sys.modules):
                if mod_name.split(".")[0] in ("yt_dlp", "yt_dlp_ejs"):
                    del sys.modules[mod_name]
            importlib.invalidate_caches()
    except Exception:
        pass  # offline o aggiornamento fallito: si usa la versione già presente

    return import_yt_dlp()


def _install_yt_dlp(update_dir, version):
    base_url = f"https://github.com/yt-dlp/yt-dlp/releases/download/{version}/"

    with urllib.request.urlopen(base_url + "SHA2-256SUMS", timeout=10) as resp:
        sums = dict(line.split()[::-1] for line in resp.read().decode().splitlines())

    # Il file "yt-dlp" della release è un archivio zip con i sorgenti Python
    with urllib.request.urlopen(base_url + "yt-dlp", timeout=30) as resp:
        data = resp.read()
    if hashlib.sha256(data).hexdigest() != sums["yt-dlp"]:
        raise ValueError("Checksum errato: download corrotto")

    # Estrae in una cartella temporanea: la vecchia versione si tocca solo a estrazione riuscita
    with tempfile.TemporaryDirectory(dir=update_dir) as staging:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            zf.extractall(staging)
        for package in ("yt_dlp", "yt_dlp_ejs"):
            source = os.path.join(staging, package)
            if os.path.isdir(source):
                target = os.path.join(update_dir, package)
                if os.path.exists(target):
                    shutil.rmtree(target)
                os.replace(source, target)


# Inside the .exe, FFmpeg and Deno are unpacked to a temporary folder: add it to PATH
if getattr(sys, "frozen", False):
    os.environ["PATH"] = sys._MEIPASS + os.pathsep + os.environ.get("PATH", "")


# Halloween theme
BG = "#1e1e22"           # night anthracite
SPLASH_BG = "#16161a"    # deeper midnight for splash screen
PANEL = "#2b2b31"        # charcoal grey
FIELD = "#38383f"
TEXT = "#f2ede4"         # bone white (candy corn tip)
MUTED = "#a9a6ad"
ORANGE = "#ff7a18"       # pumpkin / candy corn middle
ORANGE_HOVER = "#ff9540"
YELLOW = "#fcfc5d"       # candy corn base
GREEN = "#8fd14f"
RED = "#ff5c5c"


# Window icon (iconpump.png), embedded as base64
ICON_DATA = (
    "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"
    "AAAElFTkSuQmCC"
)


def center_window(win, width, height):
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x = max(0, (sw - width) // 2)
    y = max(0, (sh - height) // 2)
    win.geometry(f"{width}x{height}+{x}+{y}")
    win.update_idletasks()
    win.geometry(f"{width}x{height}+{x}+{y}")


class CandyCornBar(tk.Canvas):
    """Windows XP marquee block styled like a candy corn: yellow (left), orange (center), white (right)."""

    YELLOW_RATIO = 0.35
    ORANGE_RATIO = 0.40
    WHITE_RATIO = 0.25

    def __init__(self, parent, height=18, block_width=84, track_bg=PANEL, **kwargs):
        super().__init__(
            parent,
            height=height,
            bg=track_bg,
            highlightthickness=1,
            highlightbackground=FIELD,
            bd=0,
            **kwargs,
        )
        self._mode = "idle"  # "idle" | "xp_marquee" | "determinate"
        self._value = 0.0
        self._block_width = block_width
        self._block_x = -float(block_width)
        self._after_id = None
        self.bind("<Configure>", lambda _e: self._redraw())

    def _draw_candy_corn_segment(self, x0, x1, h):
        width = max(0.0, x1 - x0)
        if width <= 0:
            return
        y_split = self.YELLOW_RATIO
        o_split = self.YELLOW_RATIO + self.ORANGE_RATIO

        x_y_end = x0 + width * y_split
        x_o_end = x0 + width * o_split

        if x_y_end > x0:
            self.create_rectangle(x0, 0, x_y_end, h, fill=YELLOW, outline="")
        if x_o_end > x_y_end:
            self.create_rectangle(x_y_end, 0, x_o_end, h, fill=ORANGE, outline="")
        if x1 > x_o_end:
            self.create_rectangle(x_o_end, 0, x1, h, fill=TEXT, outline="")

    def _redraw(self):
        self.delete("all")
        w = max(1, self.winfo_width())
        h = max(1, self.winfo_height())

        if self._mode == "idle":
            return

        if self._mode == "determinate":
            fill_w = w * max(0.0, min(1.0, self._value / 100.0))
            self._draw_candy_corn_segment(0, fill_w, h)
            return

        # Windows XP style: single fixed block sliding smoothly across without filling the track
        bw = min(float(self._block_width), float(w))
        x0 = self._block_x
        x1 = x0 + bw
        if x1 > 0 and x0 < w:
            self._draw_candy_corn_segment(max(0.0, x0), min(float(w), x1), h)

    def _tick(self):
        if self._mode != "xp_marquee":
            self._after_id = None
            return
        w = max(1, float(self.winfo_width()))
        bw = min(float(self._block_width), w)
        self._block_x += 7.0
        if self._block_x > w:
            self._block_x = -bw
        self._redraw()
        self._after_id = self.after(22, self._tick)

    def start_loading(self):
        if self._mode != "xp_marquee":
            w = max(1, float(self.winfo_width()))
            bw = min(float(self._block_width), w)
            self._block_x = -bw
            self._mode = "xp_marquee"
        self._redraw()
        if self._after_id is None:
            self._after_id = self.after(22, self._tick)

    def set_progress(self, pct):
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self._mode = "determinate"
        self._value = max(0.0, min(100.0, float(pct)))
        self._redraw()

    def reset(self):
        if self._after_id is not None:
            self.after_cancel(self._after_id)
            self._after_id = None
        self._mode = "idle"
        self._value = 0.0
        self._block_x = -float(self._block_width)
        self._redraw()


class SplashScreen(tk.Toplevel):
    """Loading screen: runs the real startup steps and closes when they are done."""

    def __init__(self, root, icon_image, steps, on_done):
        super().__init__(root)
        self.steps = list(steps)  # (message, function, run_in_background)
        self.on_done = on_done
        self.overrideredirect(True)
        self.configure(bg=SPLASH_BG, highlightbackground=ORANGE, highlightthickness=2)

        center_window(self, 430, 220)

        # Big pumpkin icon + title
        self.big_icon = icon_image.zoom(2, 2)
        tk.Label(self, image=self.big_icon, bg=SPLASH_BG).pack(pady=(22, 6))

        tk.Label(
            self,
            text="Pumpkin Video Downloader",
            font=("Segoe UI", 15, "bold"),
            bg=SPLASH_BG,
            fg=ORANGE,
        ).pack()

        self.step_label = tk.Label(
            self,
            text="starting...",
            font=("Segoe UI", 9, "italic"),
            bg=SPLASH_BG,
            fg=YELLOW,
        )
        self.step_label.pack(pady=(14, 8))

        self.bar = CandyCornBar(self, height=18, block_width=92, track_bg=PANEL)
        self.bar.pack(fill="x", padx=36)

        self.lift()
        self.attributes("-topmost", True)
        self.update()
        self.bar.start_loading()
        self.after(50, self._next_step)

    def _next_step(self):
        if not self.steps:
            self._finish()
            return
        message, func, in_background = self.steps.pop(0)
        self.step_label.config(text=message)
        self.update_idletasks()

        def run():
            try:
                func()
            except Exception:
                pass  # lo splash non deve bloccare l'app: l'errore riemerge al Download

        if in_background:
            worker = threading.Thread(target=run, daemon=True)
            worker.start()
            self._wait_for(worker)
        else:
            # I widget Tk vanno creati nel thread principale
            run()
            self.after(10, self._next_step)

    def _wait_for(self, worker):
        if worker.is_alive():
            self.after(30, self._wait_for, worker)
        else:
            self._next_step()

    def _finish(self):
        self.bar.reset()
        self.destroy()
        self.on_done()


class ErrorCollector:
    """yt-dlp logger that keeps track of errors, so one bad video doesn't stop a playlist."""

    def __init__(self):
        self.errors = []

    def debug(self, msg):
        pass

    def info(self, msg):
        pass

    def warning(self, msg):
        pass

    def error(self, msg):
        self.errors.append(msg)


class VideoDownloaderApp:
    APP_WIDTH = 560
    APP_HEIGHT = 370

    def __init__(self, root):
        self.root = root
        self.root.title("Pumpkin Video Downloader")
        self.root.resizable(False, False)

        # Hide main window while the dedicated splash screen is shown
        self.root.withdraw()
        center_window(self.root, self.APP_WIDTH, self.APP_HEIGHT)

        self.download_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        self.mode_var = tk.StringVar(value="video")
        self.quality_var = tk.StringVar(value="2160 (4K)")
        self.audio_fmt_var = tk.StringVar(value="mp3")
        self.playlist_var = tk.BooleanVar(value=False)

        self._yt_dlp = None
        self._missing_tools = []
        self._status_queue = []
        self._status_index = 0
        self._status_color = YELLOW
        self._cycle_job = None

        # Keep a reference, otherwise the image can be garbage collected
        self.icon_image = tk.PhotoImage(data=ICON_DATA)
        self.root.iconphoto(True, self.icon_image)

        self.setup_theme()

        steps = [
            ("loading interface...", self.build_ui, False),
            ("checking ffmpeg & deno...", self.check_tools, True),
            ("loading download engine...", import_yt_dlp, True),
        ]
        SplashScreen(self.root, self.icon_image, steps, on_done=self.reveal_main_window)

    def check_tools(self):
        self._missing_tools = [name for name in ("ffmpeg", "deno") if shutil.which(name) is None]

    def reveal_main_window(self):
        if self._missing_tools:
            self.status_label.config(text=f"Missing: {', '.join(self._missing_tools)}", fg=RED)
        center_window(self.root, self.APP_WIDTH, self.APP_HEIGHT)
        self.root.deiconify()
        # Apply dark title bar on Windows 10/11 once mapped
        try:
            self.root.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(self.root.winfo_id())
            ctypes.windll.dwmapi.DwmSetWindowAttribute(
                hwnd, 20, ctypes.byref(ctypes.c_int(1)), 4
            )
        except Exception:
            pass

    def setup_theme(self):
        self.root.configure(bg=BG)
        for option, value in {
            "*Background": BG,
            "*Foreground": TEXT,
            "*activeBackground": FIELD,
            "*activeForeground": ORANGE,
            "*selectColor": FIELD,
            "*highlightBackground": BG,
            "*highlightColor": ORANGE,
            "*TCombobox*Listbox.background": FIELD,
            "*TCombobox*Listbox.foreground": TEXT,
            "*TCombobox*Listbox.selectBackground": ORANGE,
            "*TCombobox*Listbox.selectForeground": BG,
        }.items():
            self.root.option_add(option, value)

        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure(
            "TCombobox",
            fieldbackground=FIELD,
            background=FIELD,
            foreground=TEXT,
            arrowcolor=ORANGE,
            bordercolor=FIELD,
            lightcolor=FIELD,
            darkcolor=FIELD,
        )
        style.map(
            "TCombobox",
            fieldbackground=[("disabled", PANEL), ("readonly", FIELD)],
            foreground=[("disabled", "#6f6d74"), ("readonly", TEXT)],
            arrowcolor=[("disabled", "#6f6d74")],
            selectbackground=[("readonly", FIELD)],
            selectforeground=[("readonly", TEXT)],
        )

    def make_button(self, parent, **kwargs):
        options = {
            "bg": FIELD,
            "fg": TEXT,
            "activebackground": PANEL,
            "activeforeground": ORANGE,
            "relief": "flat",
            "bd": 0,
            "cursor": "hand2",
            "padx": 10,
        }
        options.update(kwargs)
        return tk.Button(parent, **options)

    def build_ui(self):
        pad = {"padx": 14, "pady": 6}

        # URL input
        tk.Label(
            self.root,
            text="🎃 Video / Playlist URL:",
            font=("Segoe UI", 11, "bold"),
            fg=ORANGE,
        ).pack(anchor="w", **pad)
        url_frame = tk.Frame(self.root)
        url_frame.pack(fill="x", padx=14)
        self.url_entry = tk.Entry(
            url_frame,
            font=("Segoe UI", 10),
            bg=FIELD,
            fg=TEXT,
            insertbackground=ORANGE,
            relief="flat",
            highlightthickness=1,
            highlightbackground=FIELD,
        )
        self.url_entry.pack(side="left", fill="x", expand=True, ipady=4)
        self.make_button(url_frame, text="Paste", command=self.paste_url, width=8).pack(
            side="left", padx=(6, 0)
        )

        # Mode & Quality
        opts_frame = tk.LabelFrame(
            self.root,
            text="🦇 Download Options",
            font=("Segoe UI", 9, "bold"),
            bg=PANEL,
            fg=YELLOW,
            relief="flat",
            highlightthickness=1,
            highlightbackground=FIELD,
        )
        opts_frame.pack(fill="x", padx=14, pady=10)

        tk.Radiobutton(
            opts_frame,
            text="Video (MP4)",
            variable=self.mode_var,
            value="video",
            command=self.toggle_options,
            bg=PANEL,
            highlightthickness=0,
        ).grid(row=0, column=0, padx=10, pady=6, sticky="w")
        self.quality_box = ttk.Combobox(
            opts_frame,
            textvariable=self.quality_var,
            state="readonly",
            width=18,
            values=[
                "2160 (4K)",
                "1440 (2K)",
                "1080 (Full HD)",
                "720 (HD)",
                "480 (SD)",
                "360",
                "240",
                "144",
                "Best Available",
            ],
        )
        self.quality_box.grid(row=0, column=1, padx=6, pady=6)

        tk.Radiobutton(
            opts_frame,
            text="Audio Only",
            variable=self.mode_var,
            value="audio",
            command=self.toggle_options,
            bg=PANEL,
            highlightthickness=0,
        ).grid(row=1, column=0, padx=10, pady=6, sticky="w")
        self.audio_box = ttk.Combobox(
            opts_frame,
            textvariable=self.audio_fmt_var,
            state="disabled",
            width=18,
            values=["mp3", "m4a", "wav", "flac", "opus"],
        )
        self.audio_box.grid(row=1, column=1, padx=6, pady=6)

        tk.Checkbutton(
            opts_frame,
            text="Download entire playlist",
            variable=self.playlist_var,
            bg=PANEL,
            highlightthickness=0,
        ).grid(row=2, column=0, columnspan=2, padx=10, pady=(2, 8), sticky="w")

        # Output folder
        folder_frame = tk.Frame(self.root)
        folder_frame.pack(fill="x", padx=14, pady=4)
        self.folder_label = tk.Label(
            folder_frame, text=f"Save to: {self.download_dir}", fg=MUTED, anchor="w"
        )
        self.folder_label.pack(side="left", fill="x", expand=True)
        self.make_button(folder_frame, text="Browse...", command=self.choose_folder).pack(
            side="right"
        )

        # Candy Corn Progress & Status
        self.progress = CandyCornBar(self.root, height=18, block_width=84)
        self.progress.pack(fill="x", padx=14, pady=(10, 4))
        self.status_label = tk.Label(
            self.root, text="Ready.", font=("Segoe UI", 9), fg=YELLOW, anchor="w"
        )
        self.status_label.pack(fill="x", padx=14)

        # Download button
        self.dl_btn = tk.Button(
            self.root,
            text="🎃  Download",
            font=("Segoe UI", 11, "bold"),
            bg=ORANGE,
            fg=BG,
            activebackground=ORANGE_HOVER,
            activeforeground=BG,
            relief="flat",
            bd=0,
            cursor="hand2",
            command=self.start_download,
        )
        self.dl_btn.pack(fill="x", padx=14, pady=10, ipady=6)

    def _stop_cycle(self):
        if self._cycle_job is not None:
            self.root.after_cancel(self._cycle_job)
            self._cycle_job = None
        self._status_queue = []
        self._status_index = 0

    def _render_cycle_step(self):
        if not self._status_queue:
            return
        msg = self._status_queue[self._status_index % len(self._status_queue)]
        self.status_label.config(text=msg, fg=self._status_color)
        if len(self._status_queue) > 1:
            self._status_index += 1
            self._cycle_job = self.root.after(1100, self._render_cycle_step)

    def start_status_cycle(self, messages, color=YELLOW, use_bar=True):
        def _apply():
            self._stop_cycle()
            self._status_queue = list(messages) if messages else ["Ready."]
            self._status_index = 0
            self._status_color = color
            if use_bar:
                self.progress.start_loading()
            self._render_cycle_step()

        self.root.after(0, _apply)

    def paste_url(self):
        try:
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, self.root.clipboard_get().strip())
        except tk.TclError:
            pass

    def toggle_options(self):
        if self.mode_var.get() == "video":
            self.quality_box.config(state="readonly")
            self.audio_box.config(state="disabled")
        else:
            self.quality_box.config(state="disabled")
            self.audio_box.config(state="readonly")

    def choose_folder(self):
        folder = filedialog.askdirectory(initialdir=self.download_dir)
        if folder:
            self.download_dir = folder
            self.folder_label.config(text=f"Save to: {self.download_dir}")

    def set_status(self, text, color=YELLOW):
        def _apply():
            self._stop_cycle()
            self.status_label.config(text=text, fg=color)

        self.root.after(0, _apply)

    def set_progress(self, value):
        self.root.after(0, lambda: self.progress.set_progress(value))

    def progress_hook(self, d):
        if d["status"] == "downloading":
            total = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            downloaded = d.get("downloaded_bytes", 0)
            if total > 0:
                pct = downloaded / total * 100
                self.set_progress(pct)
                speed = d.get("_speed_str", "").strip()
                eta = d.get("_eta_str", "").strip()
                self.set_status(f"Downloading... {pct:.1f}%  ({speed} | ETA {eta})", YELLOW)
            else:
                self.start_status_cycle(
                    ["fetching stream size", "loading video chunks"], YELLOW, use_bar=True
                )
        elif d["status"] == "finished":
            self.progress.start_loading()
            self.start_status_cycle(
                ["loading ffmpeg", "merging streams", "converting media"], ORANGE, use_bar=True
            )

    def start_download(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Pumpkin Video Downloader", "Please paste a valid video or playlist URL.")
            return
        os.makedirs(self.download_dir, exist_ok=True)
        self.dl_btn.config(state="disabled", text="Downloading...")
        if self.playlist_var.get():
            tasks = ["fetching playlist info", "loading video entries", "fetching formats"]
        elif self.mode_var.get() == "audio":
            tasks = ["fetching video info", "loading audio stream", "fetching formats"]
        else:
            tasks = ["fetching video info", "fetching formats", "loading streams"]
        self.start_status_cycle(tasks, YELLOW, use_bar=True)
        threading.Thread(target=self.run_download, args=(url, tasks), daemon=True).start()

    def run_download(self, url, tasks):
        collector = ErrorCollector()
        outtmpl = (
            os.path.join(self.download_dir, "%(playlist_title)s", "%(playlist_index)02d - %(title)s.%(ext)s")
            if self.playlist_var.get()
            else os.path.join(self.download_dir, "%(title)s.%(ext)s")
        )
        ydl_opts = {
            "outtmpl": outtmpl,
            "noplaylist": not self.playlist_var.get(),
            "progress_hooks": [self.progress_hook],
            "logger": collector,
            "ignoreerrors": True,
            "quiet": True,
            "no_warnings": True,
        }
        if self.mode_var.get() == "video":
            q_label = self.quality_var.get()
            if q_label == "Best Available":
                fmt = "bestvideo+bestaudio/best"
            else:
                height = q_label.split()[0]
                fmt = (
                    f"bestvideo[height<={height}][ext=mp4]+bestaudio[ext=m4a]/"
                    f"bestvideo[height<={height}]+bestaudio/best[height<={height}]/best"
                )
            ydl_opts["format"] = fmt
            ydl_opts["merge_output_format"] = "mp4"
        else:
            audio_fmt = self.audio_fmt_var.get()
            ydl_opts["format"] = "bestaudio/best"
            ydl_opts["postprocessors"] = [
                {
                    "key": "FFmpegExtractAudio",
                    "preferredcodec": audio_fmt,
                    "preferredquality": "192",
                }
            ]
        try:
            if self._yt_dlp is None:
                self._yt_dlp = update_yt_dlp(lambda msg: self.start_status_cycle([msg]))
                self.start_status_cycle(tasks)
            with self._yt_dlp.YoutubeDL(ydl_opts) as ydl:
                ydl.download([url])
            if collector.errors and not self.playlist_var.get():
                self.root.after(0, self.progress.reset)
                self.set_status("Error during download.", RED)
                self.root.after(0, lambda: messagebox.showerror("Download Error", collector.errors[0]))
            else:
                self.set_progress(100)
                self.set_status("Done! Saved to folder.", GREEN)
        except Exception as e:
            self.root.after(0, self.progress.reset)
            self.set_status("Download failed.", RED)
            self.root.after(0, lambda err=str(e): messagebox.showerror("Error", err))
        finally:
            self.root.after(0, lambda: self.dl_btn.config(state="normal", text="🎃  Download"))


if __name__ == "__main__":
    root = tk.Tk()
    app = VideoDownloaderApp(root)
    root.mainloop()