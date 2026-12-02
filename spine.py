
"""
Speecify Clone - NO GRADIO VERSION
Runs on Windows with just Python - uses built-in tkinter for UI
Install only: pip install edge-tts

Run: python app.py
Double-click also works!
"""
import asyncio
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import os
import sys
import subprocess

def ensure_edge_tts():
    try:
        import edge_tts
        return True
    except ImportError:
        print("Installing edge-tts... please wait")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "edge-tts"])
        return True

async def do_tts(text, voice_id, rate, pitch, out):
    import edge_tts
    comm = edge_tts.Communicate(text, voice_id, rate=rate, pitch=pitch)
    await comm.save(out)
    return out

VOICES = {
    "Jenny - Warm Female (US)": "en-US-JennyNeural",
    "Aria - News Female (US)": "en-US-AriaNeural",
    "Guy - Warm Male (US)": "en-US-GuyNeural",
    "Davis - Deep Male (US)": "en-US-DavisNeural",
    "Sonia - British Female": "en-GB-SoniaNeural",
    "Ryan - British Male": "en-GB-RyanNeural",
    "Natasha - Aussie Female": "en-AU-NatashaNeural",
    "Emma - Emotional": "en-US-EmmaMultilingualNeural",
    "Andrew - Storyteller": "en-US-AndrewMultilingualNeural",
    "Eric - Narrator": "en-US-EricNeural",
}

class App:
    def __init__(self, root):
        root.title("Speecify Clone - Read Text In Your Voices")
        root.geometry("800x700")
        root.configure(bg="#111827")
        self.root = root
        style = ttk.Style()
        style.theme_use("clam")

        # Title
        tk.Label(root, text="🎙️ Speecify Clone", font=("Arial", 22, "bold"), bg="#111827", fg="white").pack(pady=10)
        tk.Label(root, text="Paste text -> Pick voice -> Generate MP3", bg="#111827", fg="#9CA3AF").pack()

        # Text box
        tk.Label(root, text="Text to read:", bg="#111827", fg="white", anchor="w").pack(fill="x", padx=20)
        self.txt = scrolledtext.ScrolledText(root, height=12, font=("Arial", 11), bg="white")
        self.txt.pack(fill="x", padx=20, pady=5)
        self.txt.insert("1.0", "Hello! This is your Speecify clone. Paste any book, script, or article here and I will read it in the voice you pick.")

        # Controls row
        frm = tk.Frame(root, bg="#111827")
        frm.pack(fill="x", padx=20, pady=10)

        tk.Label(frm, text="Voice:", bg="#111827", fg="white").grid(row=0, column=0, sticky="w")
        self.voice_var = tk.StringVar(value=list(VOICES.keys())[0])
        self.voice_combo = ttk.Combobox(frm, textvariable=self.voice_var, values=list(VOICES.keys()), width=35, state="readonly")
        self.voice_combo.grid(row=0, column=1, padx=5)

        tk.Label(frm, text="Speed:", bg="#111827", fg="white").grid(row=1, column=0, sticky="w", pady=8)
        self.speed_var = tk.StringVar(value="+0%")
        ttk.Combobox(frm, textvariable=self.speed_var, values=["-30%","-20%","-10%","+0%","+10%","+20%","+30%"], width=10, state="readonly").grid(row=1, column=1, sticky="w", padx=5)

        tk.Label(frm, text="Pitch:", bg="#111827", fg="white").grid(row=1, column=2, sticky="w", padx=10)
        self.pitch_var = tk.StringVar(value="+0Hz")
        ttk.Combobox(frm, textvariable=self.pitch_var, values=["-10Hz","-5Hz","+0Hz","+5Hz","+10Hz"], width=10, state="readonly").grid(row=1, column=3, sticky="w", padx=5)

        # Buttons
        btn_frm = tk.Frame(root, bg="#111827")
        btn_frm.pack(pady=10)
        tk.Button(btn_frm, text="📂 Open .txt / .pdf", command=self.open_file, bg="#374151", fg="white", font=("Arial", 11), padx=15, pady=8).pack(side="left", padx=5)
        tk.Button(btn_frm, text="🔊 GENERATE & PLAY", command=self.generate, bg="#8B5CF6", fg="white", font=("Arial", 12, "bold"), padx=20, pady=10).pack(side="left", padx=5)

        self.status = tk.Label(root, text="Ready. Click GENERATE.", bg="#111827", fg="#A78BFA", font=("Arial", 11))
        self.status.pack(pady=5)

        tk.Label(root, text="HOW TO GET YOUR OWN VOICE:\n1. Record 30 sec of you talking clearly on your phone\n2. Go to elevenlabs.io > Voice Lab > Instant Voice Clone\n3. Upload sample, copy Voice ID - or tell me and I'll add it to this app for you.", bg="#1F2937", fg="white", justify="left", font=("Arial", 10)).pack(fill="x", padx=20, pady=10)

        tk.Label(root, text="FIX IF YOU SEE 'No module named edge-tts':\nRun this in CMD:  pip install edge-tts", bg="#111827", fg="#FBBF24", font=("Arial", 10, "bold")).pack(pady=5)

    def open_file(self):
        path = filedialog.askopenfilename(filetypes=[("Text/PDF", "*.txt *.pdf"), ("All", "*.*")])
        if not path: return
        try:
            if path.lower().endswith(".pdf"):
                try:
                    import fitz
                    doc = fitz.open(path)
                    text = "\n".join([p.get_text() for p in doc])
                except ImportError:
                    messagebox.showinfo("Need PyMuPDF", "Run: pip install PyMuPDF")
                    return
            else:
                text = open(path, encoding="utf-8", errors="ignore").read()
            self.txt.delete("1.0", tk.END)
            self.txt.insert("1.0", text)
            self.status.config(text=f"Loaded: {path}")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def generate(self):
        text = self.txt.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Empty", "Paste some text first!")
            return
        # split long text - edge-tts limit
        if len(text) > 8000:
            text = text[:8000]
            messagebox.showinfo("Long text", "Trimmed to first 8000 chars for this demo. Split your book into chapters.")
        self.status.config(text="Generating... please wait...")
        threading.Thread(target=self._run, args=(text,), daemon=True).start()

    def _run(self, text):
        try:
            ensure_edge_tts()
            voice_id = VOICES[self.voice_var.get()]
            out = os.path.join(os.path.expanduser("~"), "Downloads", "speecify_output.mp3")
            asyncio.run(do_tts(text, voice_id, self.speed_var.get(), self.pitch_var.get(), out))
            self.root.after(0, lambda: self.status.config(text=f"Done! Saved to Downloads/speecify_output.mp3"))
            self.root.after(0, lambda: messagebox.showinfo("Done!", f"Saved to:\n{out}\n\nIt will open and play now."))
            os.startfile(out)
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"{e}\n\nFix: Run in CMD: pip install edge-tts"))
            self.root.after(0, lambda: self.status.config(text=f"Error: {e}"))

if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
