
import customtkinter as ctk
from tkinter import messagebox
from database import create_tables, add_student, get_students


class StudentRegistration(ctk.CTk):

    def __init__(self):
        super().__init__()

        create_tables()

        self.title("Student Registration - AI Attendance")
        self.geometry("850x650")
        self.configure(fg_color="#101827")

        self.create_interface()
        self.load_students()

    def create_interface(self):

        ctk.CTkLabel(
            self,
            text="Student Registration",
            font=("Arial", 30, "bold")
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            self,
            text="Register students in AI Face Attendance System",
            text_color="gray"
        ).pack(pady=(0, 25))

        form = ctk.CTkFrame(
            self,
            fg_color="#1D2B40",
            corner_radius=15
        )
        form.pack(fill="x", padx=35, pady=10)

        self.student_id = ctk.CTkEntry(
            form,
            placeholder_text="Enter Student ID / Roll Number",
            height=45
        )
        self.student_id.pack(fill="x", padx=25, pady=(25, 12))

        self.name = ctk.CTkEntry(
            form,
            placeholder_text="Enter Student Name",
            height=45
        )
        self.name.pack(fill="x", padx=25, pady=12)

        self.email = ctk.CTkEntry(
            form,
            placeholder_text="Enter Email Address",
            height=45
        )
        self.email.pack(fill="x", padx=25, pady=12)

        ctk.CTkButton(
            form,
            text="REGISTER STUDENT",
            height=45,
            font=("Arial", 15, "bold"),
            command=self.register_student
        ).pack(fill="x", padx=25, pady=(15, 25))

        ctk.CTkLabel(
            self,
            text="Registered Students",
            font=("Arial", 21, "bold")
        ).pack(anchor="w", padx=35, pady=(25, 10))

        self.student_list = ctk.CTkTextbox(
            self,
            height=200,
            fg_color="#1D2B40",
            font=("Arial", 13)
        )
        self.student_list.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=(0, 25)
        )

    def register_student(self):

        student_id = self.student_id.get().strip()
        name = self.name.get().strip()
        email = self.email.get().strip()

        if not student_id or not name:
            messagebox.showwarning(
                "Missing Information",
                "Student ID and Name are required!"
            )
            return

        if email and ("@" not in email or "." not in email):
            messagebox.showwarning(
                "Invalid Email",
                "Please enter a valid email address!"
            )
            return

        success = add_student(student_id, name, email)

        if success:
            messagebox.showinfo(
                "Success",
                "Student registered successfully!"
            )

            self.student_id.delete(0, "end")
            self.name.delete(0, "end")
            self.email.delete(0, "end")

            self.load_students()

        else:
            messagebox.showerror(
                "Registration Error",
                "This Student ID is already registered!"
            )

    def load_students(self):

        self.student_list.configure(state="normal")
        self.student_list.delete("1.0", "end")

        students = get_students()

        for student in students:
            self.student_list.insert(
                "end",
                f"ID: {student[1]} | "
                f"Name: {student[2]} | "
                f"Email: {student[3] or 'N/A'}\n"
            )

        self.student_list.configure(state="disabled")


if __name__ == "__main__":

    app = StudentRegistration()
    app.mainloop()
