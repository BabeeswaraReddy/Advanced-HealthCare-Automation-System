import os, shutil, zipfile, json
from pathlib import Path

BASE = Path(r"C:\Users\A Kesava Reddy\Desktop\clfs_cy2026_q4v1")
DEST = BASE / "2026_pulled"

def pull_2026_files():
    print("Agent: Okay, pulling all 2026 files now...")
    os.system("python pull_2026_files.py")
    print("Agent: Done! Check 2026_pulled folder.")

def count_files():
    if not DEST.exists():
        return "No files pulled yet."
    files = [f for f in DEST.rglob("*") if f.is_file()]
    return f"You have {len(files)} files in 2026_pulled."

def show_report():
    report = DEST / "pull_report.json"
    if report.exists():
        return f"Report: {report.read_text()[:500]}"
    return "No report yet. Pull files first."

print("Hi! I am your File Agent. Type 'help' to see what I can do.")
print("Try: pull 2026 files")

while True:
    user = input("\nYou: ").lower().strip()
    if user in ["hi", "hello", "hey"]:
        print("Agent: Hi! Ask me to pull 2026 files.")
    elif "pull" in user and "2026" in user:
        pull_2026_files()
    elif "how many" in user or "count" in user:
        print("Agent:", count_files())
    elif "report" in user or "show" in user:
        print("Agent:", show_report())
    elif user == "help":
        print("Agent: I can do: pull 2026 files, how many files?, show report")
    elif user in ["bye", "exit", "quit"]:
        print("Agent: Bye!")
        break
    else:
        print("Agent: I didn't understand. Try: pull 2026 files")