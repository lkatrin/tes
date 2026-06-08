import os
from PyQt6.QtWidgets import QDialog, QMessageBox, QFileDialog
from PyQt6.QtGui import QPixmap
from py_ui.dialog import Ui_Dialog
import database.db as db

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE_DIR = os.path.join(BASE_DIR, "image")


def _img_path(fname):
    p = os.path.join(IMAGE_DIR, fname) if fname else ""
    return p if p and os.path.exists(p) else os.path.join(IMAGE_DIR, "picture.png")


class DialogWindow(QDialog, Ui_Dialog):
    def __init__(self, product=None):
        super().__init__()
        self.product = product
        self.result_data = None          # ← данные сохранятся сюда ДО accept()
        self.setupUi(self)
        self.setWindowTitle("Редактирование товара" if product else "Добавление товара")
        for cat in db.all_categories():
            self.comboBox_category.addItem(cat['name'], cat['id'])
        for man in db.all_manufacturers():
            self.comboBox_manufacturer.addItem(man['name'], man['id'])
        for sup in db.all_suppliers():
            self.comboBox_supplier.addItem(sup['name'], sup['id'])
        if product:
            self.nameLineEdit.setText(product['name'])
            self.descriptionLineEdit.setText(product['description'])
            self.comboBox_category.setCurrentText(product['category'])
            self.comboBox_manufacturer.setCurrentText(product['manufacturer'])
            self.comboBox_supplier.setCurrentText(product['supplier'])
            self.priceLineEdit.setText(str(product['price']))
            self.lineEdit_unit.setText(product.get('unit', 'шт.'))
            self.quantitySpinBox.setValue(product['quantity'])
            self.spinBox_discount.setValue(int(product['discount']))
        self._image = product['image'] if product else 'picture.png'
        self.label_img.setPixmap(QPixmap(_img_path(self._image)).scaled(100, 100))
        self.pushButton_load.clicked.connect(self.choose_image)
        self.pushButton_save.clicked.connect(self.validate)

    def choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Выберите фото", IMAGE_DIR, "Изображения (*.png *.jpg *.jpeg)")
        if path:
            self._image = os.path.basename(path)   # ← только имя файла, без копирования
            self.label_img.setPixmap(QPixmap(path).scaled(100, 100))

    def validate(self):
        if not self.nameLineEdit.text().strip():
            QMessageBox.warning(self, "Ошибка", "Поле «Название» обязательно для заполнения")
            return
        try:
            price = float(self.priceLineEdit.text())
            if price < 0:
                raise ValueError
        except ValueError:
            QMessageBox.warning(self, "Ошибка", "Цена должна быть неотрицательным числом")
            return
        self.result_data = (          # ← сохраняем ДО accept(), пока виджеты живы
            self.nameLineEdit.text(),
            self.comboBox_category.currentData(),
            self.descriptionLineEdit.text(),
            self.comboBox_manufacturer.currentData(),
            self.comboBox_supplier.currentData(),
            float(self.priceLineEdit.text()),
            self.lineEdit_unit.text() or "шт.",
            self.quantitySpinBox.value(),
            self.spinBox_discount.value(),
            self._image
        )
        self.accept()