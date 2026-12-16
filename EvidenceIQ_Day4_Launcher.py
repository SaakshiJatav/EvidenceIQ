"""EvidenceIQ Day 4 launcher: enter Groq key in a private UI, not the terminal.

No additional packages required; uses standard-library tkinter and subprocess.
No API key is written to disk, terminal, command arguments, or a file.
"""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MODULE = ROOT / "src" / "cloud_generate.py"


def main() -> int:
    if not MODULE.is_file():
        print("ERROR: Put EvidenceIQ_Day4_Launcher.py inside your EXISTING EvidenceIQ folder.")
        print("Expected to find src/cloud_generate.py beside it. No files were changed.")
        return 1

    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        print("ERROR: Python tkinter is missing. No files were changed.")
        return 1

    selected = [None]
    window = tk.Tk()
    window.title("EvidenceIQ Day 4 - Secure Groq Key")
    window.geometry("590x245")
    window.resizable(False, False)
    window.configure(padx=20, pady=17)

    tk.Label(
        window,
        text="Paste your EXISTING full Groq API key into the box below.",
        font=("Segoe UI", 11, "bold"),
        anchor="w",
    ).pack(fill="x", pady=(0, 10))
    tk.Label(
        window,
        text="Copy the key from Notepad/Groq, return here, click the box, then Ctrl+V.\n"
             "Do NOT paste it into ChatGPT, VS Code, or a code file.",
        justify="left", anchor="w", font=("Segoe UI", 9)
    ).pack(fill="x", pady=(0, 9))

    field = tk.Entry(window, show="*", font=("Consolas", 12), width=60)
    field.pack(fill="x", ipady=5)
    status_var = tk.StringVar(value="Key not entered yet.")
    tk.Label(window, textvariable=status_var, anchor="w", fg="#555555").pack(fill="x", pady=(6, 10))

    def update_status(*_args):
        value = field.get().strip()
        if not value:
            status_var.set("Key not entered yet.")
        elif value.startswith("gsk_") and len(value) >= 25:
            status_var.set(f"Full-looking Groq key detected ({len(value)} characters).")
        else:
            status_var.set(f"Not a full Groq key ({len(value)} characters). Recopy the entire gsk_ key.")

    field.bind("<KeyRelease>", update_status)
    field.bind("<<Paste>>", update_status)

    def run():
        key = field.get().strip()
        if not key.startswith("gsk_") or len(key) < 25 or any(ch.isspace() for ch in key):
            messagebox.showerror(
                "Invalid or incomplete key",
                "The entry does not look like a complete Groq key.\n"
                "Please select the entire key in Notepad, Ctrl+C, and paste into this box."
            )
            return
        selected[0] = key
        field.delete(0, tk.END)
        window.destroy()

    def cancel():
        field.delete(0, tk.END)
        window.destroy()

    row = tk.Frame(window)
    row.pack(anchor="e", pady=3)
    tk.Button(row, text="Cancel", command=cancel, padx=12).pack(side="left", padx=(0, 10))
    tk.Button(row, text="Run Day 4", command=run, padx=16).pack(side="left")
    window.protocol("WM_DELETE_WINDOW", cancel)
    field.focus_set()
    window.mainloop()

    key = selected[0]
    if key is None:
        print("Cancelled; no tests or changes performed.")
        return 0

    child_env = os.environ.copy()
    child_env["GROQ_API_KEY"] = key
    selected[0] = None  # Do not keep another reference in UI state.

    commands = [
        ("GROQ CONNECTION", [sys.executable, "-m", "src.cloud_generate", "check"]),
        ("SOURCED QUESTION", [sys.executable, "-m", "src.cloud_generate", "ask", "What are the four functions of the NIST AI Risk Management Framework?"]),
        ("UNSUPPORTED QUESTION", [sys.executable, "-m", "src.cloud_generate", "ask", "Who won the 2025 FIFA World Cup?"]),
        ("AUTOMATED TESTS", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
    ]
    try:
        for label, command in commands:
            print(f"\n===== {label} =====", flush=True)
            result = subprocess.run(command, cwd=ROOT, env=child_env, check=False)
            if result.returncode != 0:
                print(f"\nStopped at {label} (exit {result.returncode}).")
                print("Do not create another key or repeat Day 1-3. Share only the error text, NEVER the secret key.")
                return result.returncode
        print("\nDAY 4 CHECKS FINISHED. Verify generated answer and citations above.")
        return 0
    finally:
        child_env.pop("GROQ_API_KEY", None)
        key = None


if __name__ == "__main__":
    raise SystemExit(main())
