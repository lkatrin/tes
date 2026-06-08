from PyQt6.QtWidgets import QWidget, QMessageBox, QApplication
import database.db as db
from py_ui.auth import Ui_Form


class AuthWindow(QWidget, Ui_Form):
    def __init__(self):
        super().__init__()
        self.setupUi(self)
        self.main_window = None
        self.pushButton_user.clicked.connect(self.user_login)
        self.pushButton_guest.clicked.connect(self.guest_login)

    def user_login(self):
        if not self.lineEdit_login.text() or not self.lineEdit_pass.text():
            QMessageBox.warning(self, "Ошибка", "Введите логин и пароль")
            return
        account = db.login_user(self.lineEdit_login.text(), self.lineEdit_pass.text())
        if account is None:
            QMessageBox.warning(self, "Ошибка", "Неверный логин или пароль")
            return
        from window.mainwindow import MainWindow
        self.main_window = MainWindow(account)
        self.main_window.show()
        self.close()

    def guest_login(self):
        from window.mainwindow import MainWindow
        self.main_window = MainWindow(None)
        self.main_window.show()
        self.close()

app = QApplication([])
window = AuthWindow()
window.show()
app.exec()