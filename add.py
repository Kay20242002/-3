from PyQt6.QtGui import *
from PyQt6.QtWidgets import *
from PyQt6.QtCore import *
from PyQt6 import uic

import os.path
import shutil

class AddForm(QWidget):
    def __init__(self, db, parent_id = None, mat_id = None):
        super().__init__()
        uic.loadUi("add.ui", self)
        self.db = db
        self.parent_id = parent_id
        self.mat_id = mat_id
        self.photo_s = ""
        self.setWindowIcon(QIcon("Черновик.ico"))

        self.load_boxes()

        self.saveB.clicked.connect(self.save_f)
        self.chB.clicked.connect(self.ch_f)

        if self.mat_id:
            self.fill_form(self.mat_id)

    def load_boxes(self):
        cur = self.db.conn.cursor()
        cur.execute("""select id, type_name from materialtype""")

        for r in cur.fetchall():
            self.typeB.addItem(r[1], r[0])

        cur.execute("""select id, type_name from unit""")

        for r in cur.fetchall():
            self.unitB.addItem(r[1], r[0])



    def fill_form(self, mat_id):
        self.nameE.setText(str(mat_id[2]))
        self.priceE.setText(str(mat_id[5]))
        self.countE.setText(str(mat_id[4]))
        self.minCountE.setText(str(mat_id[3]))
        self.packE.setText(str(mat_id[7]))

        self.typeB.setCurrentText(str(mat_id[1]))
        self.unitB.setCurrentText(str(mat_id[8]))

        if mat_id[6]:
            self.photo_l.setPixmap(QPixmap(f"materials/{mat_id[6]}").scaled(200, 300, Qt.AspectRatioMode.KeepAspectRatio))
            self.photo_s = mat_id[6]

    def ch_f(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выберите фото", "", "Images(*.img, *.jpg, *.png)")

        if path:
            filename = os.path.basename(path)
            if not os.path.exists(f"materials/{filename}"):
                shutil.copy(path, f"materials/{filename}")

            self.photo_l.setPixmap(QPixmap(f"materials/{filename}").scaled(200, 300, Qt.AspectRatioMode.KeepAspectRatio))
            self.photo_s = filename

    def save_f(self):
        name = self.nameE.text()
        try:
            price = int(self.priceE.text())
            countM = int(self.countE.text())
            minC = int(self.minCountE.text())
            pack = int(self.packE.text())
        except ValueError:
            QMessageBox.warning(
                self,
                "Ошибка",
                "Числовые поля должны содержать только числа"
            )
            return
        if not name:
            QMessageBox.warning(self, "Ошибка", "Введите название")
            return
        if price <= 0:
            QMessageBox.warning(self, "Ошибка", "Цена должна быть больше 0")
            return

        if countM < 0:
            QMessageBox.warning(self, "Ошибка", "Количество не может быть отрицательным")
            return

        type = self.typeB.currentData()
        unit = self.unitB.currentData()

        cur = self.db.conn.cursor()

        cur.execute("select MAX(ID) from materials")
        r = cur.fetchone()
        new_id = (r[0] or 0) + 1

        if self.mat_id:
            cur.execute("""update materials set name = %s, img_p = %s, 
            price = %s, count = %s, 
            min_count = %s, 
            package_count = %s, 
            fk_type = %s, 
            fk_unit = %s 
            where ID = %s""",
            (name, self.photo_s, price, countM, minC, pack, type, unit, self.mat_id[0]))
        else:
            cur.execute("""insert into materials(ID, name, img_p, price, count, min_count, package_count, fk_type, fk_unit)
            values(%s, %s,%s,%s,%s,%s,%s,%s,%s )""",
             (new_id, name, self.photo_s, price, countM, minC, pack, type, unit))

        self.db.conn.commit()

        QMessageBox.information(self, 'Успешно', "Товар сохранен")
        self.parent_id.load_data()

        self.close()








