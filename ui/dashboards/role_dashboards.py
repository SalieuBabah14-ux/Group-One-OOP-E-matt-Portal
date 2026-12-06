"""Role-specific Dashboard View (Administrator, Registrar, Instructor, Accountant, Student)."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QTableWidget, QPushButton, QMessageBox
)
from config.theme import PALETTE
from db_layer.db_manager import DatabaseManager
from db_layer.auth_manager import AuthenticatedUser
from ui.widgets import StatCard, populate_table


class DashboardPage(QWidget):
    def __init__(self, db: DatabaseManager, user: AuthenticatedUser) -> None:
        super().__init__()
        self._db = db
        self._user = user
        self._build_ui()
        self.refresh_data()

    def _build_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        header_row = QHBoxLayout()
        title_box = QVBoxLayout()
        lbl_welcome = QLabel(f"Welcome to E-MATT Management System — {self._user.role_name} Workspace")
        lbl_welcome.setStyleSheet("font-size: 20px; font-weight: 700; color: #0A2540;")
        lbl_sub = QLabel(self._role_subtitle())
        lbl_sub.setStyleSheet("color: #475569; font-size: 13px;")
        title_box.addWidget(lbl_welcome)
        title_box.addWidget(lbl_sub)

        btn_refresh = QPushButton("Refresh Live Metrics")
        btn_refresh.setObjectName("PrimaryBtn")
        btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_refresh.setStyleSheet(f"""
            QPushButton {{
                background-color: {PALETTE['royal_blue']};
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: #1D4ED8;
            }}
            QPushButton:pressed {{
                background-color: #1E40AF;
            }}
        """)
        btn_refresh.clicked.connect(self.refresh_data)

        header_row.addLayout(title_box)
        header_row.addStretch()
        header_row.addWidget(btn_refresh)
        layout.addLayout(header_row)

        # KPI Cards Row
        cards_row = QHBoxLayout()
        cards_row.setSpacing(14)
        self.card_1 = StatCard("Active Students", "0", PALETTE["royal_blue"], "Registered learners")
        self.card_2 = StatCard("Training Courses", "0", PALETTE["bright_cyan"], "Basic & Advanced ICT")
        self.card_3 = StatCard("Graduates", "0", PALETTE["success_green"], "Completed programmes")
        self.card_4 = StatCard("Pending Fees (SLE)", "SLE 0.00", PALETTE["warm_amber"], "Outstanding tuition")

        for c in (self.card_1, self.card_2, self.card_3, self.card_4):
            cards_row.addWidget(c)
        layout.addLayout(cards_row)

        # Recent Activities & Role Overview Table
        activity_card = QFrame()
        activity_card.setObjectName("Card")
        act_layout = QVBoxLayout(activity_card)
        act_layout.setContentsMargins(16, 16, 16, 16)

        self.lbl_table_title = QLabel("Recent System Activities & Audit Trail")
        self.lbl_table_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #0A2540;")
        act_layout.addWidget(self.lbl_table_title)

        self.tbl_activity = QTableWidget()
        act_layout.addWidget(self.tbl_activity)
        layout.addWidget(activity_card, 1)

    def _role_subtitle(self) -> str:
        mapping = {
            "Administrator": "Full system control: users, academics, finances, commercial services, and audit logs.",
            "Registrar": "Student registration, admissions, course enrolments, and student records.",
            "Instructor": "Assigned ICT courses, daily attendance tracking, and assessment grading.",
            "Accountant": "Tuition invoices, SLE fee collections, commercial service billing, and expenses.",
            "Student": "Your profile, enrolled courses, attendance rate, assessment scores, and SLE fee balance.",
        }
        return mapping.get(self._user.role_name, "E-MATT Portal Overview")

    def refresh_data(self) -> None:
        try:
            role = self._user.role_name
            if role == "Student":
                st = self._db.fetch_one(
                    "SELECT student_id, student_code, full_name FROM students WHERE user_id = %s",
                    (self._user.user_id,),
                )
                if not st:
                    self.card_1.set_value("N/A")
                    self.card_2.set_value("0")
                    self.card_3.set_value("0.0% Att / 0.0% Avg")
                    self.card_4.set_value("SLE 0.00")
                    populate_table(self.tbl_activity, ["Info"], [["No student record linked to this account."]])
                    return

                enrolled = self._db.fetch_one(
                    "SELECT COUNT(*) AS c FROM enrollments WHERE student_id = %s",
                    (st["student_id"],),
                )["c"]
                summary = self._db.fetch_one(
                    "SELECT COALESCE(AVG(attendance_rate_pct), 0) AS att, COALESCE(AVG(average_score_pct), 0) AS avg_s FROM vw_student_academic_summary WHERE student_id = %s",
                    (st["student_id"],),
                )
                bal = self._db.fetch_one(
                    "SELECT COALESCE(SUM(balance_due), 0) AS b FROM invoices WHERE student_id = %s",
                    (st["student_id"],),
                )["b"]
                self.card_1.set_value(st["student_code"])
                self.card_2.set_value(str(enrolled))
                self.card_3.set_value(f"{summary['att']:.1f}% Att / {summary['avg_s']:.1f}% Avg")
                self.card_4.set_value(f"SLE {bal:,.2f}")
                rows = self._db.fetch_all(
                    "SELECT course_code, course_name, completion_status, attendance_rate_pct, average_score_pct FROM vw_student_academic_summary WHERE student_id = %s",
                    (st["student_id"],),
                )
                self.lbl_table_title.setText("My Enrolled Programmes & Performance")
                populate_table(
                    self.tbl_activity,
                    ["Course Code", "Programme", "Status", "Attendance %", "Average Score %"],
                    [
                        [r["course_code"], r["course_name"], r["completion_status"], r["attendance_rate_pct"], r["average_score_pct"]]
                        for r in rows
                    ],
                )
                return

            students_cnt = self._db.fetch_one("SELECT COUNT(*) AS c FROM students WHERE status = 'Active'")["c"]
            courses_cnt = self._db.fetch_one("SELECT COUNT(*) AS c FROM courses WHERE is_active = TRUE")["c"]
            grads_cnt = self._db.fetch_one("SELECT COUNT(*) AS c FROM students WHERE status = 'Graduated'")["c"]
            fin = self._db.fetch_one("SELECT * FROM vw_financial_overview")

            pending_sle = fin.get("total_pending_fees_sle", 0) if fin else 0

            self.card_1.set_value(str(students_cnt))
            self.card_2.set_value(str(courses_cnt))
            self.card_3.set_value(str(grads_cnt))
            self.card_4.set_value(f"SLE {pending_sle:,.2f}")

            if role == "Accountant":
                self.lbl_table_title.setText("Recent SLE Tuition Payments & Invoices")
                rows = self._db.fetch_all(
                    """
                    SELECT p.receipt_number, i.invoice_number, s.full_name, p.amount, p.payment_method, p.payment_date::date
                    FROM payments p
                    JOIN invoices i ON i.invoice_id = p.invoice_id
                    JOIN students s ON s.student_id = i.student_id
                    ORDER BY p.payment_date DESC LIMIT 15
                    """
                )
                populate_table(
                    self.tbl_activity,
                    ["Receipt #", "Invoice #", "Student", "Amount (SLE)", "Method", "Date"],
                    [
                        [r["receipt_number"], r["invoice_number"], r["full_name"], f"SLE {r['amount']:,.2f}", r["payment_method"], r["payment_date"]]
                        for r in rows
                    ],
                )
            else:
                self.lbl_table_title.setText("Recent System Activities & Audit Logs")
                logs = self._db.fetch_all(
                    "SELECT log_id, action, table_name, record_id, details::text, created_at::timestamp(0) FROM audit_logs ORDER BY log_id DESC LIMIT 15"
                )
                populate_table(
                    self.tbl_activity,
                    ["Log ID", "Action", "Module/Table", "Record Ref", "Details", "Timestamp"],
                    [
                        [l["log_id"], l["action"], l["table_name"], l["record_id"], l["details"], l["created_at"]]
                        for l in logs
                    ],
                )
        except Exception as exc:
            QMessageBox.warning(self, "Refresh Error", f"Could not refresh live metrics:\n{exc}")