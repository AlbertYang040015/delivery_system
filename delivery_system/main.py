import sys
from PyQt6.QtWidgets import QApplication
from auth.login_view import LoginRegisterDialog
from auth.session_manager import SessionManager
from ui.main_window import MainWindow


def launch_production_system():
    app = QApplication(sys.argv)

    session_mgr = SessionManager()

    login_gate = LoginRegisterDialog()
    if login_gate.exec() == LoginRegisterDialog.DialogCode.Accepted:
        user_credentials = login_gate.get_authenticated_user()
        session_mgr.establish_session(user_credentials)

        workspace = MainWindow(session_mgr)
        workspace.show()
        sys.exit(app.exec())


if __name__ == "__main__":
    launch_production_system()