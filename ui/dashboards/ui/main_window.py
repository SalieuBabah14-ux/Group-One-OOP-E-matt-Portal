"""Main Desktop Shell with Fixed Sidebar, Top Bar, Stacked Workspace, and Status Bar."""
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QFrame,
    QLabel, QPushButton, QStackedWidget
)
from config.theme import PALETTE
from db_layer.db_manager import DatabaseManager
from db_layer.auth_manager import AuthenticationManager, AuthenticatedUser
from ui.dashboards.role_dashboards import DashboardPage
from ui.pages.modules import (
    StudentsPage, CoursesPage, RegistrationPage, AttendanceResultsPage,
    PaymentsPage, ComputerServicesPage, StaffPage, ReportsPage, SettingsPage
)


class MainWindow(QMainWindow):
    logout_requested = pyqtSignal()

    def __init__(self, db: DatabaseManager, auth: AuthenticationManager, user: AuthenticatedUser) -> None:
        super().__init__()
        self._db = db
        self._auth = auth
        self._user = user
        self._nav_buttons: dict[str, QPushButton] = {}
        self._pages: dict[str, QWidget] = {}

        self.setWindowTitle(f"E-MATT Computer Training School MIS — [{user.role_name}]")
        self.setMinimumSize(1240, 760)
        self._build_ui()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # Fixed Left Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(240)
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(12, 18, 12, 18)
        side_layout.setSpacing(4)

        brand = QLabel("E-MATT")
        brand.setObjectName("BrandTitle")
        brand.setContentsMargins(12, 0, 0, 0)
        sub = QLabel("COMPUTER TRAINING SCHOOL")
        sub.setObjectName("BrandSub")
        sub.setContentsMargins(12, 0, 0, 12)
        side_layout.addWidget(brand)
        side_layout.addWidget(sub)

        menu_header = QLabel("MAIN MENU")
        menu_header.setStyleSheet("color: #94A3B8; font-size: 11px; font-weight: 700; padding: 8px 14px;")
        side_layout.addWidget(menu_header)

        all_modules = {
            "Dashboard": lambda: DashboardPage(self._db, self._user),
            "Students": lambda: StudentsPage(self._db),
            "Courses": lambda: CoursesPage(self._db, self._auth),
            "Registration": lambda: RegistrationPage(self._db),
            "Attendance & Results": lambda: AttendanceResultsPage(self._db, self._auth),
            "Payments": lambda: PaymentsPage(self._db, self._auth),
            "Computer Services": lambda: ComputerServicesPage(self._db),
            "Staff": lambda: StaffPage(self._db),
            "Reports": lambda: ReportsPage(self._db),
            "Settings": lambda: SettingsPage(self._db, self._auth),
        }

        self.stack = QStackedWidget()
        allowed = self._auth.allowed_menus()

        for name, factory in all_modules.items():
            if name not in allowed:
                continue
            btn = QPushButton(name)
            btn.setObjectName("NavButton")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda checked, n=name: self._switch_page(n))
            side_layout.addWidget(btn)
            self._nav_buttons[name] = btn

            page = factory()
            self._pages[name] = page
            self.stack.addWidget(page)

        side_layout.addStretch()

        btn_logout = QPushButton("Sign Out")
        btn_logout.setObjectName("DangerBtn")
        btn_logout.clicked.connect(self._on_logout)
        side_layout.addWidget(btn_logout)

        # Right Column: Top Bar + Workspace + Status Bar
        right_col = QVBoxLayout()
        right_col.setContentsMargins(0, 0, 0, 0)
        right_col.setSpacing(0)

        topbar = QFrame()
        topbar.setObjectName("TopBar")
        topbar.setFixedHeight(56)
        top_layout = QHBoxLayout(topbar)
        top_layout.setContentsMargins(20, 0, 20, 0)

        self.lbl_page_title = QLabel("Dashboard")
        self.lbl_page_title.setStyleSheet("font-size: 16px; font-weight: 700; color: #0A2540;")

        badge_role = QLabel(f"Role: {self._user.role_name}  |  User: {self._user.username}")
        badge_role.setStyleSheet(
            f"background-color: #DBEAFE; color: {PALETTE['deep_navy']}; "
            "padding: 6px 12px; border-radius: 14px; font-weight: 600;"
        )

        top_layout.addWidget(self.lbl_page_title)
        top_layout.addStretch()
        top_layout.addWidget(badge_role)

        workspace = QWidget()
        workspace.setObjectName("WorkspaceArea")
        ws_layout = QVBoxLayout(workspace)
        ws_layout.setContentsMargins(0, 0, 0, 0)
        ws_layout.addWidget(self.stack)

        statusbar = QFrame()
        statusbar.setObjectName("StatusBarFrame")
        statusbar.setFixedHeight(32)
        sb_layout = QHBoxLayout(statusbar)
        sb_layout.setContentsMargins(16, 0, 16, 0)
        lbl_copy = QLabel("E-MATT © 2026 | Computer Training School — Empowering Digital Skills")
        lbl_copy.setStyleSheet("color: #E2E8F0; font-size: 11px;")
        lbl_conn = QLabel("PostgreSQL Connected | Currency: SLE")
        lbl_conn.setStyleSheet(f"color: {PALETTE['bright_cyan']}; font-size: 11px; font-weight: 600;")
        sb_layout.addWidget(lbl_copy)
        sb_layout.addStretch()
        sb_layout.addWidget(lbl_conn)

        right_col.addWidget(topbar)
        right_col.addWidget(workspace, 1)
        right_col.addWidget(statusbar)

        root.addWidget(sidebar)
        root.addLayout(right_col, 1)

        if "Dashboard" in self._pages:
            self._switch_page("Dashboard")

    def _switch_page(self, name: str) -> None:
        page = self._pages[name]
        self.stack.setCurrentWidget(page)
        self.lbl_page_title.setText(name)
        if hasattr(page, "refresh_data"):
            page.refresh_data()
        for btn_name, btn in self._nav_buttons.items():
            btn.setProperty("active", "true" if btn_name == name else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _on_logout(self) -> None:
        self._auth.logout()
        self.logout_requested.emit()
