from PyQt6.QtWidgets import QApplication

from database import Database
from auth import AuthForm
import sys

def main():

    app = QApplication(sys.argv)
    win = AuthForm(Database())
    win.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()