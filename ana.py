import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import pandas as pd
import pywhatkit as kit
import time
import os

# ---------------- GLOBAL STATE ----------------
excel_file = ""
image_path = ""
stop_flag = False

# ---------------- LOGIN ----------------
VALID_USER = "admin"
VALID_PASS = "1234"

def attempt_login():
    if user_entry.get() == VALID_USER and pass_entry.get() == VALID_PASS:
        login_frame.pack_forget()
        app_frame.pack(fill="both", expand=True)
    else:
        messagebox.showerror("Login Failed", "Invalid credentials")

# ---------------- FILE PICKERS ----------------
def select_excel():
    global excel_file
    excel_file = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx")])
    excel_label.config(text=os.path.basename(excel_file) if excel_file else "No file selected")

def select_image():
    global image_path
    image_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.png")])
    image_label.config(text=os.path.basename(image_path) if image_path else "No image selected")

# ---------------- SENDER (THREAD) ----------------
def send_worker():
    global stop_flag
    try:
        if not excel_file or not image_path:
            messagebox.showerror("Error", "Select Excel & Image!")
            return

        df = pd.read_excel(excel_file)
        if 'number' not in df.columns:
            messagebox.showerror("Error", "Excel must contain 'number' column")
            return

        caption = caption_text.get("1.0", tk.END).strip()
        numbers = ["+91" + str(n) for n in df['number']]

        total = len(numbers)
        sent = 0

        progress['maximum'] = total
        progress['value'] = 0

        delay = int(delay_entry.get() or "30")
        batch_size = int(batch_entry.get() or "20")
        break_time = int(break_entry.get() or "300")

        log("Starting...")

        for i, num in enumerate(numbers, start=1):
            if stop_flag:
                log("Stopped by user.")
                break

            try:
                kit.sendwhats_image(
                    receiver=num,
                    img_path=image_path,
                    caption=caption,
                    wait_time=25
                )
                sent += 1
                log(f"✔ Sent to {num}")
            except Exception as e:
                log(f"✖ Failed {num} | {e}")

            progress['value'] = i
            percent = int((i/total)*100)
            percent_label.config(text=f"{percent}%")
            root.update_idletasks()

            time.sleep(delay)

            if i % batch_size == 0 and i != total:
                log("⏸ Cooling down (anti-ban)...")
                for t in range(break_time, 0, -1):
                    if stop_flag: break
                    status_label.config(text=f"Break: {t}s")
                    root.update_idletasks()
                    time.sleep(1)
                status_label.config(text="Resuming...")

        log(f"Done. Sent: {sent}/{total}")
        messagebox.showinfo("Finished", f"Completed.\nSent: {sent}/{total}")

    except Exception as e:
        messagebox.showerror("Error", str(e))

def start_sending():
    global stop_flag
    stop_flag = False
    threading.Thread(target=send_worker, daemon=True).start()

def stop_sending():
    global stop_flag
    stop_flag = True

# ---------------- LOG ----------------
def log(msg):
    log_box.insert(tk.END, msg + "\n")
    log_box.see(tk.END)

# ---------------- UI ----------------
root = tk.Tk()
root.title("COREBINDERZ - WhatsApp Sender")
root.geometry("620x600")
root.configure(bg="#0f172a")

# -------- LOGIN FRAME --------
login_frame = tk.Frame(root, bg="#0f172a")
login_frame.pack(fill="both", expand=True)

tk.Label(login_frame, text="COREBINDERZ", font=("Arial", 22, "bold"),
         bg="#0f172a", fg="#22c55e").pack(pady=20)

tk.Label(login_frame, text="Login", bg="#0f172a", fg="white").pack()

user_entry = tk.Entry(login_frame, width=30)
user_entry.pack(pady=5)
user_entry.insert(0, "admin")

pass_entry = tk.Entry(login_frame, width=30, show="*")
pass_entry.pack(pady=5)
pass_entry.insert(0, "1234")

tk.Button(login_frame, text="Login", command=attempt_login,
          bg="#22c55e", fg="black", width=20).pack(pady=15)

# -------- APP FRAME --------
app_frame = tk.Frame(root, bg="#0f172a")

header = tk.Label(app_frame, text="COREBINDERZ", font=("Arial", 20, "bold"),
                  bg="#0f172a", fg="#22c55e")
header.pack(pady=10)

card = tk.Frame(app_frame, bg="#1e293b", padx=15, pady=15)
card.pack(padx=15, pady=10, fill="both", expand=True)

# File pickers
tk.Button(card, text="📊 Select Excel", command=select_excel,
          bg="#22c55e", fg="black", width=22).grid(row=0, column=0, pady=5, padx=5)
excel_label = tk.Label(card, text="No file selected", bg="#1e293b", fg="white")
excel_label.grid(row=0, column=1, sticky="w")

tk.Button(card, text="🖼 Select Image", command=select_image,
          bg="#22c55e", fg="black", width=22).grid(row=1, column=0, pady=5, padx=5)
image_label = tk.Label(card, text="No image selected", bg="#1e293b", fg="white")
image_label.grid(row=1, column=1, sticky="w")

# Caption
tk.Label(card, text="Message:", bg="#1e293b", fg="white").grid(row=2, column=0, pady=10, sticky="w")
caption_text = tk.Text(card, height=4, width=40)
caption_text.grid(row=2, column=1, pady=10)

# Controls
controls = tk.Frame(card, bg="#1e293b")
controls.grid(row=3, column=0, columnspan=2, pady=10)

tk.Label(controls, text="Delay(s):", bg="#1e293b", fg="white").grid(row=0, column=0)
delay_entry = tk.Entry(controls, width=5)
delay_entry.insert(0, "30")
delay_entry.grid(row=0, column=1, padx=5)

tk.Label(controls, text="Batch:", bg="#1e293b", fg="white").grid(row=0, column=2)
batch_entry = tk.Entry(controls, width=5)
batch_entry.insert(0, "20")
batch_entry.grid(row=0, column=3, padx=5)

tk.Label(controls, text="Break(s):", bg="#1e293b", fg="white").grid(row=0, column=4)
break_entry = tk.Entry(controls, width=5)
break_entry.insert(0, "300")
break_entry.grid(row=0, column=5, padx=5)

# Buttons
btns = tk.Frame(card, bg="#1e293b")
btns.grid(row=4, column=0, columnspan=2, pady=10)

tk.Button(btns, text="🚀 Start", command=start_sending,
          bg="#16a34a", fg="white", width=15).grid(row=0, column=0, padx=10)
tk.Button(btns, text="⏹ Stop", command=stop_sending,
          bg="#ef4444", fg="white", width=15).grid(row=0, column=1, padx=10)

# Progress
progress = ttk.Progressbar(card, orient="horizontal", length=400, mode="determinate")
progress.grid(row=5, column=0, columnspan=2, pady=10)
percent_label = tk.Label(card, text="0%", bg="#1e293b", fg="white")
percent_label.grid(row=6, column=0, columnspan=2)

# Status + log
status_label = tk.Label(app_frame, text="", bg="#0f172a", fg="#22c55e")
status_label.pack()

log_box = tk.Text(app_frame, height=10, bg="#020617", fg="#e2e8f0")
log_box.pack(fill="both", expand=True, padx=15, pady=10)

root.mainloop()