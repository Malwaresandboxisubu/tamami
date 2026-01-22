import threading
import requests
import subprocess
import os
import time
import tkinter as tk
from tkinter import ttk, messagebox
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

# =========================
# CRAWLER
# =========================
def crawl(url, max_depth=1, visited=None):
    if visited is None:
        visited = set()

    if max_depth == 0 or url in visited:
        return visited

    visited.add(url)
    try:
        r = requests.get(url, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")
        for a in soup.find_all("a", href=True):
            link = urljoin(url, a["href"])
            if link not in visited:
                crawl(link, max_depth - 1, visited)
    except Exception as e:
        print(f"Crawl hata: {e}")

    return visited


# =========================
# STATIC URL ANALYSIS
# =========================
def analyze_url(url):
    result = {
        "url": url,
        "script_count": 0,
        "suspicious_keywords": []
    }

    try:
        r = requests.get(url, timeout=5)
        soup = BeautifulSoup(r.text, "html.parser")

        scripts = soup.find_all("script")
        result["script_count"] = len(scripts)

        for a in soup.find_all("a", href=True):
            if "phish" in a["href"] or "malware" in a["href"]:
                result["suspicious_keywords"].append(a["href"])

    except Exception as e:
        result["error"] = str(e)

    return result


# =========================
# DOCKER SANDBOX RUNNER
# =========================
def run_in_sandbox(url):
    """
    Docker sandbox çalıştırır (container hazır varsayılır)
    """
    try:
        cmd = ["docker", "run", "--rm", "url-sandbox", url]
        proc = subprocess.run(
            cmd, capture_output=True, text=True, timeout=15
        )
        return proc.stdout
    except Exception as e:
        return f"Sandbox hata: {e}"


# =========================
# GUI
# =========================
class SandboxGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("URL Sandbox")
        self.root.geometry("650x450")

        ttk.Label(
            self.root,
            text="URL Sandbox Analiz Aracı",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        frame = ttk.Frame(self.root)
        frame.pack(pady=5)

        ttk.Label(frame, text="URL:").grid(row=0, column=0, padx=5)
        self.url_entry = ttk.Entry(frame, width=50)
        self.url_entry.grid(row=0, column=1, padx=5)

        ttk.Button(
            self.root,
            text="Crawl + Analyze",
            command=self.start_thread
        ).pack(pady=10)

        self.output = tk.Text(self.root, height=15, state="disabled")
        self.output.pack(fill="both", expand=True, padx=10, pady=10)

    def log(self, text):
        self.output.config(state="normal")
        self.output.insert("end", text + "\n")
        self.output.see("end")
        self.output.config(state="disabled")

    def start_thread(self):
        url = self.url_entry.get().strip()
        if not url:
            messagebox.showwarning("Uyarı", "URL giriniz")
            return

        t = threading.Thread(target=self.run_pipeline, args=(url,))
        t.start()

    def run_pipeline(self, url):
        self.log(f"[+] Crawling başladı: {url}")
        links = crawl(url, max_depth=2)
        self.log(f"[+] {len(links)} link bulundu")

        for link in links:
            self.log(f"[>] Analiz: {link}")
            analysis = analyze_url(link)
            self.log(f"    Script sayısı: {analysis.get('script_count')}")

        self.log("[✓] İşlem tamamlandı")

    def run(self):
        self.root.mainloop()


# =========================
# MAIN
# =========================
if __name__ == "__main__":
    app = SandboxGUI()
    app.run()
