
from database import connect_db
from student_manager import delete_student_data
import os
import sys
import subprocess
from datetime import datetime
from tkinter import messagebox, ttk

import customtkinter as ctk
from database import connect_db


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class AttendanceSystem(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("AI Face Attendance System")
        self.geometry("1200x720")
        self.minsize(1000, 600)
        self.configure(fg_color="#101827")

        self.create_sidebar()

        self.content = ctk.CTkFrame(
            self,
            fg_color="#101827",
            corner_radius=0
        )
        self.content.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=25
        )

        self.create_dashboard()

    # SIDEBAR

    def create_sidebar(self):

        self.sidebar = ctk.CTkFrame(
            self,
            width=230,
            fg_color="#172235",
            corner_radius=0
        )

        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        ctk.CTkLabel(
            self.sidebar,
            text="AI ATTENDANCE",
            font=("Arial", 22, "bold"),
            text_color="#38BDF8"
        ).pack(pady=(35, 5))

        ctk.CTkLabel(
            self.sidebar,
            text="Management System",
            font=("Arial", 12),
            text_color="gray"
        ).pack(pady=(0, 35))

        buttons = [
            "Dashboard",
            "Student Registration",
            "Face Training",
            "Face Recognition",
            "Attendance Records",
            "Manage Students",
            "Reports",
            "Settings"
        ]

        for name in buttons:

            ctk.CTkButton(
                self.sidebar,
                text=name,
                height=42,
                anchor="w",
                fg_color="transparent",
                hover_color="#263B55",
                font=("Arial", 14),
                command=lambda n=name: self.show_page(n)
            ).pack(fill="x", padx=15, pady=5)

        ctk.CTkLabel(
            self.sidebar,
            text="PROJECT VERSION 1.0",
            text_color="gray",
            font=("Arial", 10)
        ).pack(side="bottom", pady=20)

    # DASHBOARD

    def create_dashboard(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text="Dashboard Overview",
            font=("Arial", 28, "bold"),
            anchor="w"
        ).pack(fill="x", pady=(10, 5))

        ctk.CTkLabel(
            self.content,
            text="AI Powered Face Recognition Attendance System",
            text_color="gray",
            font=("Arial", 13),
            anchor="w"
        ).pack(fill="x", pady=(0, 15))

        # FACE TRAINING BUTTON

        ctk.CTkButton(
            self.content,
            text="Train Face Model",
            font=("Arial", 15, "bold"),
            height=40,
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=lambda: self.show_page("Face Training")
        ).pack(anchor="w", pady=10)

        cards = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )
        cards.pack(fill="x", pady=10)

        stats = [
            ("Total Students", "0", "#2563EB"),
            ("Present Today", "0", "#059669"),
            ("Absent Today", "0", "#DC2626"),
            ("Attendance Rate", "0%", "#D97706")
        ]

        self.stat_labels = {}

        for title, value, color in stats:

            card = ctk.CTkFrame(
                cards,
                fg_color="#1D2B40",
                corner_radius=12
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=7
            )

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 13),
                text_color="gray"
            ).pack(pady=(20, 5))

            value_label = ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 30, "bold"),
                text_color=color
            )

            value_label.pack(pady=(0, 20))

            self.stat_labels[title] = value_label

        ctk.CTkLabel(
            self.content,
            text="Recent Attendance",
            font=("Arial", 20, "bold"),
            anchor="w"
        ).pack(fill="x", pady=(30, 15))

        table_frame = ctk.CTkFrame(
            self.content,
            fg_color="#1D2B40",
            corner_radius=10
        )

        table_frame.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#1D2B40",
            foreground="white",
            fieldbackground="#1D2B40",
            rowheight=35,
            borderwidth=0
        )

        style.configure(
            "Treeview.Heading",
            background="#263B55",
            foreground="white",
            font=("Arial", 11, "bold")
        )

        columns = ("ID", "Name", "Date", "Time", "Status")

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.table.heading(col, text=col)
            self.table.column(col, anchor="center", width=120)

        self.table.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        self.load_dashboard_data()

    # DASHBOARD DATA

    def load_dashboard_data(self):

        conn = connect_db()
        cursor = conn.cursor()

        today = datetime.now().strftime("%Y-%m-%d")

        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute(
            "SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date=? AND status='Present'",
            (today,)
        )

        present = cursor.fetchone()[0]
        absent = max(total_students - present, 0)

        rate = (
            round((present / total_students) * 100, 1)
            if total_students > 0 else 0
        )

        self.stat_labels["Total Students"].configure(
            text=str(total_students)
        )

        self.stat_labels["Present Today"].configure(
            text=str(present)
        )

        self.stat_labels["Absent Today"].configure(
            text=str(absent)
        )

        self.stat_labels["Attendance Rate"].configure(
            text=f"{rate}%"
        )

        for item in self.table.get_children():
            self.table.delete(item)

        cursor.execute("""
            SELECT
                attendance.student_id,
                students.name,
                attendance.date,
                attendance.time,
                attendance.status
            FROM attendance
            LEFT JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.id DESC
            LIMIT 20
        """)

        records = cursor.fetchall()

        for record in records:
            self.table.insert("", "end", values=record)

        conn.close()

    # ATTENDANCE RECORDS

    def create_attendance_records(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text="Attendance Records",
            font=("Arial", 28, "bold")
        ).pack(pady=20)

        table_frame = ctk.CTkFrame(
            self.content,
            fg_color="#1D2B40"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        columns = ("ID", "Name", "Date", "Time", "Status")

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            table.heading(col, text=col)
            table.column(col, anchor="center", width=130)

        table.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT attendance.student_id,
                   students.name,
                   attendance.date,
                   attendance.time,
                   attendance.status
            FROM attendance
            LEFT JOIN students
            ON attendance.student_id = students.student_id
            ORDER BY attendance.id DESC
        """)

        records = cursor.fetchall()

        for record in records:
            table.insert("", "end", values=record)

        conn.close()


    # MANAGE STUDENTS

    def create_manage_students(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text="Manage Students",
            font=("Arial", 28, "bold")
        ).pack(pady=15)

        ctk.CTkLabel(
            self.content,
            text="View, manage and delete registered students",
            text_color="gray",
            font=("Arial", 13)
        ).pack(pady=(0, 15))

        table_frame = ctk.CTkFrame(
            self.content,
            fg_color="#1D2B40"
        )

        table_frame.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        columns = ("Student ID", "Name", "Email")

        self.student_table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for col in columns:
            self.student_table.heading(col, text=col)
            self.student_table.column(
                col,
                anchor="center",
                width=180
            )

        self.student_table.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=15
        )

        buttons_frame = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        buttons_frame.pack(fill="x", pady=15)

        ctk.CTkButton(
            buttons_frame,
            text="View Pictures",
            height=42,
            fg_color="#2563EB",
            command=self.view_student_pictures
        ).pack(side="left", padx=10)

        ctk.CTkButton(
            buttons_frame,
            text="Delete Student",
            height=42,
            fg_color="#DC2626",
            hover_color="#991B1B",
            command=self.remove_student
        ).pack(side="left", padx=10)

        self.load_students_table()

    def load_students_table(self):

        for item in self.student_table.get_children():
            self.student_table.delete(item)

        conn = connect_db()
        cursor = conn.cursor()

        cursor.execute("""
            SELECT student_id, name, email
            FROM students
            ORDER BY student_id
        """)

        students = cursor.fetchall()
        conn.close()

        for student in students:
            self.student_table.insert(
                "",
                "end",
                values=student
            )

    def view_student_pictures(self):

        selected = self.student_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Student",
                "Please select a student first!",
                parent=self
            )
            return

        values = self.student_table.item(
            selected[0],
            "values"
        )

        student_id = values[0]

        project_path = os.path.dirname(
            os.path.abspath(__file__)
        )

        image_folder = os.path.join(
            project_path,
            "dataset",
            "student_images",
            student_id
        )

        if os.path.exists(image_folder):
            os.startfile(image_folder)
        else:
            messagebox.showinfo(
                "No Pictures",
                "No pictures found for this student.",
                parent=self
            )

    def remove_student(self):

        selected = self.student_table.selection()

        if not selected:
            messagebox.showwarning(
                "Select Student",
                "Please select a student first!",
                parent=self
            )
            return

        values = self.student_table.item(
            selected[0],
            "values"
        )

        student_id = values[0]
        student_name = values[1]

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete {student_name}?\n\n"
            "This will permanently delete:\n"
            "- Student registration\n"
            "- Face pictures\n"
            "- Attendance history\n"
            "- Face recognition model data",
            parent=self
        )

        if not confirm:
            return

        try:
            deleted = delete_student_data(student_id)

            if deleted:
                messagebox.showinfo(
                    "Deleted",
                    "Student deleted successfully!",
                    parent=self
                )

                self.load_students_table()
                self.load_dashboard_data()
            else:
                messagebox.showerror(
                    "Error",
                    "Student not found!",
                    parent=self
                )

        except Exception as e:
            messagebox.showerror(
                "Deletion Error",
                str(e),
                parent=self
            )


    # REPORTS

    def create_reports(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text="Attendance Reports",
            font=("Arial", 28, "bold")
        ).pack(pady=25)

        conn = connect_db()
        cursor = conn.cursor()

        today = datetime.now().strftime("%Y-%m-%d")

        cursor.execute("SELECT COUNT(*) FROM students")
        total = cursor.fetchone()[0]

        cursor.execute("""
            SELECT COUNT(DISTINCT student_id)
            FROM attendance
            WHERE date=? AND status='Present'
        """, (today,))

        present = cursor.fetchone()[0]
        absent = max(total - present, 0)

        percentage = round(
            (present / total) * 100, 1
        ) if total > 0 else 0

        conn.close()

        report_data = [
            ("Total Students", total),
            ("Present Today", present),
            ("Absent Today", absent),
            ("Attendance Rate", str(percentage) + "%")
        ]

        for title, value in report_data:

            card = ctk.CTkFrame(
                self.content,
                fg_color="#1D2B40",
                corner_radius=12
            )

            card.pack(fill="x", padx=30, pady=10)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 16, "bold")
            ).pack(pady=(15, 5))

            ctk.CTkLabel(
                card,
                text=str(value),
                font=("Arial", 25, "bold"),
                text_color="#38BDF8"
            ).pack(pady=(5, 15))

    # SETTINGS

    def create_settings(self):

        for widget in self.content.winfo_children():
            widget.destroy()

        ctk.CTkLabel(
            self.content,
            text="System Settings",
            font=("Arial", 28, "bold")
        ).pack(pady=25)

        settings = [
            ("Project Name", "AI Face Attendance System"),
            ("Version", "1.0"),
            ("Database", "SQLite (attendance.db)"),
            ("Face Recognition", "LBPH Algorithm"),
            ("Interface", "CustomTkinter"),
            ("System Status", "Running Successfully")
        ]

        for title, value in settings:

            card = ctk.CTkFrame(
                self.content,
                fg_color="#1D2B40",
                corner_radius=10,
                height=85
            )

            card.pack(fill="x", padx=30, pady=8)
            card.pack_propagate(False)

            ctk.CTkLabel(
                card,
                text=title,
                font=("Arial", 14, "bold"),
                anchor="w"
            ).pack(fill="x", padx=20, pady=(12, 3))

            ctk.CTkLabel(
                card,
                text=value,
                font=("Arial", 13),
                text_color="#38BDF8",
                anchor="w"
            ).pack(fill="x", padx=20, pady=(3, 12))

    # PAGE NAVIGATION

    def show_page(self, page):

        # MANAGE STUDENTS

        if page == "Manage Students":
            self.create_manage_students()
            return

         # DASHBOARD

        if page == "Dashboard":
            self.create_dashboard()
            return

        # FACE TRAINING WORKFLOW

        if page == "Face Training":

            student_id = ctk.CTkInputDialog(
                text="Enter Student ID:",
                title="Face Training"
            ).get_input()

            if not student_id:
                return

            student_id = student_id.strip()

            if not student_id:
                return

            # CHECK STUDENT REGISTRATION

            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT student_id FROM students WHERE student_id = ?",
                (student_id,)
            )

            student = cursor.fetchone()
            conn.close()

            if student is None:

                messagebox.showerror(
                    "Student Not Found",
                    "Please register the student first!",
                    parent=self
                )

                return

            # STUDENT REGISTERED

            student_path = os.path.join(
                "dataset",
                "student_images",
                student_id
            )

            os.makedirs(student_path, exist_ok=True)

            # START WEBCAM FOR THIS STUDENT

            try:

                project_path = os.path.dirname(
                    os.path.abspath(__file__)
                )

                messagebox.showinfo(
                    "Student Verified",
                    "Student registered successfully!\n\n"
                    "Webcam is starting.\n\n"
                    "Press S to capture images.\n"
                    "Press Q when finished.",
                    parent=self
                )

                subprocess.Popen(
                    [
                        sys.executable,
                        os.path.join(project_path, "face_capture.py"),
                        student_id
                    ],
                    cwd=project_path
                )

            except Exception as e:

                messagebox.showerror(
                    "Face Capture Error",
                    str(e),
                    parent=self
                )

            return

        # FACE RECOGNITION

        if page == "Face Recognition":

            project_path = os.path.dirname(
                os.path.abspath(__file__)
            )

            subprocess.Popen(
                [
                    sys.executable,
                    os.path.join(project_path, "face_recognition.py")
                ],
                cwd=project_path
            )

            return

        # ATTENDANCE RECORDS

        if page == "Attendance Records":
            self.create_attendance_records()
            return

        # REPORTS

        if page == "Reports":
            self.create_reports()
            return

        # SETTINGS

        if page == "Settings":
            self.create_settings()
            return

        # STUDENT REGISTRATION

        if page == "Student Registration":

            project_path = os.path.dirname(
                os.path.abspath(__file__)
            )

            subprocess.Popen(
                [
                    sys.executable,
                    os.path.join(project_path, "student_registration.py")
                ],
                cwd=project_path
            )

            return


if __name__ == "__main__":

    app = AttendanceSystem()
    app.mainloop()
