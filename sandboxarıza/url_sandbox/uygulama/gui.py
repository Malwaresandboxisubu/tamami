import tkinter as tk
from tkinter import ttk, messagebox

# 🎨 RENKLER (Kaspersky tarzı)
BG_DARK = "#121212"
BG_PANEL = "#1e1e1e"
GREEN = "#00c853"
TEXT_WHITE = "#e0e0e0"
TEXT_GRAY = "#9e9e9e"

# 🔤 FONTLAR (SADE – TEK TİP)
FONT_MAIN = ("Segoe UI", 10)
FONT_TITLE = ("Segoe UI", 18, "bold")
FONT_BUTTON = ("Segoe UI", 11)
FONT_RESULT = ("Segoe UI", 10)


class SandboxGUI:
    def __init__(self, on_start_callback):
        self.on_start_callback = on_start_callback
        self.scan_mode = "safe"

        self.root = tk.Tk()
        self.root.title("URL Sandbox Security")
        self.root.geometry("900x600")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(False, False)

        self._setup_style()
        self._build_ui()

    # ================= STYLE =================
    def _setup_style(self):
        style = ttk.Style()
        style.theme_use("default")

        style.configure("TFrame", background=BG_PANEL)
        style.configure("TLabel", background=BG_PANEL, foreground=TEXT_WHITE, font=FONT_MAIN)

        style.configure(
            "Title.TLabel",
            background=BG_DARK,
            foreground=GREEN,
            font=FONT_TITLE
        )

        style.configure(
            "Green.TButton",
            background=GREEN,
            foreground="black",
            font=FONT_BUTTON,
            padding=6
        )

        style.configure("TNotebook", background=BG_DARK)
        style.configure(
            "TNotebook.Tab",
            background=BG_PANEL,
            foreground=TEXT_WHITE,
            font=FONT_MAIN,
            padding=(12, 6)
        )

        style.map("TNotebook.Tab", background=[("selected", BG_DARK)])

    # ================= UI =================
    def _build_ui(self):
        ttk.Label(
            self.root,
            text="URL Sandbox Security",
            style="Title.TLabel"
        ).pack(pady=12)

        self.status_var = tk.StringVar(value="Hazır")
        ttk.Label(
            self.root,
            textvariable=self.status_var,
            foreground=TEXT_GRAY,
            background=BG_DARK,
            font=FONT_MAIN
        ).pack()

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_safe_tab()
        self._build_connected_tab()
        self._build_history_tab()

    # ================= SAFE TAB =================
    def _build_safe_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Güvenli Analiz")

        self.safe_url = ttk.Entry(frame, width=80)
        self.safe_url.pack(pady=10)

        ttk.Button(
            frame,
            text="Güvenli Analizi Başlat",
            style="Green.TButton",
            command=lambda: self._start("safe")
        ).pack()

        self.safe_result = self._create_result_box(frame)

    # ================= CONNECTED TAB =================
    def _build_connected_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Bağlantılı Analiz")

        self.conn_url = ttk.Entry(frame, width=80)
        self.conn_url.pack(pady=10)

        ttk.Button(
            frame,
            text="Sandbox Analizi Başlat",
            style="Green.TButton",
            command=lambda: self._start("connected")
        ).pack()

        self.conn_result = self._create_result_box(frame)

    # ================= HISTORY TAB =================
    def _build_history_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Analiz Geçmişi")

        ttk.Button(
            frame,
            text="Geçmişi Yenile",
            style="Green.TButton",
            command=self.show_history
        ).pack(pady=10)

        self.history_result = self._create_result_box(frame)

    # ================= HELPERS =================
    def _create_result_box(self, parent):
        text = tk.Text(
            parent,
            bg="#0d0d0d",
            fg=TEXT_WHITE,
            insertbackground=TEXT_WHITE,
            font=FONT_RESULT,
            state="disabled",
            wrap="word",
            relief="flat"
        )
        text.pack(fill="both", expand=True, padx=10, pady=10)
        return text

    def _start(self, mode):
        url = self.safe_url.get().strip() if mode == "safe" else self.conn_url.get().strip()
        if not url:
            messagebox.showwarning("Uyarı", "Lütfen bir URL girin.")
            return

        self.scan_mode = mode
        self.clear_results()
        self.on_start_callback(url)

    def get_scan_mode(self):
        return self.scan_mode

    def append_result(self, text):
        idx = self.notebook.index(self.notebook.select())
        box = [self.safe_result, self.conn_result, self.history_result][idx]

        box.config(state="normal")
        box.insert("end", text + "\n")
        box.see("end")
        box.config(state="disabled")

    def clear_results(self):
        for box in [self.safe_result, self.conn_result, self.history_result]:
            box.config(state="normal")
            box.delete("1.0", "end")
            box.config(state="disabled")

    def show_history(self):
        from .database import get_analysis_history

        self.history_result.config(state="normal")
        self.history_result.delete("1.0", "end")

        history = get_analysis_history()
        if not history:
            self.history_result.insert("end", "Kayıt bulunamadı.\n")
        else:
            for row in history:
                self.history_result.insert(
                    "end",
                    f"[{row[0]}] {row[1]} | Mod: {row[2]} | "
                    f"Statik: {row[3]} | AI: {row[4]} ({row[5]}) | {row[6]}\n\n"
                )

        self.history_result.config(state="disabled")

    def run(self):
        self.root.mainloop()
