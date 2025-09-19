"""Minimal GUI for the simplified cleaner project.

Usage:
  python -m cfc.gui  (or use console script cleaner-gui if installed)
"""
from __future__ import annotations
import customtkinter as ctk
from tkinter import filedialog
import threading, queue
from send2trash import send2trash
from .scanner import scan
from . import get_version

class CleanerApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(f"Cleaner {get_version()}")
        self.geometry("760x520")
        self.dir_var = ctk.StringVar()
        # Top controls
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(top, text="Directory:").pack(side="left")
        self.entry = ctk.CTkEntry(top, textvariable=self.dir_var, width=420)
        self.entry.pack(side="left", padx=6)
        ctk.CTkButton(top, text="Browse", command=self._choose).pack(side="left")
        self.scan_btn = ctk.CTkButton(top, text="Scan", command=self._start)
        self.scan_btn.pack(side="left", padx=6)
        self.del_btn = ctk.CTkButton(top, text="Delete Selected", command=self._delete, state="disabled")
        self.del_btn.pack(side="left")
        # Output area
        self.out = ctk.CTkTextbox(self, wrap="none")
        self.out.pack(fill="both", expand=True, padx=10, pady=(0,10))
        # Status bar
        self.status_var = ctk.StringVar(value="Ready")
        ctk.CTkLabel(self, textvariable=self.status_var).pack(fill="x", padx=10, pady=(0,10))
        # Internal runtime state
        self._queue: queue.Queue | None = None
        self._thread: threading.Thread | None = None

    # ---- Actions ----
    def _choose(self):
        d = filedialog.askdirectory()
        if d:
            self.dir_var.set(d)

    def _start(self):
        if self._thread and self._thread.is_alive():
            return
        path = self.dir_var.get().strip()
        if not path:
            return
        self.status_var.set("Scanning...")
        self.out.delete("1.0", "end")
        self.del_btn.configure(state="disabled")
        self._queue = queue.Queue()

        def worker():
            for f in scan(path):
                self._queue.put(f)
            self._queue.put(None)

        self._thread = threading.Thread(target=worker, daemon=True)
        self._thread.start()
        self.after(120, self._poll)

    def _poll(self):
        if not self._queue:
            return
        try:
            while True:
                item = self._queue.get_nowait()
                if item is None:
                    self.status_var.set("Done")
                    if int(self.out.index('end-1c').split('.')[0]) > 1:
                        self.del_btn.configure(state="normal")
                    return
                self.out.insert("end", f"{item.path}\t{item.kind}\t{item.reason}\n")
        except queue.Empty:
            self.after(150, self._poll)

    def _delete(self):
        sel = self.out.get("sel.first", "sel.last") if self.out.tag_ranges("sel") else ""
        if not sel:
            return
        lines = self.out.get("1.0", "end").strip().splitlines()
        kept = []
        for ln in lines:
            if sel in ln:
                file_path = ln.split('\t')[0]
                try:
                    send2trash(file_path)
                except Exception:
                    pass
            else:
                kept.append(ln)
        self.out.delete("1.0", "end")
        if kept:
            self.out.insert("end", "\n".join(kept) + "\n")

def main():  # entry point
    app = CleanerApp()
    app.mainloop()

__all__ = ["CleanerApp", "main"]

if __name__ == "__main__":  # support direct module execution
    main()
