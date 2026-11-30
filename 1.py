import tkinter as tk
from tkinter import ttk, messagebox
from pymongo import MongoClient, errors
import pandas as pd
import matplotlib.pyplot as plt

# ---------------------------
# MongoDB Connection (SAFE)
# ---------------------------
try:
    client = MongoClient("mongodb://localhost:27017/", serverSelectionTimeoutMS=3000)
    client.server_info()  # Force connection check

    db = client["sleepDB"]
    collection = db["sleep_data"]

except errors.ServerSelectionTimeoutError:
    messagebox.showerror("Database Error", "MongoDB is not running!\nPlease start MongoDB first.")
    exit()

# ---------------------------
# Functions
# ---------------------------
def add_data():
    try:
        current_count = collection.count_documents({})
        new_id = current_count + 1

        data = {
            "s_no": new_id,
            "sleep_hours": float(sleep_entry.get()),
            "screen_time": float(screen_entry.get()),
            "caffeine": float(caffeine_entry.get()),
            "stress": float(stress_entry.get()),
            "productivity": float(productivity_entry.get())
        }

        collection.insert_one(data)
        messagebox.showinfo("Success", f"Data Added with S.No: {new_id}")
        clear_fields()
        display_data()

    except ValueError:
        messagebox.showerror("Error", "Please enter valid numbers")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def display_data():
    try:
        for row in tree.get_children():
            tree.delete(row)

        for doc in collection.find():
            tree.insert("", "end", values=(
                doc.get("s_no", ""),
                doc.get("sleep_hours", ""),
                doc.get("screen_time", ""),
                doc.get("caffeine", ""),
                doc.get("stress", ""),
                doc.get("productivity", "")
            ))

    except Exception as e:
        messagebox.showerror("Error", str(e))


def delete_data():
    try:
        selected = tree.selection()
        if selected:
            item = tree.item(selected)
            s_no = item['values'][0]

            collection.delete_one({"s_no": s_no})
            messagebox.showinfo("Deleted", "Record removed successfully")
            display_data()
        else:
            messagebox.showwarning("Selection", "Please select a row first")

    except Exception as e:
        messagebox.showerror("Error", str(e))


def update_data():
    try:
        selected = tree.selection()
        if selected:
            item = tree.item(selected)
            s_no = item['values'][0]

            updated_values = {
                "sleep_hours": float(sleep_entry.get()),
                "screen_time": float(screen_entry.get()),
                "caffeine": float(caffeine_entry.get()),
                "stress": float(stress_entry.get()),
                "productivity": float(productivity_entry.get())
            }

            collection.update_one({"s_no": s_no}, {"$set": updated_values})
            messagebox.showinfo("Updated", "Record modified!")
            display_data()

        else:
            messagebox.showwarning("Selection", "Select a row first")

    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers")
    except Exception as e:
        messagebox.showerror("Error", str(e))


def show_graph():
    try:
        data = list(collection.find({}, {"_id": 0}))

        if not data:
            messagebox.showwarning("No Data", "Nothing to show!")
            return

        df = pd.DataFrame(data)

        plt.scatter(df["sleep_hours"], df["productivity"])
        plt.xlabel("Sleep Hours")
        plt.ylabel("Productivity Score")
        plt.title("Sleep vs Productivity Trend")
        plt.show()

    except Exception as e:
        messagebox.showerror("Error", str(e))


def clear_fields():
    for entry in entries:
        entry.delete(0, tk.END)

# ---------------------------
# MODERN COLORFUL GUI
# ---------------------------
root = tk.Tk()
root.title("Smart Sleep Predictor")
root.geometry("900x650")
root.configure(bg="#4848ff")   # Light background for modern look

# ---------------------------
# TITLE
# ---------------------------
title = tk.Label(
    root,
    text="Smart Sleep Predictor",
    font=("Segoe UI", 22, "bold"),
    bg="#4848ff",
    fg="#7de5ff"
)
title.pack(pady=10)

# ---------------------------
# INPUT FRAME (CARD STYLE)
# ---------------------------
input_frame = tk.Frame(root, bg="#000000", bd=2, relief="ridge")
input_frame.pack(padx=20, pady=10, fill="x")

fields = ["Sleep Hours", "Screen Time", "Caffeine", "Stress", "Productivity"]
entries = []

for i, f in enumerate(fields):
    lbl = tk.Label(input_frame, text=f, font=("Segoe UI", 11), bg="#000000", fg="white")
    lbl.grid(row=i, column=0, padx=10, pady=8, sticky="w")

    entry = tk.Entry(input_frame, font=("Segoe UI", 11), bg="#000000", fg="white", insertbackground="white")
    entry.grid(row=i, column=1, padx=10, pady=8, ipadx=5, ipady=3)

    entries.append(entry)

sleep_entry, screen_entry, caffeine_entry, stress_entry, productivity_entry = entries

# ---------------------------
# BUTTONS FRAME
# ---------------------------
btn_frame = tk.Frame(root, bg="#8819b1")
btn_frame.pack(pady=15)

def styled_button(text, command, color):
    return tk.Button(
        btn_frame,
        text=text,
        command=command,
        font=("Segoe UI", 10, "bold"),
        bg=color,
        fg="white",
        activebackground="#444",
        activeforeground="white",
        width=12,
        bd=0,
        relief="flat",
        cursor="hand2"
    )

styled_button("Add", add_data, "#28a745").grid(row=0, column=0, padx=8)
styled_button("Update", update_data, "#007bff").grid(row=0, column=1, padx=8)
styled_button("Delete", delete_data, "#dc3545").grid(row=0, column=2, padx=8)
styled_button("Graph", show_graph, "#6f42c1").grid(row=0, column=3, padx=8)

# ---------------------------
# TABLE FRAME
# ---------------------------
table_frame = tk.Frame(root, bg="#ffffff")
table_frame.pack(fill="both", expand=True, padx=20, pady=10)

style = ttk.Style()
style.theme_use("default")

style.configure("Treeview",
                background="#2b2b3c",
                foreground="white",
                rowheight=28,
                fieldbackground="#2b2b3c")

style.map("Treeview", background=[("selected", "#00d4ff")])

style.configure("Treeview.Heading",
                background="#00d4ff",
                foreground="black",
                font=("Segoe UI", 10, "bold"))

columns = ("S.No", "Sleep", "Screen", "Caffeine", "Stress", "Productivity")

tree = ttk.Treeview(table_frame, columns=columns, show="headings")

for col in columns:
    tree.heading(col, text=col)
    tree.column(col, anchor="center", width=120)

tree.pack(fill="both", expand=True)

# ---------------------------
# LOAD DATA
# ---------------------------
display_data()

root.mainloop()