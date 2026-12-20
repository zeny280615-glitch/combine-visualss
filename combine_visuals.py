# -*- coding: utf-8 -*-
"""
Combine Visuals v1.0 — client-side overlay for Minecraft 1.21.11
Style: Pulse / Destra inspired. No memory reading, no packets — visuals only.
Deps: pip install pynput mss pygetwindow   (all optional-safe: works without them too)
Toggle UI: F9   |   Exit: F10
"""

import tkinter as tk
import time
import threading

# ---------- optional deps ----------
try:
    from pynput import keyboard, mouse
    HAS_INPUT = True
except ImportError:
    HAS_INPUT = False

try:
    import mss
    import pygetwindow as gw
    HAS_CAPTURE = True
except ImportError:
    HAS_CAPTURE = False

TITLE = "Combine Visuals"
ACCENT = "#00e5ff"
BG = "#0b0f14"

class CombineVisuals:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title(TITLE)
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-transparentcolor", BG)   # click-through visual
        self.root.attributes("-alpha", 0.95)
        self.root.geometry("300x260+40+40")

        self.start = time.time()
        self.visible = True
        self.fps = 0
        self.clicks = []        # (time, button) for CPS
        self.keys_down = set()
        self.keystrokes = []    # (key, press_time)

        self._build_ui()
        if HAS_INPUT:
            self._start_listeners()
        if HAS_CAPTURE:
            threading.Thread(target=self._fps_loop, daemon=True).start()
        self.root.after(16, self._tick)

    # ---------------- UI ----------------
    def _build_ui(self):
        self.lbl_title = tk.Label(self.root, text=TITLE, bg=BG, fg=ACCENT,
                                  font=("Consolas", 13, "bold"))
        self.lbl_title.pack(pady=(6, 0))

        self.lbl_fps = tk.Label(self.root, text="FPS: --", bg=BG, fg="white",
                                font=("Consolas", 16, "bold"))
        self.lbl_fps.pack()

        self.lbl_cps = tk.Label(self.root, text="CPS: 0", bg=BG, fg=ACCENT,
                                font=("Consolas", 11))
        self.lbl_cps.pack()

        self.lbl_time = tk.Label(self.root, text="00:00:00", bg=BG, fg="#888888",
                                 font=("Consolas", 10))
        self.lbl_time.pack(pady=(2, 6))

        self.keys_frame = tk.Frame(self.root, bg=BG)
        self.keys_frame.pack()
        self.key_labels = {}
        layout = [("W", 0, 1), ("A", 1, 0), ("S", 1, 1), ("D", 1, 2), ("SPACE", 2, 1)]
        for k, r, c in layout:
            lbl = tk.Label(self.keys_frame, text=k if k != "SPACE" else "␣",
                           bg="#161c24", fg="#555555", font=("Consolas", 10, "bold"),
                           width=6 if k != "SPACE" else 20, padx=4, pady=3)
            lbl.grid(row=r, column=c, padx=2, pady=2)
            self.key_labels[k] = lbl

        self.lbl_toggle = tk.Label(self.root, text="F9 — скрыть/показать | F10 — выход",
                                   bg=BG, fg="#444444", font=("Consolas", 8))
        self.lbl_toggle.pack(side="bottom", pady=4)

    # ---------------- input ----------------
    def _start_listeners(self):
        def on_press(key):
            try:
                k = key.char.upper()
            except AttributeError:
                k = str(key).replace("Key.", "").upper()
            if k == "F9":
                self.visible = not self.visible
                self.root.attributes("-alpha", 0.95 if self.visible else 0.0)
                return
            if k == "F10":
                self.root.destroy()
                return
            self.keys_down.add(k)
            self.keystrokes.append((k, time.time()))

        def on_release(key):
            try:
                k = key.char.upper()
            except AttributeError:
                k = str(key).replace("Key.", "").upper()
            self.keys_down.discard(k)

        def on_click(x, y, button, pressed):
            if pressed:
                self.clicks.append(time.time())

        keyboard.Listener(on_press=on_press, on_release=on_release).start()
        mouse.Listener(on_click=on_click).start()

    # ---------------- fps via screen capture ----------------
    def _fps_loop(self):
        sct = mss.mss()
        while True:
            wins = [w for w in gw.getAllTitles() if "minecraft" in w.lower()]
            if not wins:
                time.sleep(1)
                continue
            try:
                w = gw.getWindowsWithTitle(wins[0])[0]
                region = {"left": w.left + 8, "top": w.top + 30,
                          "width": min(320, max(50, w.width - 16)),
                          "height": min(180, max(50, w.height - 40))}
                frames = 0
                t0 = time.time()
                while time.time() - t0 < 1.0:
                    sct.grab(region)
                    frames += 1
                self.fps = frames
            except Exception:
                time.sleep(1)

    # ---------------- update loop ----------------
    def _tick(self):
        now = time.time()

        # CPS (both buttons, 1s window)
        self.clicks = [t for t in self.clicks if now - t < 1.0]
        self.lbl_cps.config(text=f"CPS: {len(self.clicks)}")

        # FPS
        self.lbl_fps.config(text=f"FPS: {self.fps}" if HAS_CAPTURE else "FPS: n/a (pip install mss pygetwindow)")

        # session time
        s = int(now - self.start)
        self.lbl_time.config(text=f"{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}")

        # key highlight
        for k, lbl in self.key_labels.items():
            active = (k in self.keys_down) or (k == "SPACE" and "SPACE" in self.keys_down)
            lbl.config(bg=ACCENT if active else "#161c24",
                       fg="#0b0f14" if active else "#555555")

        self.root.after(60, self._tick)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    CombineVisuals().run()
