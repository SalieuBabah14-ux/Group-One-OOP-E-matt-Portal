"""Complete CRUD & Operational Modules for E-MATT Management Information System."""
from datetime import date
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QTextDocument
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QFrame, QLabel,
    QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox, QSpinBox,
    QPushButton, QTableWidget, QTextBrowser, QMessageBox, QFileDialog, QTabWidget
)
from db_layer.db_manager import DatabaseManager
from db_layer.auth_manager import AuthenticationManager
from ui.widgets import populate_table


STAFF_STATUS_OPTIONS = [
    "Active",
    "On Leave",
    "Inactive",
    "Sick",
    "Suspended",
    "Terminated",
]

STUDENT_STATUS_OPTIONS = [
    "Active",
    "Graduated",
    "Sick",
    "Deferred",
    "Suspended",
    "Withdrawn",
]


class StaffPage(QWidget):
    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self._db = db
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        top_bar = QHBoxLayout()
        lbl = QLabel("Staff & Faculty Management")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")

        self.cmb_edit_staff_status = QComboBox()
        self.cmb_edit_staff_status.addItems(STAFF_STATUS_OPTIONS)

        btn_update_staff_status = QPushButton("Update Status")
        btn_update_staff_status.setObjectName("PrimaryBtn")
        btn_update_staff_status.clicked.connect(self._update_staff_status)

        top_bar.addWidget(lbl)
        top_bar.addStretch()
        top_bar.addWidget(self.cmb_edit_staff_status)
        top_bar.addWidget(btn_update_staff_status)
        layout.addLayout(top_bar)

        card = QFrame()
        card.setObjectName("Card")
        form_layout = QVBoxLayout(card)
        form_layout.setSpacing(10)

        row_1 = QHBoxLayout()
        self.txt_staff_name = QLineEdit()
        self.txt_staff_name.setPlaceholderText("Full Name *")

        self.cmb_staff_gender = QComboBox()
        self.cmb_staff_gender.addItems(["Male", "Female", "Other"])

        self.cmb_department = QComboBox()
        self.cmb_department.setEditable(True)
        self.cmb_department.addItems(["Administration", "Admissions", "ICT Faculty", "Finance", "Support Services"])

        self.txt_job_title = QLineEdit()
        self.txt_job_title.setPlaceholderText("Job Title *")

        self.txt_specialization = QLineEdit()
        self.txt_specialization.setPlaceholderText("Specialization")

        for w in (self.txt_staff_name, self.cmb_staff_gender, self.cmb_department, self.txt_job_title, self.txt_specialization):
            row_1.addWidget(w)

        row_2 = QHBoxLayout()
        self.txt_staff_email = QLineEdit()
        self.txt_staff_email.setPlaceholderText("Email (@ematt.edu.sl) *")

        self.txt_staff_phone = QLineEdit()
        self.txt_staff_phone.setPlaceholderText("Phone (+232 ...) *")

        self.spn_salary = QDoubleSpinBox()
        self.spn_salary.setRange(0, 10000000)
        self.spn_salary.setPrefix("SLE ")
        self.spn_salary.setValue(3500.00)

        self.cmb_staff_status = QComboBox()
        self.cmb_staff_status.addItems(STAFF_STATUS_OPTIONS)

        btn_add_staff = QPushButton("Add Staff Member")
        btn_add_staff.setObjectName("PrimaryBtn")
        btn_add_staff.clicked.connect(self._add_staff)

        for w in (self.txt_staff_email, self.txt_staff_phone, self.spn_salary, self.cmb_staff_status, btn_add_staff):
            row_2.addWidget(w)

        form_layout.addLayout(row_1)
        form_layout.addLayout(row_2)
        layout.addWidget(card)

        self.table = QTableWidget()
        self.table.cellClicked.connect(self._sync_staff_status_from_row)
        layout.addWidget(self.table)
        self.refresh_data()

    def refresh_data(self) -> None:
        rows = self._db.fetch_all(
            "SELECT staff_code, full_name, department, job_title, specialization, phone, base_salary, status FROM staff ORDER BY staff_code"
        )
        populate_table(
            self.table,
            ["Staff Code", "Full Name", "Department", "Job Title", "Specialization", "Phone", "Salary (SLE)", "Status"],
            [[r["staff_code"], r["full_name"], r["department"], r["job_title"], r["specialization"], r["phone"], f"SLE {r['base_salary']:,.2f}", r["status"]] for r in rows],
        )
        if self.table.rowCount() > 0:
            self._sync_staff_status_from_row(self.table.currentRow() if self.table.currentRow() >= 0 else 0, 0)

    def _sync_staff_status_from_row(self, row: int, _col: int) -> None:
        if row < 0:
            return
        status_item = self.table.item(row, 7)
        if not status_item:
            return
        current_status = status_item.text().strip()
        idx = self.cmb_edit_staff_status.findText(current_status)
        if idx >= 0:
            self.cmb_edit_staff_status.setCurrentIndex(idx)
        elif current_status:
            self.cmb_edit_staff_status.addItem(current_status)
            self.cmb_edit_staff_status.setCurrentText(current_status)

    def _update_staff_status(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select Staff", "Select a staff row first.")
            return

        code_item = self.table.item(row, 0)
        name_item = self.table.item(row, 1)
        if not code_item:
            return

        staff_code = code_item.text().strip()
        staff_name = name_item.text().strip() if name_item else staff_code
        new_status = self.cmb_edit_staff_status.currentText()

        try:
            self._db.execute(
                "UPDATE staff SET status = %s WHERE staff_code = %s",
                (new_status, staff_code),
            )
            self.refresh_data()
            QMessageBox.information(
                self,
                "Status Updated",
                f"{staff_name}'s status is now set to '{new_status}'.",
            )
        except Exception as exc:
            QMessageBox.warning(self, "Status Update Error", str(exc))

    def _next_staff_code(self) -> str:
        existing = self._db.fetch_all("SELECT staff_code FROM staff")
        max_num = 0
        for r in existing:
            code = str(r.get("staff_code") or "")
            if code.startswith("STF-"):
                suffix = code.replace("STF-", "", 1).strip()
                if suffix.isdigit():
                    max_num = max(max_num, int(suffix))
        return f"STF-{max_num + 1:03d}"

    def _add_staff(self) -> None:
        try:
            full_name = self.txt_staff_name.text().strip()
            gender = self.cmb_staff_gender.currentText()
            department = self.cmb_department.currentText().strip()
            job_title = self.txt_job_title.text().strip()
            specialization = self.txt_specialization.text().strip() or None
            email = self.txt_staff_email.text().strip()
            phone = self.txt_staff_phone.text().strip()
            salary = self.spn_salary.value()
            status = self.cmb_staff_status.currentText()

            if not full_name or not department or not job_title or not email or not phone:
                raise ValueError("Full name, department, job title, email, and phone number are required.")

            staff_code = self._next_staff_code()
            self._db.execute(
                """
                INSERT INTO staff (staff_code, full_name, gender, email, department, job_title, specialization, phone, base_salary, status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (staff_code, full_name, gender, email, department, job_title, specialization, phone, salary, status),
            )

            self.txt_staff_name.clear()
            self.cmb_staff_gender.setCurrentIndex(0)
            self.txt_job_title.clear()
            self.txt_specialization.clear()
            self.txt_staff_email.clear()
            self.txt_staff_phone.clear()
            self.spn_salary.setValue(3500.00)
            self.cmb_staff_status.setCurrentIndex(0)

            self.refresh_data()
            QMessageBox.information(self, "Staff Added", f"{full_name} added with code {staff_code}.")
        except Exception as exc:
            QMessageBox.warning(self, "Staff Error", str(exc))


class StudentsPage(QWidget):
    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self._db = db
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()
        lbl = QLabel("Student Directory & Records")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")

        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search by student code or name...")
        self.txt_search.textChanged.connect(self.refresh_data)

        self.cmb_status = QComboBox()
        self.cmb_status.addItems(STUDENT_STATUS_OPTIONS)

        btn_update_status = QPushButton("Update Status")
        btn_update_status.setObjectName("PrimaryBtn")
        btn_update_status.clicked.connect(self._update_student_status)

        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(self.txt_search)
        top.addWidget(self.cmb_status)
        top.addWidget(btn_update_status)
        layout.addLayout(top)

        self.table = QTableWidget()
        self.table.cellClicked.connect(self._sync_status_from_row)
        layout.addWidget(self.table)
        self.refresh_data()

    def refresh_data(self) -> None:
        q = f"%{self.txt_search.text().strip()}%"
        rows = self._db.fetch_all(
            """
            SELECT student_id, student_code, full_name, gender, phone, email, address, registration_date, status
            FROM students
            WHERE full_name ILIKE %s OR student_code ILIKE %s
            ORDER BY student_id DESC
            """,
            (q, q),
        )
        populate_table(
            self.table,
            ["ID", "Student Code", "Full Name", "Gender", "Phone", "Email", "Address", "Reg. Date", "Status"],
            [[r["student_id"], r["student_code"], r["full_name"], r["gender"], r["phone"], r["email"], r["address"], r["registration_date"], r["status"]] for r in rows],
        )
        if self.table.rowCount() > 0:
            self._sync_status_from_row(self.table.currentRow() if self.table.currentRow() >= 0 else 0, 0)

    def _sync_status_from_row(self, row: int, _col: int) -> None:
        if row < 0:
            return
        status_item = self.table.item(row, 8)
        if not status_item:
            return
        current_status = status_item.text().strip()
        idx = self.cmb_status.findText(current_status)
        if idx >= 0:
            self.cmb_status.setCurrentIndex(idx)
        elif current_status:
            self.cmb_status.addItem(current_status)
            self.cmb_status.setCurrentText(current_status)

    def _update_student_status(self) -> None:
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.information(self, "Select Student", "Select a student row first.")
            return

        id_item = self.table.item(row, 0)
        name_item = self.table.item(row, 2)
        if not id_item:
            return

        sid = int(id_item.text())
        student_name = name_item.text() if name_item else f"ID {sid}"
        new_status = self.cmb_status.currentText()

        try:
            self._db.execute(
                "UPDATE students SET status = %s WHERE student_id = %s",
                (new_status, sid),
            )
            self.refresh_data()
            QMessageBox.information(
                self,
                "Status Updated",
                f"{student_name}'s status is now set to '{new_status}'.",
            )
        except Exception as exc:
            QMessageBox.warning(self, "Status Update Error", str(exc))


class CoursesPage(QWidget):
    def __init__(self, db: DatabaseManager, auth: AuthenticationManager) -> None:
        super().__init__()
        self._db = db
        self._auth = auth
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl = QLabel("Training Programmes — Basic & Advanced Computer Skills (SLE)")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")
        layout.addWidget(lbl)

        if self._auth.current_user and self._auth.current_user.role_name in ("Administrator", "Registrar"):
            card = QFrame()
            card.setObjectName("Card")
            form_row = QHBoxLayout(card)
            self.txt_code = QLineEdit()
            self.txt_code.setPlaceholderText("Code (e.g. ACS-207)")
            self.txt_name = QLineEdit()
            self.txt_name.setPlaceholderText("Course Title")
            self.cmb_cat = QComboBox()
            self.cmb_cat.addItems(["Basic Computer Skills", "Advanced Computer Skills"])
            self.spn_weeks = QSpinBox()
            self.spn_weeks.setRange(1, 52)
            self.spn_weeks.setValue(6)
            self.spn_fee = QDoubleSpinBox()
            self.spn_fee.setRange(0, 100000)
            self.spn_fee.setPrefix("SLE ")
            self.spn_fee.setValue(1000.00)
            btn_add = QPushButton("Add Course")
            btn_add.setObjectName("PrimaryBtn")
            btn_add.clicked.connect(self._add_course)
            for w in (self.txt_code, self.txt_name, self.cmb_cat, self.spn_weeks, self.spn_fee, btn_add):
                form_row.addWidget(w)
            layout.addWidget(card)

        self.table = QTableWidget()
        layout.addWidget(self.table)
        self.refresh_data()

    def refresh_data(self) -> None:
        rows = self._db.fetch_all(
            """
            SELECT c.course_code, c.course_name, c.category, c.duration_weeks, c.tuition_fee,
                   COALESCE(s.full_name, 'Unassigned') AS instructor
            FROM courses c
            LEFT JOIN staff s ON s.staff_id = c.instructor_id
            ORDER BY c.course_code
            """
        )
        populate_table(
            self.table,
            ["Code", "Programme Name", "Category", "Weeks", "Tuition Fee (SLE)", "Instructor"],
            [[r["course_code"], r["course_name"], r["category"], r["duration_weeks"], f"SLE {r['tuition_fee']:,.2f}", r["instructor"]] for r in rows],
        )

    def _add_course(self) -> None:
        try:
            self._db.execute(
                "INSERT INTO courses (course_code, course_name, category, duration_weeks, tuition_fee) VALUES (%s, %s, %s, %s, %s)",
                (self.txt_code.text().strip(), self.txt_name.text().strip(), self.cmb_cat.currentText(), self.spn_weeks.value(), self.spn_fee.value()),
            )
            self.txt_code.clear()
            self.txt_name.clear()
            self.refresh_data()
        except Exception as exc:
            QMessageBox.warning(self, "Course Error", str(exc))


class RegistrationPage(QWidget):
    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self._db = db
        self._photo_path = ""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)

        lbl = QLabel("Student Registration & Course Enrolment")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")
        layout.addWidget(lbl)

        card = QFrame()
        card.setObjectName("Card")
        form = QFormLayout(card)
        form.setContentsMargins(20, 20, 20, 20)
        form.setSpacing(10)

        self.txt_name = QLineEdit()
        self.dt_dob = QDateEdit(QDate(2003, 1, 1))
        self.dt_dob.setCalendarPopup(True)
        self.cmb_gender = QComboBox()
        self.cmb_gender.addItems(["Male", "Female", "Other"])
        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("+232 ...")
        self.txt_email = QLineEdit()
        self.txt_address = QLineEdit()
        self.cmb_course = QComboBox()
        self.dt_reg = QDateEdit(QDate.currentDate())
        self.dt_reg.setCalendarPopup(True)

        photo_row = QHBoxLayout()
        self.lbl_photo = QLabel("No photograph selected")
        btn_photo = QPushButton("Browse Photo...")
        btn_photo.clicked.connect(self._pick_photo)
        photo_row.addWidget(self.lbl_photo)
        photo_row.addWidget(btn_photo)

        form.addRow("Full Name *:", self.txt_name)
        form.addRow("Date of Birth *:", self.dt_dob)
        form.addRow("Gender *:", self.cmb_gender)
        form.addRow("Phone Number *:", self.txt_phone)
        form.addRow("Email Address:", self.txt_email)
        form.addRow("Residential Address *:", self.txt_address)
        form.addRow("Select Training Course *:", self.cmb_course)
        form.addRow("Registration Date *:", self.dt_reg)
        form.addRow("Student Photograph:", photo_row)

        btn_submit = QPushButton("Register Student & Generate SLE Invoice")
        btn_submit.setObjectName("PrimaryBtn")
        btn_submit.clicked.connect(self._register_student)
        form.addRow("", btn_submit)

        layout.addWidget(card)
        layout.addStretch()
        self.refresh_data()

    def refresh_data(self) -> None:
        self.cmb_course.clear()
        courses = self._db.fetch_all("SELECT course_id, course_code, course_name, tuition_fee FROM courses WHERE is_active = TRUE ORDER BY course_code")
        for c in courses:
            self.cmb_course.addItem(f"{c['course_code']} — {c['course_name']} (SLE {c['tuition_fee']:,.2f})", c["course_id"])

    def _pick_photo(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Select Student Photo", "", "Images (*.png *.jpg *.jpeg)")
        if path:
            self._photo_path = path
            self.lbl_photo.setText(path)

    def _register_student(self) -> None:
        try:
            full_name = self.txt_name.text().strip()
            phone = self.txt_phone.text().strip()
            address = self.txt_address.text().strip()
            if not full_name or not phone or not address:
                raise ValueError("Full name, phone number, and address are required.")

            nxt_row = self._db.fetch_one("SELECT COALESCE(MAX(student_id), 0) + 1 AS nxt FROM students")
            nxt_num = nxt_row["nxt"] if nxt_row else 1
            code = f"EMT-{date.today().year}-{nxt_num:03d}"

            st = self._db.fetch_one(
                """
                INSERT INTO students (student_code, full_name, date_of_birth, gender, phone, email, address, photo_path, registration_date)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                RETURNING student_id
                """,
                (
                    code,
                    full_name,
                    self.dt_dob.date().toPyDate(),
                    self.cmb_gender.currentText(),
                    phone,
                    self.txt_email.text().strip() or None,
                    address,
                    self._photo_path or None,
                    self.dt_reg.date().toPyDate(),
                ),
                commit=True,
            )
            if not st or not st.get("student_id"):
                raise RuntimeError("Failed to retrieve newly created student ID.")

            course_id = self.cmb_course.currentData()
            if course_id:
                self._db.execute(
                    "INSERT INTO enrollments (student_id, course_id, enrollment_date) VALUES (%s, %s, %s)",
                    (st["student_id"], course_id, self.dt_reg.date().toPyDate()),
                )

            QMessageBox.information(
                self,
                "Registration Complete",
                f"Student {full_name} registered with ID {code}.\n"
                "Tuition invoice in SLE was automatically generated.",
            )
            self.txt_name.clear()
            self.txt_phone.clear()
            self.txt_email.clear()
            self.txt_address.clear()
            self._photo_path = ""
            self.lbl_photo.setText("No photograph selected")
        except Exception as exc:
            QMessageBox.warning(self, "Registration Error", str(exc))


class AttendanceResultsPage(QWidget):
    def __init__(self, db: DatabaseManager, auth: AuthenticationManager) -> None:
        super().__init__()
        self._db = db
        self._auth = auth
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl = QLabel("Attendance & Academic Results Management")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")
        layout.addWidget(lbl)

        if self._auth.current_user and self._auth.current_user.role_name in ("Administrator", "Instructor"):
            bar = QFrame()
            bar.setObjectName("Card")
            row = QHBoxLayout(bar)
            self.cmb_enrollment = QComboBox()
            self.cmb_att = QComboBox()
            self.cmb_att.addItems(["Present", "Absent", "Late", "Excused"])
            btn_att = QPushButton("Record Today's Attendance")
            btn_att.setObjectName("PrimaryBtn")
            btn_att.clicked.connect(self._save_attendance)

            self.cmb_assessment = QComboBox()
            self.spn_score = QDoubleSpinBox()
            self.spn_score.setRange(0, 100)
            self.spn_score.setValue(80)
            btn_grade = QPushButton("Save Score (Auto-Grade)")
            btn_grade.setObjectName("SuccessBtn")
            btn_grade.clicked.connect(self._save_result)

            for w in (self.cmb_enrollment, self.cmb_att, btn_att, self.cmb_assessment, self.spn_score, btn_grade):
                row.addWidget(w)
            layout.addWidget(bar)

        self.table = QTableWidget()
        layout.addWidget(self.table)
        self.refresh_data()

    def refresh_data(self) -> None:
        if hasattr(self, "cmb_enrollment"):
            self.cmb_enrollment.clear()
            enrs = self._db.fetch_all(
                """
                SELECT e.enrollment_id, s.student_code, s.full_name, c.course_code
                FROM enrollments e
                JOIN students s ON s.student_id = e.student_id
                JOIN courses c ON c.course_id = e.course_id
                ORDER BY e.enrollment_id DESC
                """
            )
            for e in enrs:
                self.cmb_enrollment.addItem(f"{e['student_code']} - {e['full_name']} ({e['course_code']})", e["enrollment_id"])

            self.cmb_assessment.clear()
            asms = self._db.fetch_all("SELECT assessment_id, title, max_score FROM assessments ORDER BY assessment_id")
            for a in asms:
                self.cmb_assessment.addItem(f"{a['title']} (Max {a['max_score']})", a["assessment_id"])

        rows = self._db.fetch_all("SELECT * FROM vw_student_academic_summary ORDER BY student_code")
        populate_table(
            self.table,
            ["Student Code", "Student Name", "Course", "Category", "Status", "Attendance %", "Avg Score %"],
            [[r["student_code"], r["full_name"], f"{r['course_code']} - {r['course_name']}", r["category"], r["completion_status"], r["attendance_rate_pct"], r["average_score_pct"]] for r in rows],
        )

    def _save_attendance(self) -> None:
        try:
            enr_id = self.cmb_enrollment.currentData()
            self._db.execute(
                """
                INSERT INTO attendance (enrollment_id, session_date, status)
                VALUES (%s, CURRENT_DATE, %s)
                ON CONFLICT (enrollment_id, session_date) DO UPDATE SET status = EXCLUDED.status
                """,
                (enr_id, self.cmb_att.currentText()),
            )
            self.refresh_data()
        except Exception as exc:
            QMessageBox.warning(self, "Attendance Error", str(exc))

    def _save_result(self) -> None:
        try:
            enr_id = self.cmb_enrollment.currentData()
            asm_id = self.cmb_assessment.currentData()
            self._db.execute(
                """
                INSERT INTO results (enrollment_id, assessment_id, score_obtained, grade_letter)
                VALUES (%s, %s, %s, 'P')
                ON CONFLICT (enrollment_id, assessment_id) DO UPDATE SET score_obtained = EXCLUDED.score_obtained
                """,
                (enr_id, asm_id, self.spn_score.value()),
            )
            self.refresh_data()
        except Exception as exc:
            QMessageBox.warning(self, "Grading Error", str(exc))


class PaymentsPage(QWidget):
    def __init__(self, db: DatabaseManager, auth: AuthenticationManager) -> None:
        super().__init__()
        self._db = db
        self._auth = auth
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl = QLabel("Student Fee Invoices & Payments (Sierra Leone Leone — SLE)")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")
        layout.addWidget(lbl)

        if self._auth.current_user and self._auth.current_user.role_name in ("Administrator", "Accountant"):
            bar = QFrame()
            bar.setObjectName("Card")
            row = QHBoxLayout(bar)
            self.cmb_invoice = QComboBox()
            self.spn_amount = QDoubleSpinBox()
            self.spn_amount.setRange(1, 1000000)
            self.spn_amount.setPrefix("SLE ")
            self.spn_amount.setValue(500.00)
            self.cmb_method = QComboBox()
            self.cmb_method.addItems(["Cash", "Orange Money", "Afrimoney", "Bank Transfer", "Card"])
            self.txt_notes = QLineEdit()
            self.txt_notes.setPlaceholderText("Receipt note...")
            btn_pay = QPushButton("Record SLE Payment")
            btn_pay.setObjectName("SuccessBtn")
            btn_pay.clicked.connect(self._record_payment)
            for w in (self.cmb_invoice, self.spn_amount, self.cmb_method, self.txt_notes, btn_pay):
                row.addWidget(w)
            layout.addWidget(bar)

        self.table = QTableWidget()
        layout.addWidget(self.table)
        self.refresh_data()

    def refresh_data(self) -> None:
        if hasattr(self, "cmb_invoice"):
            self.cmb_invoice.clear()
            open_inv = self._db.fetch_all(
                """
                SELECT i.invoice_id, i.invoice_number, s.full_name, i.balance_due
                FROM invoices i
                JOIN students s ON s.student_id = i.student_id
                WHERE i.balance_due > 0
                ORDER BY i.invoice_id DESC
                """
            )
            for inv in open_inv:
                self.cmb_invoice.addItem(
                    f"{inv['invoice_number']} — {inv['full_name']} (Bal: SLE {inv['balance_due']:,.2f})",
                    inv["invoice_id"],
                )

        rows = self._db.fetch_all(
            """
            SELECT i.invoice_number, s.student_code, s.full_name, i.total_amount, i.amount_paid, i.balance_due, i.status
            FROM invoices i
            JOIN students s ON s.student_id = i.student_id
            ORDER BY i.invoice_id DESC
            """
        )
        populate_table(
            self.table,
            ["Invoice #", "Student Code", "Student Name", "Total (SLE)", "Paid (SLE)", "Balance (SLE)", "Status"],
            [[r["invoice_number"], r["student_code"], r["full_name"], f"SLE {r['total_amount']:,.2f}", f"SLE {r['amount_paid']:,.2f}", f"SLE {r['balance_due']:,.2f}", r["status"]] for r in rows],
        )

    def _record_payment(self) -> None:
        try:
            inv_id = self.cmb_invoice.currentData()
            if not inv_id:
                raise ValueError("No open invoice selected.")
            uid = self._auth.current_user.user_id if self._auth.current_user else None
            self._db.call_procedure(
                "sp_record_payment",
                (inv_id, self.spn_amount.value(), self.cmb_method.currentText(), uid, self.txt_notes.text().strip() or None),
            )
            self.txt_notes.clear()
            self.refresh_data()
            QMessageBox.information(self, "Payment Recorded", "SLE payment processed and invoice balance updated.")
        except Exception as exc:
            QMessageBox.warning(self, "Payment Error", str(exc))


class ComputerServicesPage(QWidget):
    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self._db = db
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl = QLabel("Commercial Computer Services & Customer Orders (SLE)")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")
        layout.addWidget(lbl)

        bar = QFrame()
        bar.setObjectName("Card")
        row = QHBoxLayout(bar)
        self.cmb_service = QComboBox()
        self.txt_cust = QLineEdit()
        self.txt_cust.setPlaceholderText("Customer / Organization Name")
        self.txt_phone = QLineEdit()
        self.txt_phone.setPlaceholderText("Phone")
        self.spn_qty = QSpinBox()
        self.spn_qty.setRange(1, 500)
        self.cmb_paid = QComboBox()
        self.cmb_paid.addItems(["Paid", "Unpaid"])
        btn_order = QPushButton("Create Service Order")
        btn_order.setObjectName("PrimaryBtn")
        btn_order.clicked.connect(self._create_order)
        for w in (self.cmb_service, self.txt_cust, self.txt_phone, self.spn_qty, self.cmb_paid, btn_order):
            row.addWidget(w)
        layout.addWidget(bar)

        tabs = QTabWidget()
        self.tbl_orders = QTableWidget()
        self.tbl_catalog = QTableWidget()
        tabs.addTab(self.tbl_orders, "Customer Service Orders")
        tabs.addTab(self.tbl_catalog, "Service Price Catalog (SLE)")
        layout.addWidget(tabs)
        self.refresh_data()

    def refresh_data(self) -> None:
        self.cmb_service.clear()
        services = self._db.fetch_all("SELECT service_id, service_code, service_name, category, unit_price FROM services WHERE is_active = TRUE ORDER BY service_code")
        for s in services:
            self.cmb_service.addItem(f"{s['service_name']} (SLE {s['unit_price']:,.2f})", s["service_id"])

        populate_table(
            self.tbl_catalog,
            ["Code", "Service Name", "Category", "Unit Price (SLE)"],
            [[s["service_code"], s["service_name"], s["category"], f"SLE {s['unit_price']:,.2f}"] for s in services],
        )

        orders = self._db.fetch_all(
            """
            SELECT o.order_number, s.service_name, o.customer_name, o.quantity, o.total_price, o.payment_status, o.order_status
            FROM service_orders o
            JOIN services s ON s.service_id = o.service_id
            ORDER BY o.order_id DESC
            """
        )
        populate_table(
            self.tbl_orders,
            ["Order #", "Service", "Customer", "Qty", "Total (SLE)", "Payment", "Progress"],
            [[o["order_number"], o["service_name"], o["customer_name"], o["quantity"], f"SLE {o['total_price']:,.2f}", o["payment_status"], o["order_status"]] for o in orders],
        )

    def _create_order(self) -> None:
        try:
            cust = self.txt_cust.text().strip()
            if not cust:
                raise ValueError("Customer name is required.")
            service_id = self.cmb_service.currentData()
            svc = self._db.fetch_one("SELECT unit_price FROM services WHERE service_id = %s", (service_id,))
            unit_price = float(svc["unit_price"]) if svc else 0.0
            qty = self.spn_qty.value()
            total_price = unit_price * qty
            nxt = self._db.fetch_one("SELECT COUNT(*) + 1 AS n FROM service_orders")["n"]
            ord_no = f"ORD-{date.today().year}-{nxt:03d}"
            self._db.execute(
                """
                INSERT INTO service_orders (order_number, service_id, customer_name, customer_phone, quantity, total_price, payment_status)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
                """,
                (ord_no, service_id, cust, self.txt_phone.text().strip() or None, qty, total_price, self.cmb_paid.currentText()),
            )
            self.txt_cust.clear()
            self.txt_phone.clear()
            self.spn_qty.setValue(1)
            self.refresh_data()
        except Exception as exc:
            QMessageBox.warning(self, "Order Error", str(exc))


class ReportsPage(QWidget):
    """Printable / exportable operational reports for E-MATT MIS."""

    def __init__(self, db: DatabaseManager) -> None:
        super().__init__()
        self._db = db
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()
        lbl = QLabel("Institutional & Financial Reports (SLE)")
        lbl.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")

        self.cmb_report = QComboBox()
        self.cmb_report.addItems([
            "Student Academic Summary",
            "Invoices & Fee Balances (SLE)",
            "Service Orders Summary (SLE)",
        ])
        self.cmb_report.currentIndexChanged.connect(self.refresh_data)

        btn_refresh = QPushButton("Refresh")
        btn_refresh.clicked.connect(self.refresh_data)

        btn_print = QPushButton("Print Report")
        btn_print.setObjectName("PrimaryBtn")
        btn_print.clicked.connect(self._print_report)

        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(self.cmb_report)
        top.addWidget(btn_refresh)
        top.addWidget(btn_print)
        layout.addLayout(top)

        self.preview = QTextBrowser()
        layout.addWidget(self.preview)
        self.refresh_data()

    def refresh_data(self) -> None:
        choice = self.cmb_report.currentText()
        html = f"<h2>E-MATT Computer Training School — {choice}</h2><p>Generated: {date.today().isoformat()}</p>"
        try:
            if choice == "Student Academic Summary":
                rows = self._db.fetch_all("SELECT * FROM vw_student_academic_summary ORDER BY student_code")
                html += "<table border='1' cellspacing='0' cellpadding='6' width='100%'><tr><th>Code</th><th>Name</th><th>Course</th><th>Status</th><th>Attendance %</th><th>Avg %</th></tr>"
                for r in rows:
                    html += f"<tr><td>{r['student_code']}</td><td>{r['full_name']}</td><td>{r['course_code']} - {r['course_name']}</td><td>{r['completion_status']}</td><td>{r['attendance_rate_pct']}</td><td>{r['average_score_pct']}</td></tr>"
                html += "</table>"
            elif choice == "Invoices & Fee Balances (SLE)":
                rows = self._db.fetch_all(
                    """
                    SELECT i.invoice_number, s.student_code, s.full_name, i.total_amount, i.amount_paid, i.balance_due, i.status
                    FROM invoices i JOIN students s ON s.student_id = i.student_id ORDER BY i.invoice_id DESC
                    """
                )
                html += "<table border='1' cellspacing='0' cellpadding='6' width='100%'><tr><th>Invoice #</th><th>Student</th><th>Total (SLE)</th><th>Paid (SLE)</th><th>Balance (SLE)</th><th>Status</th></tr>"
                for r in rows:
                    html += f"<tr><td>{r['invoice_number']}</td><td>{r['student_code']} - {r['full_name']}</td><td>SLE {r['total_amount']:,.2f}</td><td>SLE {r['amount_paid']:,.2f}</td><td>SLE {r['balance_due']:,.2f}</td><td>{r['status']}</td></tr>"
                html += "</table>"
            else:
                rows = self._db.fetch_all(
                    """
                    SELECT o.order_number, s.service_name, o.customer_name, o.quantity, o.total_price, o.payment_status
                    FROM service_orders o JOIN services s ON s.service_id = o.service_id ORDER BY o.order_id DESC
                    """
                )
                html += "<table border='1' cellspacing='0' cellpadding='6' width='100%'><tr><th>Order #</th><th>Service</th><th>Customer</th><th>Qty</th><th>Total (SLE)</th><th>Payment</th></tr>"
                for r in rows:
                    html += f"<tr><td>{r['order_number']}</td><td>{r['service_name']}</td><td>{r['customer_name']}</td><td>{r['quantity']}</td><td>SLE {r['total_price']:,.2f}</td><td>{r['payment_status']}</td></tr>"
                html += "</table>"
        except Exception as exc:
            html += f"<p style='color:red;'>Error loading report: {exc}</p>"
        self.preview.setHtml(html)

    def _print_report(self) -> None:
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        dialog = QPrintDialog(printer, self)
        if dialog.exec() == QPrintDialog.DialogCode.Accepted:
            doc = QTextDocument()
            doc.setHtml(self.preview.toHtml())
            doc.print(printer)


class UserProvisioningPage(QWidget):
    """Admin-only user account creation, listing, and password reset."""

    def __init__(self, db: DatabaseManager, auth: AuthenticationManager) -> None:
        super().__init__()
        self._db = db
        self._auth = auth

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)

        lbl_title = QLabel("User Account Provisioning & Password Management")
        lbl_title.setStyleSheet("font-size: 18px; font-weight: 700; color: #0A2540;")
        layout.addWidget(lbl_title)

        create_card = QFrame()
        create_card.setObjectName("Card")
        create_row = QHBoxLayout(create_card)
        create_row.setSpacing(8)

        self.txt_new_username = QLineEdit()
        self.txt_new_username.setPlaceholderText("Username *")

        self.txt_new_email = QLineEdit()
        self.txt_new_email.setPlaceholderText("Email (@ematt.edu.sl) *")

        self.txt_new_password = QLineEdit()
        self.txt_new_password.setPlaceholderText("Initial Password *")
        self.txt_new_password.setEchoMode(QLineEdit.EchoMode.Password)

        self.cmb_role = QComboBox()
        self.cmb_role.addItems(["Administrator", "Registrar", "Instructor", "Accountant", "Student"])

        self.btn_create_user = QPushButton("Create User")
        self.btn_create_user.setObjectName("PrimaryBtn")
        self.btn_create_user.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_create_user.clicked.connect(self._create_user)

        for widget in (
            self.txt_new_username,
            self.txt_new_email,
            self.txt_new_password,
            self.cmb_role,
            self.btn_create_user,
        ):
            create_row.addWidget(widget)

        layout.addWidget(create_card)

        self.users_table = QTableWidget()
        layout.addWidget(self.users_table)

        reset_card = QFrame()
        reset_card.setObjectName("Card")
        reset_row = QHBoxLayout(reset_card)
        reset_row.setSpacing(8)

        self.txt_reset_password = QLineEdit()
        self.txt_reset_password.setPlaceholderText("New Password for Selected User")
        self.txt_reset_password.setEchoMode(QLineEdit.EchoMode.Password)

        self.btn_reset_password = QPushButton("Reset Selected Password (Admin Only)")
        self.btn_reset_password.setObjectName("PrimaryBtn")
        self.btn_reset_password.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_reset_password.clicked.connect(self._reset_selected_password)

        reset_row.addWidget(self.txt_reset_password)
        reset_row.addWidget(self.btn_reset_password)
        layout.addWidget(reset_card)

        is_admin = bool(self._auth.current_user and self._auth.current_user.role_name == "Administrator")
        self.btn_create_user.setEnabled(is_admin)
        self.btn_reset_password.setEnabled(is_admin)

        self.refresh_data()

    def refresh_data(self) -> None:
        rows = self._db.fetch_all(
            """
            SELECT u.user_id, u.username, u.email, r.role_name, u.is_active, u.last_login
            FROM users u
            JOIN roles r ON r.role_id = u.role_id
            ORDER BY u.user_id
            """
        )
        populate_table(
            self.users_table,
            ["User ID", "Username", "Email", "Role", "Active", "Last Login"],
            [
                [
                    r["user_id"],
                    r["username"],
                    r["email"],
                    r["role_name"],
                    "Yes" if r["is_active"] else "No",
                    str(r["last_login"]) if r["last_login"] else "Never",
                ]
                for r in rows
            ],
        )

    def _create_user(self) -> None:
        try:
            username = self.txt_new_username.text().strip()
            email = self.txt_new_email.text().strip()
            password = self.txt_new_password.text()
            role_name = self.cmb_role.currentText().strip()

            self._auth.create_user_account(username, email, password, role_name)

            self.txt_new_username.clear()
            self.txt_new_email.clear()
            self.txt_new_password.clear()
            self.cmb_role.setCurrentIndex(0)

            self.refresh_data()
            QMessageBox.information(
                self,
                "User Created",
                f"Account '{username}' ({role_name}) has been created.",
            )
        except Exception as exc:
            QMessageBox.warning(self, "User Provisioning Error", str(exc))

    def _reset_selected_password(self) -> None:
        try:
            row = self.users_table.currentRow()
            if row < 0:
                raise ValueError("Select a user row from the table first.")

            user_id_item = self.users_table.item(row, 0)
            username_item = self.users_table.item(row, 1)
            if not user_id_item:
                raise ValueError("Unable to read selected user ID.")

            user_id = int(user_id_item.text())
            username = username_item.text() if username_item else str(user_id)
            new_password = self.txt_reset_password.text()

            self._auth.reset_user_password(user_id, new_password)
            self.txt_reset_password.clear()

            QMessageBox.information(
                self,
                "Password Reset",
                f"Password for '{username}' has been updated.",
            )
        except Exception as exc:
            QMessageBox.warning(self, "Password Reset Error", str(exc))


SettingsPage = UserProvisioningPage