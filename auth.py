from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6 import uic


from main_win import MainForm

class AuthForm(QWidget):
    def __init__(self, db):
        super().__init__()
        uic.loadUi("auth.ui", self)
        self.db = db
        self.form = None
        self.setWindowIcon(QIcon("Черновик.ico"))

        self.enter.clicked.connect(self.login_f)
        self.guest.clicked.connect(self.guest_f)

    def login_f(self):
        login = self.loginEdit.text()
        parol = self.parolEdit.text()

        if not login or not parol:
            QMessageBox.warning(self,"Внимание!", "Не заполнено поле логина или пароля")
            return

        cur = self.db.conn.cursor()
        cur.execute("select u.FIO, r.type_role from users u join roles r on u.fk_role = r.id where u.login = %s and u.parol = %s", (login , parol))

        res = cur.fetchone()
        if res:
            QMessageBox.information(self, "Успех!", "Вы успешно вошли в систему!")
            users = {"fio": res[0], "role": res[1]}
            self.form = MainForm(self.db, users)
            self.form.show()
            self.close()
        else:
            QMessageBox.warning(self, "Внимание!", "Неправильное имя пользователя и/или пароль")
            return

    def guest_f(self):
        QMessageBox.information(self, "Успех!", "Вы успешно вошли в систему!")
        users = {"fio": "Гость", "role": "Гость"}
        self.form = MainForm(self.db, users)
        self.form.show()
        self.close()




