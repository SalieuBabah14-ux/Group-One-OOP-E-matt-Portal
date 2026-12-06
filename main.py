"""Entry point for E-MATT Computer Training School Management Information System."""
import ctypes
from pathlib import Path
import sys
from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QApplication, QMessageBox
from config.theme import get_app_stylesheet
from db_layer.db_manager import DatabaseManager
from db_layer.auth_manager import AuthenticationManager, AuthenticatedUser
from ui.login_window import LoginWindow
from ui.main_window import MainWindow


class EmattApplicationController:
    def __init__(self) -> None:
        self._set_windows_app_id("BabahTech.EMATT.MIS")
        self.app = QApplication(sys.argv)
        self.app.setStyleSheet(get_app_stylesheet())

        self.app_icon = self._load_app_icon()
        if not self.app_icon.isNull():
            self.app.setWindowIcon(self.app_icon)

        self.db = DatabaseManager()
        self.auth = AuthenticationManager(self.db)
        self.login_win: LoginWindow | None = None
        self.main_win: MainWindow | None = None

    @staticmethod
    def _set_windows_app_id(app_id: str) -> None:
        if sys.platform == "win32":
            try:
                ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(app_id)
            except Exception:
                pass

    def _load_app_icon(self) -> QIcon:
        base_dir = Path(__file__).resolve().parent
        candidates = [
            base_dir / "E-MAT Logo.png",
            base_dir / "ematt_icon.ico",
            base_dir / "ematt_icon.png",
            base_dir / "logo.ico",
            base_dir / "logo.png",
            base_dir / "assets" / "E-MAT Logo.png",
            base_dir / "assets" / "ematt_icon.ico",
            base_dir / "assets" / "ematt_icon.png",
            base_dir / "assets" / "logo.ico",
            base_dir / "assets" / "logo.png",
        ]
        for path in candidates:
            if path.exists():
                icon = QIcon(str(path))
                if not icon.isNull():
                    return icon
        return QIcon()

    def start(self) -> int:
        try:
            self.db.connect()
        except Exception as exc:
            QMessageBox.critical(
                None,
                "PostgreSQL Connection Error",
                "Could not connect to PostgreSQL.\n"
                "Ensure PostgreSQL is running and .env credentials match your database.\n\n"
                f"Details: {exc}",
            )
            return 1

        self.show_login()
        code = self.app.exec()
        self.db.close()
        return code

    def show_login(self) -> None:
        if self.main_win:
            self.main_win.close()
            self.main_win = None
        self.login_win = LoginWindow(self.auth)
        if not self.app_icon.isNull():
            self.login_win.setWindowIcon(self.app_icon)
        self.login_win.login_successful.connect(self.show_main)
        self.login_win.show()

    def show_main(self, user: AuthenticatedUser) -> None:
        if self.login_win:
            self.login_win.close()
            self.login_win = None
        self.main_win = MainWindow(self.db, self.auth, user)
        if not self.app_icon.isNull():
            self.main_win.setWindowIcon(self.app_icon)
        self.main_win.logout_requested.connect(self.show_login)
        self.main_win.show()


if __name__ == "__main__":
    controller = EmattApplicationController()
    sys.exit(controller.start())