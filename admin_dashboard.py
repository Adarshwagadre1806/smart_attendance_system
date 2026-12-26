import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import os
import sys
import subprocess
from datetime import date


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(
    BASE_DIR,
    "database",
    "attendance.db"
)



def get_connection():

    if not os.path.exists(DB_PATH):
        raise FileNotFoundError("Attendance database not found!")

    return sqlite3.connect(DB_PATH)



def run_script(filename):

    file_path = os.path.join(BASE_DIR, filename)

    if not os.path.exists(file_path):

        messagebox.showerror(
            "File Not Found",
            f"{filename} does not exist!"
        )
        return

    try:

        subprocess.Popen(
            [sys.executable, file_path],
            cwd=BASE_DIR,
            creationflags=getattr(
                subprocess,
                "CREATE_NEW_CONSOLE",
                0
            )
        )

    except Exception as e:

        messagebox.showerror("Error", str(e))



def get_records():

    search_text = search_entry.get().strip()
    selected_date = date_entry.get().strip()

    query = """
        SELECT
            attendance.id,
            attendance.student_id,
            students.student_name,
            attendance.date,
            attendance.time
        FROM attendance

        LEFT JOIN students
        ON attendance.student_id = students.student_id

        WHERE 1=1
    """

    parameters = []

    if search_text:

        query += """
            AND (
                attendance.student_id LIKE ?
                OR students.student_name LIKE ?
            )
        """

        parameters.extend([
            f"%{search_text}%",
            f"%{search_text}%"
        ])

    if selected_date:

        query += " AND attendance.date = ?"

        parameters.append(selected_date)

    query += " ORDER BY attendance.id DESC"

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(query, parameters)

    records = cursor.fetchall()

    connection.close()

    return records


def refresh_attendance():

    for item in attendance_table.get_children():

        attendance_table.delete(item)

    try:

        records = get_records()

        for record in records:

            attendance_table.insert(
                "",
                "end",
                values=record
            )

        status_label.config(
            text=f"Showing {len(records)} attendance records"
        )

    except Exception as e:

        messagebox.showerror(
            "Database Error",
            str(e)
        )


def update_statistics():

    try:

        connection = get_connection()

        cursor = connection.cursor()

        today = date.today().strftime("%Y-%m-%d")

        cursor.execute(
            "SELECT COUNT(*) FROM students"
        )

        total_students = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM attendance WHERE date = ?",
            (today,)
        )

        today_attendance = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(*) FROM attendance"
        )

        total_records = cursor.fetchone()[0]

        connection.close()

        total_students_label.config(
            text=str(total_students)
        )

        today_attendance_label.config(
            text=str(today_attendance)
        )

        total_records_label.config(
            text=str(total_records)
        )

        absent = max(
            0,
            total_students - today_attendance
        )

        absent_label.config(
            text=str(absent)
        )

    except Exception as e:

        messagebox.showerror(
            "Statistics Error",
            str(e)
        )


def search_attendance():

    refresh_attendance()



def clear_filters():

    search_entry.delete(0, tk.END)

    date_entry.delete(0, tk.END)

    refresh_attendance()



def export_report():

    try:

        records = get_records()

        if not records:

            messagebox.showwarning(
                "No Data",
                "No attendance records to export!"
            )
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile="attendance_report.csv"
        )

        if not file_path:
            return

        with open(
            file_path,
            "w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "ID",
                "Student ID",
                "Student Name",
                "Date",
                "Time"
            ])

            writer.writerows(records)

        messagebox.showinfo(
            "Success",
            f"Report exported successfully!\n\n{file_path}"
        )

    except Exception as e:

        messagebox.showerror(
            "Export Error",
            str(e)
        )



def view_attendance():

    window = tk.Toplevel(root)

    window.title("Attendance Management")

    window.geometry("950x550")

    window.configure(bg="#F1F5F9")

    window.transient(root)

    # Heading

    tk.Label(
        window,
        text="Attendance Management",
        font=("Arial", 20, "bold"),
        bg="#F1F5F9",
        fg="#172554"
    ).pack(pady=15)

    # Search section

    filter_frame = tk.Frame(
        window,
        bg="#F1F5F9"
    )

    filter_frame.pack(
        fill="x",
        padx=20,
        pady=10
    )

    tk.Label(
        filter_frame,
        text="Search Student:",
        bg="#F1F5F9",
        font=("Arial", 10, "bold")
    ).grid(row=0, column=0, padx=5)

    global search_entry

    search_entry = tk.Entry(
        filter_frame,
        font=("Arial", 11),
        width=22
    )

    search_entry.grid(
        row=0,
        column=1,
        padx=5,
        ipady=5
    )

    tk.Label(
        filter_frame,
        text="Date (YYYY-MM-DD):",
        bg="#F1F5F9",
        font=("Arial", 10, "bold")
    ).grid(row=0, column=2, padx=5)

    global date_entry

    date_entry = tk.Entry(
        filter_frame,
        font=("Arial", 11),
        width=15
    )

    date_entry.grid(
        row=0,
        column=3,
        padx=5,
        ipady=5
    )

    tk.Button(
        filter_frame,
        text="Search",
        command=search_attendance,
        bg="#2563EB",
        fg="white",
        cursor="hand2"
    ).grid(row=0, column=4, padx=5)

    tk.Button(
        filter_frame,
        text="Clear",
        command=clear_filters,
        bg="#64748B",
        fg="white",
        cursor="hand2"
    ).grid(row=0, column=5, padx=5)

    # Attendance table

    table_frame = tk.Frame(
        window,
        bg="white"
    )

    table_frame.pack(
        fill="both",
        expand=True,
        padx=20,
        pady=10
    )

    columns = (
        "id",
        "student_id",
        "student_name",
        "date",
        "time"
    )

    global attendance_table

    attendance_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings"
    )

    headings = {
        "id": "ID",
        "student_id": "Student ID",
        "student_name": "Student Name",
        "date": "Date",
        "time": "Time"
    }

    for column, heading in headings.items():

        attendance_table.heading(
            column,
            text=heading
        )

    attendance_table.column("id", width=60)

    attendance_table.column("student_id", width=130)

    attendance_table.column("student_name", width=220)

    attendance_table.column("date", width=160)

    attendance_table.column("time", width=140)

    # Scrollbar

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=attendance_table.yview
    )

    attendance_table.configure(
        yscrollcommand=scrollbar.set
    )

    attendance_table.pack(
        side="left",
        fill="both",
        expand=True
    )

    scrollbar.pack(
        side="right",
        fill="y"
    )

    # Bottom section

    global status_label

    status_label = tk.Label(
        window,
        text="Ready",
        font=("Arial", 10),
        bg="#F1F5F9",
        fg="#475569"
    )

    status_label.pack(pady=5)

    bottom_frame = tk.Frame(
        window,
        bg="#F1F5F9"
    )

    bottom_frame.pack(pady=10)

    tk.Button(
        bottom_frame,
        text="Refresh Records",
        command=refresh_attendance,
        bg="#2563EB",
        fg="white",
        font=("Arial", 10, "bold"),
        cursor="hand2",
        width=18
    ).grid(row=0, column=0, padx=10)

    tk.Button(
        bottom_frame,
        text="Export CSV",
        command=export_report,
        bg="#15803D",
        fg="white",
        font=("Arial", 10, "bold"),
        cursor="hand2",
        width=18
    ).grid(row=0, column=1, padx=10)

    refresh_attendance()


root = tk.Tk()

root.title("Smart Attendance System")

root.geometry("900x700")

root.minsize(800, 650)

root.configure(bg="#F1F5F9")


header = tk.Frame(
    root,
    bg="#172554",
    height=110
)

header.pack(fill="x")

header.pack_propagate(False)

tk.Label(
    header,
    text="SMART ATTENDANCE SYSTEM",
    font=("Arial", 23, "bold"),
    bg="#172554",
    fg="white"
).pack(pady=(20, 5))

tk.Label(
    header,
    text="Admin Control Panel",
    font=("Arial", 12),
    bg="#172554",
    fg="#BFDBFE"
).pack()


stats_frame = tk.Frame(
    root,
    bg="#F1F5F9"
)

stats_frame.pack(
    fill="x",
    padx=20,
    pady=20
)


def create_stat_card(
    parent,
    title,
    value,
    color,
    column
):

    card = tk.Frame(
        parent,
        bg=color,
        width=190,
        height=110
    )

    card.grid(
        row=0,
        column=column,
        padx=8,
        sticky="nsew"
    )

    card.grid_propagate(False)

    tk.Label(
        card,
        text=title,
        font=("Arial", 10, "bold"),
        bg=color,
        fg="white"
    ).pack(pady=(15, 5))

    value_label = tk.Label(
        card,
        text=value,
        font=("Arial", 24, "bold"),
        bg=color,
        fg="white"
    )

    value_label.pack()

    return value_label


stats_frame.columnconfigure(
    (0, 1, 2, 3),
    weight=1
)

total_students_label = create_stat_card(
    stats_frame,
    "TOTAL STUDENTS",
    "0",
    "#1D4ED8",
    0
)

today_attendance_label = create_stat_card(
    stats_frame,
    "PRESENT TODAY",
    "0",
    "#15803D",
    1
)

absent_label = create_stat_card(
    stats_frame,
    "ABSENT TODAY",
    "0",
    "#C2410C",
    2
)

total_records_label = create_stat_card(
    stats_frame,
    "TOTAL RECORDS",
    "0",
    "#6D28D9",
    3
)

tk.Label(
    root,
    text="Management Operations",
    font=("Arial", 17, "bold"),
    bg="#F1F5F9",
    fg="#172554"
).pack(pady=(10, 5))


button_frame = tk.Frame(
    root,
    bg="#F1F5F9"
)

button_frame.pack(pady=15)


def create_button(
    text,
    command,
    row,
    column,
    color="#2563EB"
):

    button = tk.Button(
        button_frame,
        text=text,
        command=command,
        font=("Arial", 11, "bold"),
        width=23,
        height=2,
        bg=color,
        fg="white",
        activebackground="#1D4ED8",
        activeforeground="white",
        relief="flat",
        cursor="hand2"
    )

    button.grid(
        row=row,
        column=column,
        padx=12,
        pady=10
    )

    return button


create_button(
    "Register Student",
    lambda: run_script("register_student.py"),
    0,
    0
)

create_button(
    "Capture Student Faces",
    lambda: run_script("capture_faces.py"),
    0,
    1
)

create_button(
    "Train Recognition Model",
    lambda: run_script("train_model.py"),
    1,
    0,
    "#7C3AED"
)

create_button(
    "Start Attendance",
    lambda: run_script("mark_attendance.py"),
    1,
    1,
    "#15803D"
)

create_button(
    "View Attendance Records",
    view_attendance,
    2,
    0
)

create_button(
    "Export Attendance Report",
    export_report,
    2,
    1,
    "#0F766E"
)

tk.Button(
    root,
    text="Refresh Dashboard",
    command=update_statistics,
    font=("Arial", 10, "bold"),
    bg="#334155",
    fg="white",
    cursor="hand2",
    width=25,
    height=2
).pack(pady=10)


footer = tk.Label(
    root,
    text="Smart Attendance System | Admin Dashboard | Version 2.0",
    font=("Arial", 9),
    bg="#F1F5F9",
    fg="#64748B"
)

footer.pack(
    side="bottom",
    pady=15
)


update_statistics()

root.mainloop()
