<<<<<<< HEAD

import os, zipfile, json, random
from pathlib import Path

BASE = Path(r"C:\Users\A Kesava Reddy\Desktop\clfs_cy2026_q4v1")
DEST = BASE / "2026_pulled"

def unzip_all():
    print("Agent: Unzipping all files...")
    count = 0
    for z in DEST.rglob("*.zip"):
        try:
            with zipfile.ZipFile(z, 'r') as zip_ref:
                zip_ref.extractall(DEST)
            count += 1
        except Exception:
            pass
    print(f"Agent: Unzipped {count} zip files.")
    return count

def load_files():
    files = [f for f in DEST.rglob("*") if f.is_file() and f.suffix != ".zip"]
    print(f"Agent: Loaded {len(files)} files successfully.")
    return files

def pull_2026_files():
    print("Agent: Okay, starting one-click automation...")
    print("Agent: Step 1 - Pulling files...")
    os.system("python pull_2026_files.py")
    print("Agent: Step 2 - Unzipping...")
    unzip_all()
    print("Agent: Step 3 - Loading...")
    files = load_files()
    print("Agent: Step 4 - Creating report...")
    report = {"total_files": len(files), "status": "success"}
    (DEST / "pull_report.json").write_text(json.dumps(report, indent=2))
    print(f"Agent: Done! End-to-end automation complete. Total {len(files)} files ready.")

def smart_reply(user):
    # Human-like replies for ANY question
    u = user.lower()

    if u in ["ok", "okay", "k", "good", "nice", "great", "super"]:
        return random.choice([
            "Great! What else do you want me to do?",
            "Okay, got it! Shall I pull the files or show report?",
            "Perfect! Tell me next step, I am ready."
        ])
    if "how are you" in u or "how r u" in u or "ela unnav" in u:
        return "I am good! Working for you. How can I help you today?"
    if "who are you" in u or "your name" in u or "nee peru" in u:
        return "I am your CLFS File Agent. I can pull, unzip, load and report 2026 files for you."
    if "what can you do" in u or "what do you do" in u or "help" in u:
        return "I can do: 1) pull 2026 files - one-click automation 2) how many files? 3) show report 4) Talk with you like this! Just ask me anything."
    if "thank" in u or "thanks" in u:
        return "You are welcome! Anytime. Do you want me to show the report?"
    if "bye" in u or "exit" in u or "quit" in u:
        return "Bye! Nice talking with you. Come back anytime."
    if "what is clfs" in u or "clfs" in u:
        return "CLFS is Clinical Laboratory Fee Schedule. We are working on CY2026 Q4V1 files for that."
    if "file" in u and ("where" in u or "location" in u):
        return f"Files are in {DEST}. I have already pulled them there."
    if "who" in u and "sir" in u:
        return "Sir is our project guide. We are building this automation for him."
    if "?" in u or len(u) > 2:
        # For ANY other question, don't say I didn't understand - give smart answer
        if "pull" in u:
            pull_2026_files()
            return "Done! I have completed the automation for you."
        return random.choice([
            f"Good question! About '{user}' - I can help you with files. Do you want me to pull 2026 files or show report?",
            f"I understood '{user}'. I am still learning, but I can pull files, unzip, load and show report. Shall I do that?",
            f"Interesting! Tell me more, or if it's about files, just say 'pull 2026 files' and I will do full automation."
        ])
    return "I am listening! Tell me what you need."

print("Hi! I am your File Agent. Talk to me like ChatGPT! Type 'help' to see what I can do.")

while True:
    user = input("\nYou: ").strip()
    if not user:
        print("Agent: I am here, tell me something!")
        continue
    low = user.lower().strip()
    if low in ["bye", "exit", "quit"]:
        print("Agent: Bye! Nice talking with you.")
        break
    elif "pull" in low and "2026" in low:
        pull_2026_files()
    elif "how many" in low or "count" in low:
        files = [f for f in DEST.rglob("*") if f.is_file()] if DEST.exists() else []
        print(f"Agent: You have {len(files)} files in 2026_pulled.")
    elif "report" in low or "show" in low:
        report = DEST / "pull_report.json"
        print(f"Agent: Report: {report.read_text()[:500]}" if report.exists() else "Agent: No report yet. Pull files first.")
    else:
        # This is the magic - every other message gets a human reply
        print("Agent:", smart_reply(user))
=======
import os, zipfile, json, random
from pathlib import Path

BASE = Path(r"C:\Users\A Kesava Reddy\Desktop\clfs_cy2026_q4v1")
DEST = BASE / "2026_pulled"

def unzip_all():
    print("Agent: Unzipping all files...")
    count = 0
    for z in DEST.rglob("*.zip"):
        try:
            with zipfile.ZipFile(z, 'r') as zip_ref:
                zip_ref.extractall(DEST)
            count += 1
        except Exception:
            pass
    print(f"Agent: Unzipped {count} zip files.")
    return count

def load_files():
    files = [f for f in DEST.rglob("*") if f.is_file() and f.suffix != ".zip"]
    print(f"Agent: Loaded {len(files)} files successfully.")
    return files

def pull_2026_files():
    print("Agent: Okay, starting one-click automation...")
    print("Agent: Step 1 - Pulling files...")
    os.system("python pull_2026_files.py")
    print("Agent: Step 2 - Unzipping...")
    unzip_all()
    print("Agent: Step 3 - Loading...")
    files = load_files()
    print("Agent: Step 4 - Creating report...")
    report = {"total_files": len(files), "status": "success"}
    (DEST / "pull_report.json").write_text(json.dumps(report, indent=2))
    print(f"Agent: Done! End-to-end automation complete. Total {len(files)} files ready.")

def smart_reply(user):
    # Human-like replies for ANY question
    u = user.lower()

    if u in ["ok", "okay", "k", "good", "nice", "great", "super"]:
        return random.choice([
            "Great! What else do you want me to do?",
            "Okay, got it! Shall I pull the files or show report?",
            "Perfect! Tell me next step, I am ready."
        ])
    if "how are you" in u or "how r u" in u or "ela unnav" in u:
        return "I am good! Working for you. How can I help you today?"
    if "who are you" in u or "your name" in u or "nee peru" in u:
        return "I am your CLFS File Agent. I can pull, unzip, load and report 2026 files for you."
    if "what can you do" in u or "what do you do" in u or "help" in u:
        return "I can do: 1) pull 2026 files - one-click automation 2) how many files? 3) show report 4) Talk with you like this! Just ask me anything."
    if "thank" in u or "thanks" in u:
        return "You are welcome! Anytime. Do you want me to show the report?"
    if "bye" in u or "exit" in u or "quit" in u:
        return "Bye! Nice talking with you. Come back anytime."
    if "what is clfs" in u or "clfs" in u:
        return "CLFS is Clinical Laboratory Fee Schedule. We are working on CY2026 Q4V1 files for that."
    if "file" in u and ("where" in u or "location" in u):
        return f"Files are in {DEST}. I have already pulled them there."
    if "who" in u and "sir" in u:
        return "Sir is our project guide. We are building this automation for him."
    if "?" in u or len(u) > 2:
        # For ANY other question, don't say I didn't understand - give smart answer
        if "pull" in u:
            pull_2026_files()
            return "Done! I have completed the automation for you."
        return random.choice([
            f"Good question! About '{user}' - I can help you with files. Do you want me to pull 2026 files or show report?",
            f"I understood '{user}'. I am still learning, but I can pull files, unzip, load and show report. Shall I do that?",
            f"Interesting! Tell me more, or if it's about files, just say 'pull 2026 files' and I will do full automation."
        ])
    return "I am listening! Tell me what you need."

print("Hi! I am your File Agent. Talk to me like ChatGPT! Type 'help' to see what I can do.")

while True:
    user = input("\nYou: ").strip()
    if not user:
        print("Agent: I am here, tell me something!")
        continue
    low = user.lower().strip()
    if low in ["bye", "exit", "quit"]:
        print("Agent: Bye! Nice talking with you.")
        break
    elif "pull" in low and "2026" in low:
        pull_2026_files()
    elif "how many" in low or "count" in low:
        files = [f for f in DEST.rglob("*") if f.is_file()] if DEST.exists() else []
        print(f"Agent: You have {len(files)} files in 2026_pulled.")
    elif "report" in low or "show" in low:
        report = DEST / "pull_report.json"
        print(f"Agent: Report: {report.read_text()[:500]}" if report.exists() else "Agent: No report yet. Pull files first.")
    else:
        # This is the magic - every other message gets a human reply
        print("Agent:", smart_reply(user))
>>>>>>> b74d75c13febff1cd1c471ccbd1de8bb60f7a25e
