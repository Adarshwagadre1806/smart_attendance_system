
import customtkinter as ctk
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import csv
import os
from datetime import date

# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database", "attendance.db")

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

BG = "#F4F7FB"
SIDEBAR = "#172554"
PRIMARY = "#2563EB"
TEXT = "#172554"


def get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    connection = sqlite3.connect(DB_PATH)
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def setup_database():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            student_id TEXT PRIMARY KEY,
            student_name TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id TEXT NOT NULL,
            date TEXT,
            time TEXT
        )
    """)

    connection.commit()
    connection.close()


# ==========================================
# MAIN APPLICATION
# ==========================================

class AttendanceApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Smart Attendance | Admin Dashboard")
        self.geometry("1250x780")
        self.minsize(1050, 650)
        self.configure(fg_color=BG)

        self.current_page = None

        self.create_sidebar()
        self.create_main_area()
        self.show_dashboard()

    # ======================================
    # SIDEBAR
    # ======================================

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=SIDEBAR
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="✦ SMART ATTENDANCE",
            font=("Arial", 19, "bold"),
            text_color="white"
        ).pack(pady=(35, 5), padx=15)

        ctk.CTkLabel(
            self.sidebar,
            text="ADMINISTRATION PANEL",
            font=("Arial", 10),
            text_color="#93C5FD"
        ).pack(pady=(0, 35))

        self.nav_buttons = []

        navigation = [
            ("▦   Dashboard", self.show_dashboard),
            ("♙   Students", self.show_students),
            ("▤   Attendance Records", self.show_attendance),
            ("◉   Face Capture", self.face_capture),
            ("⚙   Train Model", self.train_model),
            ("▶   Start Attendance", self.start_attendance),
            ("⇩   Export Reports", self.export_report)
        ]

        for title, command in navigation:

            button = ctk.CTkButton(
                self.sidebar,
                text=title,
                command=command,
                height=45,
                corner_radius=9,
                anchor="w",
                font=("Arial", 13),
                fg_color="transparent",
                hover_color="#1E40AF",
                text_color="white"
            )

            button.pack(fill="x", padx=15, pady=5)
            self.nav_buttons.append(button)

        ctk.CTkLabel(
            self.sidebar,
            text="SMART ATTENDANCE SYSTEM\nVersion 2.0",
            font=("Arial", 10),
            text_color="#94A3B8"
        ).pack(side="bottom", pady=25)

    # ======================================
    # MAIN AREA
    # ======================================

    def create_main_area(self):

        self.main_area = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.main_area.pack(side="right", fill="both", expand=True)

        self.topbar = ctk.CTkFrame(
            self.main_area,
            height=65,
            fg_color="white",
            corner_radius=0
        )
        self.topbar.pack(fill="x")
        self.topbar.pack_propagate(False)

        self.topbar_title = ctk.CTkLabel(
            self.topbar,
            text="Admin Dashboard",
            font=("Arial", 18, "bold"),
            text_color=TEXT
        )
        self.topbar_title.pack(side="left", padx=30)

        self.theme_button = ctk.CTkButton(
            self.topbar,
            text="🌙  Toggle Theme",
            width=130,
            height=35,
            command=self.toggle_theme
        )
        self.theme_button.pack(side="right", padx=25)

        self.content = ctk.CTkFrame(
            self.main_area,
            fg_color=BG,
            corner_radius=0
        )
        self.content.pack(fill="both", expand=True, padx=25, pady=20)

    def toggle_theme(self):
        current = ctk.get_appearance_mode()
        new_mode = "Dark" if current == "Light" else "Light"
        ctk.set_appearance_mode(new_mode)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def heading(self, title, subtitle):

        self.topbar_title.configure(text=title)

        ctk.CTkLabel(
            self.content,
            text=title,
            font=("Arial", 27, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=10, pady=(5, 2))

        ctk.CTkLabel(
            self.content,
            text=subtitle,
            font=("Arial", 12),
            text_color="gray"
        ).pack(anchor="w", padx=10, pady=(0, 20))

    # ======================================
    # DASHBOARD
    # ======================================

    def show_dashboard(self):

        self.clear_content()
        self.heading(
            "Dashboard",
            "Overview of your Smart Attendance System"
        )

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("SELECT COUNT(*) FROM students")
            total_students = cursor.fetchone()[0]

            today = date.today().strftime("%Y-%m-%d")

            cursor.execute(
                "SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=?",
                (today,)
            )
            present = cursor.fetchone()[0]

            cursor.execute("SELECT COUNT(*) FROM attendance")
            total_records = cursor.fetchone()[0]

            connection.close()

            absent = max(0, total_students - present)

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))
            return

        cards = ctk.CTkFrame(self.content, fg_color="transparent")
        cards.pack(fill="x", padx=5, pady=10)

        card_data = [
            ("TOTAL STUDENTS", total_students, "#2563EB", "♙"),
            ("PRESENT TODAY", present, "#15803D", "✓"),
            ("ABSENT TODAY", absent, "#EA580C", "✕"),
            ("TOTAL RECORDS", total_records, "#7C3AED", "▤")
        ]

        for title, value, color, symbol in card_data:

            card = ctk.CTkFrame(
                cards,
                fg_color=color,
                corner_radius=15,
                height=140
            )
            card.pack(side="left", fill="both", expand=True, padx=7)
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=symbol,
                font=("Arial", 25, "bold"),
                text_color="white"
            ).pack(anchor="w", padx=18, pady=(15, 0))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Arial", 30, "bold"),
                text_color="white"
            ).pack(anchor="w", padx=18)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 11, "bold"),
                text_color="white"
            ).pack(anchor="w", padx=18)

        ctk.CTkLabel(
            self.content,
            text="Quick Operations",
            font=("Arial", 19, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=10, pady=(30, 15))

        actions = ctk.CTkFrame(self.content, fg_color="transparent")
        actions.pack(anchor="w", padx=5)

        quick_actions = [
            ("＋ Register Student", self.show_students),
            ("▤ View Attendance", self.show_attendance),
            ("↻ Refresh Dashboard", self.show_dashboard)
        ]

        for title, command in quick_actions:
            ctk.CTkButton(
                actions,
                text=title,
                command=command,
                width=190,
                height=45,
                corner_radius=10
            ).pack(side="left", padx=7)

    # ======================================
    # TABLE STYLE
    # ======================================

    def create_table(self, parent, columns, headings, widths):

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="white",
            foreground="#1E293B",
            rowheight=35,
            fieldbackground="white",
            font=("Arial", 10)
        )

        style.configure(
            "Treeview.Heading",
            background="#DBEAFE",
            foreground=TEXT,
            font=("Arial", 10, "bold"),
            padding=10
        )

        table_frame = ctk.CTkFrame(parent, fg_color="white")
        table_frame.pack(fill="both", expand=True, padx=10, pady=10)

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column, heading, width in zip(columns, headings, widths):
            table.heading(column, text=heading)
            table.column(column, width=width)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=table.yview
        )

        table.configure(yscrollcommand=scrollbar.set)

        table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        return table

    # ======================================
    # STUDENT MANAGEMENT
    # ======================================

    def show_students(self):

        self.clear_content()
        self.heading(
            "Student Management",
            "Register, search and manage student details"
        )

        form = ctk.CTkFrame(
            self.content,
            corner_radius=12,
            fg_color="white"
        )
        form.pack(fill="x", padx=10, pady=5)

        ctk.CTkLabel(
            form,
            text="Register New Student",
            font=("Arial", 16, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=20, pady=(15, 5))

        inputs = ctk.CTkFrame(form, fg_color="transparent")
        inputs.pack(fill="x", padx=15, pady=10)

        self.student_id_entry = ctk.CTkEntry(
            inputs,
            placeholder_text="Enter Student ID",
            height=40,
            width=220
        )
        self.student_id_entry.pack(side="left", padx=8)

        self.student_name_entry = ctk.CTkEntry(
            inputs,
            placeholder_text="Enter Student Name",
            height=40,
            width=250
        )
        self.student_name_entry.pack(side="left", padx=8)

        ctk.CTkButton(
            inputs,
            text="＋ Register Student",
            command=self.register_student,
            height=40
        ).pack(side="left", padx=8)

        search_frame = ctk.CTkFrame(self.content, fg_color="transparent")
        search_frame.pack(fill="x", padx=10, pady=10)

        self.student_search = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search by ID or student name...",
            height=40,
            width=300
        )
        self.student_search.pack(side="left")
        self.student_search.bind(
            "<KeyRelease>",
            lambda event: self.load_students()
        )

        ctk.CTkButton(
            search_frame,
            text="Delete Selected",
            fg_color="#DC2626",
            hover_color="#991B1B",
            command=self.delete_student
        ).pack(side="right")

        self.student_table = self.create_table(
            self.content,
            ("student_id", "student_name"),
            ("Student ID", "Student Name"),
            (200, 400)
        )

        self.load_students()

    def load_students(self):

        for item in self.student_table.get_children():
            self.student_table.delete(item)

        search = self.student_search.get().strip()

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT student_id, student_name
                FROM students
                WHERE student_id LIKE ? OR student_name LIKE ?
                ORDER BY student_name
            """, (f"%{search}%", f"%{search}%"))

            records = cursor.fetchall()
            connection.close()

            for record in records:
                self.student_table.insert("", "end", values=record)

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def register_student(self):

        student_id = self.student_id_entry.get().strip()
        student_name = self.student_name_entry.get().strip()

        if not student_id or not student_name:
            messagebox.showwarning(
                "Missing Information",
                "Please enter Student ID and Student Name."
            )
            return

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "INSERT INTO students (student_id, student_name) VALUES (?, ?)",
                (student_id, student_name)
            )

            connection.commit()
            connection.close()

            messagebox.showinfo("Success", "Student registered successfully!")

            self.student_id_entry.delete(0, "end")
            self.student_name_entry.delete(0, "end")

            self.load_students()

        except sqlite3.IntegrityError:
            messagebox.showerror("Duplicate ID", "This Student ID already exists.")

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def delete_student(self):

        selected = self.student_table.selection()

        if not selected:
            messagebox.showwarning("Select Student", "Select a student first.")
            return

        values = self.student_table.item(selected[0], "values")
        student_id, student_name = values

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Delete {student_name} ({student_id})?\n\n"
            "All attendance records for this student will also be deleted."
        )

        if not confirm:
            return

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM attendance WHERE student_id=?",
                (student_id,)
            )

            cursor.execute(
                "DELETE FROM students WHERE student_id=?",
                (student_id,)
            )

            connection.commit()
            connection.close()

            messagebox.showinfo("Deleted", "Student deleted successfully.")
            self.load_students()

        except sqlite3.Error as e:
            messagebox.showerror("Delete Error", str(e))

    # ======================================
    # ATTENDANCE MANAGEMENT
    # ======================================

    def show_attendance(self):

        self.clear_content()
        self.heading(
            "Attendance Records",
            "Search, filter and manage attendance history"
        )

        filters = ctk.CTkFrame(self.content, fg_color="transparent")
        filters.pack(fill="x", padx=10, pady=5)

        self.attendance_search = ctk.CTkEntry(
            filters,
            placeholder_text="Search ID or name",
            width=220,
            height=38
        )
        self.attendance_search.pack(side="left", padx=5)

        self.attendance_date = ctk.CTkEntry(
            filters,
            placeholder_text="YYYY-MM-DD",
            width=150,
            height=38
        )
        self.attendance_date.pack(side="left", padx=5)

        ctk.CTkButton(
            filters,
            text="Search",
            command=self.load_attendance
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            filters,
            text="Clear Filters",
            fg_color="#64748B",
            command=self.clear_attendance_filters
        ).pack(side="left", padx=5)

        self.attendance_table = self.create_table(
            self.content,
            ("id", "student_id", "student_name", "date", "time"),
            ("Record ID", "Student ID", "Student Name", "Date", "Time"),
            (80, 120, 200, 130, 120)
        )

        buttons = ctk.CTkFrame(self.content, fg_color="transparent")
        buttons.pack(pady=10)

        ctk.CTkButton(
            buttons,
            text="Delete Selected Record",
            fg_color="#DC2626",
            hover_color="#991B1B",
            command=self.delete_attendance
        ).pack(side="left", padx=7)

        ctk.CTkButton(
            buttons,
            text="Refresh",
            command=self.load_attendance
        ).pack(side="left", padx=7)

        ctk.CTkButton(
            buttons,
            text="Export CSV",
            fg_color="#15803D",
            command=self.export_report
        ).pack(side="left", padx=7)

        self.load_attendance()

    def load_attendance(self):

        for item in self.attendance_table.get_children():
            self.attendance_table.delete(item)

        search = self.attendance_search.get().strip()
        selected_date = self.attendance_date.get().strip()

        query = """
            SELECT
                attendance.id,
                attendance.student_id,
                COALESCE(students.student_name, 'Unknown'),
                attendance.date,
                attendance.time
            FROM attendance
            LEFT JOIN students
            ON attendance.student_id = students.student_id
            WHERE (
                attendance.student_id LIKE ?
                OR students.student_name LIKE ?
            )
        """

        parameters = [f"%{search}%", f"%{search}%"]

        if selected_date:
            query += " AND attendance.date = ?"
            parameters.append(selected_date)

        query += " ORDER BY attendance.id DESC"

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(query, parameters)
            records = cursor.fetchall()

            connection.close()

            for record in records:
                self.attendance_table.insert("", "end", values=record)

        except sqlite3.Error as e:
            messagebox.showerror("Database Error", str(e))

    def clear_attendance_filters(self):

        self.attendance_search.delete(0, "end")
        self.attendance_date.delete(0, "end")
        self.load_attendance()

    def delete_attendance(self):

        selected = self.attendance_table.selection()

        if not selected:
            messagebox.showwarning("Select Record", "Select a record first.")
            return

        values = self.attendance_table.item(selected[0], "values")
        record_id = values[0]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Delete attendance record {record_id}?"
        )

        if not confirm:
            return

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute(
                "DELETE FROM attendance WHERE id=?",
                (record_id,)
            )

            connection.commit()
            connection.close()

            messagebox.showinfo("Success", "Attendance record deleted.")
            self.load_attendance()

        except sqlite3.Error as e:
            messagebox.showerror("Delete Error", str(e))

    # ======================================
    # EXPORT REPORT
    # ======================================

    def export_report(self):

        try:
            connection = get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    attendance.id,
                    attendance.student_id,
                    COALESCE(students.student_name, 'Unknown'),
                    attendance.date,
                    attendance.time
                FROM attendance
                LEFT JOIN students
                ON attendance.student_id = students.student_id
                ORDER BY attendance.id DESC
            """)

            records = cursor.fetchall()
            connection.close()

            if not records:
                messagebox.showwarning("No Data", "No attendance records found.")
                return

            file_path = filedialog.asksaveasfilename(
                defaultextension=".csv",
                initialfile="attendance_report.csv",
                filetypes=[("CSV Files", "*.csv")]
            )

            if not file_path:
                return

            with open(file_path, "w", newline="", encoding="utf-8-sig") as file:
                writer = csv.writer(file)

                writer.writerow([
                    "Record ID",
                    "Student ID",
                    "Student Name",
                    "Date",
                    "Time"
                ])

                writer.writerows(records)

            messagebox.showinfo(
                "Export Successful",
                f"Report saved successfully:\n{file_path}"
            )

        except Exception as e:
            messagebox.showerror("Export Error", str(e))

    # ======================================
    # AI FEATURES - TO BE CONNECTED
    # ======================================

    def ai_message(self, title, description):

        self.clear_content()
        self.heading(title, description)

        panel = ctk.CTkFrame(
            self.content,
            corner_radius=15,
            fg_color="white"
        )
        panel.pack(fill="x", padx=10, pady=20)

        ctk.CTkLabel(
            panel,
            text="AI MODULE",
            font=("Arial", 20, "bold"),
            text_color=TEXT
        ).pack(pady=(25, 10))

        ctk.CTkLabel(
            panel,
            text="This feature needs to be connected to your existing Python AI module.",
            font=("Arial", 12),
            text_color="gray",
            wraplength=600
        ).pack(pady=10)

        ctk.CTkButton(
            panel,
            text="Back to Dashboard",
            command=self.show_dashboard
        ).pack(pady=25)

    def face_capture(self):
        self.ai_message(
            "Face Capture",
            "Register and capture student face images."
        )

    def train_model(self):
        self.ai_message(
            "Train Recognition Model",
            "Generate face encodings from registered student images."
        )

    def start_attendance(self):
        self.ai_message(
            "Start Attendance",
            "Recognize students and automatically record attendance."
        )


# ==========================================
# RUN APPLICATION
# ==========================================

if __name__ == "__main__":

    setup_database()

    app = AttendanceApp()

    app.mainloop()
