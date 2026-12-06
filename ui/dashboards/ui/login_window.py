"""Role-based Login Window for E-MATT Computer Training School."""
from pathlib import Path
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLabel,
    QLineEdit, QCheckBox, QPushButton, QMessageBox
)
from config.theme import PALETTE
from db_layer.auth_manager import AuthenticationManager, AuthenticatedUser


class LoginWindow(QWidget):
    login_successful = pyqtSignal(object)

    def __init__(self, auth_manager: AuthenticationManager) -> None:
        super().__init__()
        self._auth = auth_manager
        self.setWindowTitle("E-MATT Computer Training School — System Login")
        self.setMinimumSize(900, 560)
        self._set_window_icon()
        self._build_ui()

    def _set_window_icon(self) -> None:
        # Update "assets/ematt_icon.ico" to match your icon filename inside the project
        project_root = Path(__file__).resolve().parent.parent
        for rel in ("assets/ematt_icon.ico", "assets/ematt_logo.png"):
            icon_path = project_root / rel
            if icon_path.exists():
                self.setWindowIcon(QIcon(str(icon_path)))
                break

    def _build_ui(self) -> None:
        root = QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Left Brand Panel
        brand_panel = QFrame()
        brand_panel.setStyleSheet(f"background-color: {PALETTE['deep_navy']};")
        brand_layout = QVBoxLayout(brand_panel)
        brand_layout.setContentsMargins(48, 48, 48, 48)
        brand_layout.setSpacing(16)

        badge = QLabel("E-MATT")
        badge.setStyleSheet(
            f"background-color: {PALETTE['royal_blue']}; color: white; font-size: 28px; "
            "font-weight: 800; padding: 12px 20px; border-radius: 10px;"
        )
        badge.setFixedWidth(160)
        brand_layout.addWidget(badge)

        title = QLabel("COMPUTER TRAINING SCHOOL\nMANAGEMENT SYSTEM")
        title.setStyleSheet("color: white; font-size: 22px; font-weight: 700; margin-top: 12px;")
        brand_layout.addWidget(title)

        tagline = QLabel("Empowering Digital Skills\nLearn. Create. Innovate. Grow.")
        tagline.setStyleSheet(f"color: {PALETTE['bright_cyan']}; font-size: 15px; font-weight: 600;")
        brand_layout.addWidget(tagline)

        desc = QLabel(
            "• Student Registration & Academic Records\n"
            "• Basic & Advanced Computer Training Programmes\n"
            "• Attendance, Assessments & Results Tracking\n"
            "• SLE Fee Billing, Payments & Commercial ICT Services\n"
            "• Role-Based Access Control (Admin, Registrar, Instructor, Accountant, Student)"
        )
        desc.setStyleSheet("color: #CBD5E1; font-size: 13px; line-height: 1.6; margin-top: 16px;")
        brand_layout.addWidget(desc)
        brand_layout.addStretch()

        footer = QLabel("E-MATT © 2026 | Freetown, Sierra Leone")
        footer.setStyleSheet("color: #94A3B8; font-size: 12px;")
        brand_layout.addWidget(footer)

        # Right Login Form Panel
        form_panel = QFrame()
        form_panel.setStyleSheet(f"background-color: {PALETTE['light_grey']};")
        form_outer = QVBoxLayout(form_panel)
        form_outer.setAlignment(Qt.AlignmentFlag.AlignCenter)

        card = QFrame()
        card.setObjectName("Card")
        card.setFixedWidth(390)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(32, 32, 32, 32)
        card_layout.setSpacing(14)

        lbl_head = QLabel("System Login")
        lbl_head.setStyleSheet("font-size: 22px; font-weight: 700; color: #0A2540;")
        card_layout.addWidget(lbl_head)

        lbl_sub = QLabel("Sign in with your Administrator-issued credentials")
        lbl_sub.setStyleSheet("color: #64748B; font-size: 12px;")
        card_layout.addWidget(lbl_sub)

        self.txt_user = QLineEdit()
        self.txt_user.setPlaceholderText("Username or Email (e.g., admin)")
        self.txt_user.setText("admin")
        card_layout.addWidget(QLabel("Username / Email"))
        card_layout.addWidget(self.txt_user)

        self.txt_pass = QLineEdit()
        self.txt_pass.setEchoMode(QLineEdit.EchoMode.Password)
        self.txt_pass.setPlaceholderText("Enter password")
        self.txt_pass.setText("Admin@123")
        self.txt_pass.returnPressed.connect(self._handle_login)
        card_layout.addWidget(QLabel("Password"))
        card_layout.addWidget(self.txt_pass)

        options_row = QHBoxLayout()
        self.chk_remember = QCheckBox("Remember me")
        self.chk_remember.setChecked(True)
        btn_forgot = QPushButton("Forgot password?")
        btn_forgot.setFlat(True)
        btn_forgot.setStyleSheet(f"color: {PALETTE['royal_blue']}; font-weight: 600; text-align: right;")
        btn_forgot.clicked.connect(
            lambda: QMessageBox.information(
                self,
                "Password Reset Policy",
                "User accounts are managed centrally.\nPlease contact the System Administrator to reset your password.",
            )
        )
        options_row.addWidget(self.chk_remember)
        options_row.addStretch()
        options_row.addWidget(btn_forgot)
        card_layout.addLayout(options_row)

        btn_login = QPushButton("Sign In to Portal")
        btn_login.setObjectName("PrimaryBtn")
        btn_login.setFixedHeight(40)
        btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_login.setStyleSheet(f"""
            QPushButton {{
                background-color: {PALETTE['royal_blue']};
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: 700;
            }}
            QPushButton:hover {{
                background-color: #1D4ED8;
            }}
            QPushButton:pressed {{
                background-color: #1E40AF;
            }}
        """)
        btn_login.clicked.connect(self._handle_login)
        card_layout.addWidget(btn_login)

        # hint = QLabel("Demo Accounts (Password: Admin@123):\nadmin | registrar | instructor | accountant | student1")
        # hint.setStyleSheet("color: #475569; font-size: 11px; background: #F8FAFC; padding: 8px; border-radius: 6px;")
        # card_layout.addWidget(hint)

        notice = QLabel(
            "Authorized Personnel & Enrolled Students Only.\n"
            "Need an account or assistance? Contact the ICT Admin Office."
        )
        notice.setStyleSheet(
            "color: #475569; font-size: 11px; background: #F8FAFC; "
            "padding: 10px; border-radius: 6px; border: 1px solid #E2E8F0;"
        )
        notice.setWordWrap(True)
        card_layout.addWidget(notice)

        form_outer.addWidget(card)
        root.addWidget(brand_panel, 5)
        root.addWidget(form_panel, 6)

    def _handle_login(self) -> None:
        try:
            user: AuthenticatedUser = self._auth.authenticate(self.txt_user.text(), self.txt_pass.text())
            self.login_successful.emit(user)
        except Exception as exc:
            QMessageBox.warning(self, "Authentication Failed", str(exc))