from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6 import uic
import os.path
from add import AddForm

class MainForm(QWidget):
    def __init__(self, db, users):
        super().__init__()
        uic.loadUi("main.ui", self)
        self.db = db
        self.users = users
        self.current_row = []
        self.edit_form = None

        self.userFIO.setText(self.users["fio"])
        self.logo.setPixmap(QPixmap("Черновик.png").scaled(100, 100))
        self.setWindowIcon(QIcon("Черновик.ico"))

        self.find.textChanged.connect(self.load_data)
        self.filtr.currentTextChanged.connect(self.load_data)
        self.sort.currentTextChanged.connect(self.load_data)
        self.table.cellDoubleClicked.connect(self.edit_f)

        self.addD.clicked.connect(self.add_f)
        self.delB.clicked.connect(self.del_f)

        if self.users["role"] not in ["Администратор", "Менеджер"]:
            self.find.hide()
            self.filtr.hide()
            self.sort.hide()

            self.addD.hide()
            self.delB.hide()
        if self.users["role"] != "Администратор":
            self.addD.hide()
            self.delB.hide()

        self.load_box()
        self.load_data()

        self.setTabOrder(self.find, self.filtr)
        self.setTabOrder(self.filtr, self.sort)
        self.setTabOrder(self.sort, self.table)
        self.setTabOrder(self.table, self.addD)
        self.setTabOrder(self.addD, self.delB)

    def load_box(self):
        cur = self.db.conn.cursor()
        cur.execute("""select id, type_name from materialtype""")

        for r in cur.fetchall():
            self.filtr.addItem(r[1], r[0])


    def load_data(self):
        cur = self.db.conn.cursor()
        cur.execute("""select m.id, mt.type_name, m.name, m.min_count, m.count, m.price, m.img_p, m.package_count, u.type_name, group_concat(s.s_name SEPARATOR ', ') from materials m 
            join materialtype mt on m.fk_type = mt.id
            join unit u on m.fk_unit = u.id
            left join materialsupplier ms on m.id = ms.fk_mat
            left join suppliers s on ms.fk_sup = s.id
            group by  m.id, mt.type_name, m.name, m.min_count, m.count, m.price, m.img_p, m.package_count, u.type_name
            """)

        res = cur.fetchall()

        filtr = self.filtr.currentText()
        find = self.find.text().lower()
        filtered = []

        for r in res:
            name = str(r[2]).lower()
            type = str(r[1]).lower()
            sup = str(r[9]).lower()
            if find and find not in name and find not in type and find not in sup:
                continue
            if filtr != "Все материалы" and filtr.lower() not in type:
                continue

            filtered.append(r)

        if self.sort.currentText() == "По возрастанию":
            filtered.sort(key = lambda x: float(x[5]))
        if self.sort.currentText() == "По убыванию":
            filtered.sort(key = lambda x: float(x[5]), reverse=True)

        self.table.setRowCount(len(filtered))
        for row, r in enumerate(filtered):
            if r[6] and os.path.exists(f"materials/{r[6]}"):
                img_p = f"materials/{r[6]}"
            else:
                img_p = f"materials/picture.png"

            label =  QLabel()
            label.setPixmap(QPixmap(img_p).scaled(200, 300, Qt.AspectRatioMode.KeepAspectRatio))
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setCellWidget(row,0, label)

            item1 = QTableWidgetItem(
                f"{r[1]} | {r[2]}\n"
                f"Минимальное количество:{r[3]}\n"
                f"Поставщики:{r[9]}"
            )

            item1.setTextAlignment(
                Qt.AlignmentFlag.AlignTop |
                Qt.AlignmentFlag.AlignLeft
            )

            self.table.setItem(row, 1, item1)

            item2 = QTableWidgetItem(f"{r[4]}")

            item2.setTextAlignment(
                Qt.AlignmentFlag.AlignTop |
                Qt.AlignmentFlag.AlignLeft
            )

            self.table.setItem(row, 2, item2)

        self.table.setWordWrap(True)
        self.table.resizeRowsToContents()
        self.current_row = filtered

    def edit_f(self, row):
        if self.users["role"] != "Администратор":
            QMessageBox.critical(self, "Внимание!", "Недостаточно прав")
            return
        if self.edit_form is not None and self.edit_form.isVisible():
            QMessageBox.critical(self, "Внимание!", "Форма редактирования уже открыта")
            return
        self.edit_form = AddForm(self.db, self, self.current_row[row])
        self.edit_form.show()

    def add_f(self):
        self.edit_form = AddForm(self.db, self)
        self.edit_form.show()

    def del_f(self):

        reply = QMessageBox.question(
            self,
            "Подтверждение",
            "Вы действительно хотите удалить материал?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.No:
            return
        cur_r = self.table.currentRow()

        if cur_r == -1:
            QMessageBox.warning(self, "Ошибка", "Строка не выбрана")
            return

        cur = self.db.conn.cursor()
        cur.execute("""select * from materialsupplier where fk_mat = %s""", (self.current_row[cur_r][0], ))

        res = cur.fetchone()

        if res:
            QMessageBox.critical(self, "Внимание!", "У данного материала есть поставщик!")
            cur.close()
            return

        cur.execute("""delete from materials where ID = %s""", (self.current_row[cur_r][0],))

        self.db.conn.commit()
        QMessageBox.information(self, "Успех!", "Удаление успешно!")
        self.load_data()