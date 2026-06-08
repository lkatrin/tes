import os
from PyQt6.QtCore import pyqtSignal, Qt
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QWidget
from py_ui.card import Ui_Form

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class CardWindow(QWidget, Ui_Form):
    clicked = pyqtSignal(dict)

    def __init__(self, product):
        super().__init__()
        self.product = product
        self._base_style = ""
        self.setupUi(self)
        img_path = os.path.join(BASE_DIR, "image", product['image']) if product.get('image') else ""
        if not img_path or not os.path.exists(img_path):
            img_path = os.path.join(BASE_DIR, "image", "picture.png")
        self.label_image.setPixmap(QPixmap(img_path).scaled(300, 200, Qt.AspectRatioMode.KeepAspectRatio))
        self.label_name.setText(f"<b>{product['name']}</b>")
        self.description.setText(product['description'])
        self.label_category.setText(f"Категория: {product['category']}")
        self.label_manufacturer.setText(f"Производитель: {product['manufacturer']}")
        self.label_supplier.setText(f"Поставщик: {product['supplier']}")
        self.label_unit.setText(f"Ед.изм.: {product.get('unit', 'шт.')}")
        self.label_quantity.setText(f"На складе: {product['quantity']} шт.")
        discount = int(product.get('discount', 0))
        price = float(product['price'])
        if discount > 0:
            final = round(price * (1 - discount / 100), 2)
            self.label_price.setTextFormat(Qt.TextFormat.RichText)
            self.label_price.setText(f"<s><font color='red'>{price:.2f}</font></s> <b>{final:.2f} руб.</b>")
            self.label_discount.setText(f"Скидка: {discount}%")
        else:
            self.label_price.setText(f"{price:.2f} руб.")
            self.label_discount.setText("")
        if product['quantity'] == 0:
            self._base_style = "CardWindow { background-color: #ADD8E6; }"
        elif discount > 15:
            self._base_style = "CardWindow { background-color: #2E8B57; color: white; }"
        self.setStyleSheet(self._base_style)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def set_selected(self, selected: bool):
        if selected:
            self.setStyleSheet(self._base_style + " CardWindow { border: 3px solid #FF8C00; }")
        else:
            self.setStyleSheet(self._base_style)

    def mousePressEvent(self, event):
        self.clicked.emit(self.product)