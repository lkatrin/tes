from PyQt6.QtWidgets import QWidget, QDialog, QMessageBox, QTableWidgetItem, QHeaderView
from py_ui.main import Ui_Form
import database.db as db
from window.cardwindow import CardWindow
from window.dialogwindow import DialogWindow


class MainWindow(QWidget, Ui_Form):
    def __init__(self, account=None):
        super().__init__()
        self.account = account
        self.selected = None
        self.selected_card = None
        self.dialog_open = False
        self.setupUi(self)
        role = account['role_id'] if account else 0
        self.label_user.setText(f"Пользователь: {account['full_name'] if account else 'Гость'}")
        self.pushButton_exit.clicked.connect(self.logout)
        self.pushButton_add.clicked.connect(self.add_product)
        self.pushButton_edit.clicked.connect(self.edit_product)
        self.pushButton_del.clicked.connect(self.del_product)
        if role in (2, 3):
            self.comboBox_supplier.addItem("Все поставщики", None)
            for s in db.all_suppliers():
                self.comboBox_supplier.addItem(s['name'], s['id'])
            self.comboBox_sort.addItems(["Без сортировки", "По кол-ву ↑", "По кол-ву ↓"])
            self.lineEdit_search.textChanged.connect(self.refresh)
            self.comboBox_supplier.currentIndexChanged.connect(self.refresh)
            self.comboBox_sort.currentIndexChanged.connect(self.refresh)
        else:
            self.lineEdit_search.hide()
            self.comboBox_supplier.hide()
            self.comboBox_sort.hide()
        if role != 3:
            self.pushButton_add.hide()
            self.pushButton_edit.hide()
            self.pushButton_del.hide()
        self.tabWidget.setTabVisible(1, role in (2, 3))
        if role in (2, 3):
            self.load_orders()
        self.refresh()

    def refresh(self):
        self.selected = None
        self.selected_card = None
        role = self.account['role_id'] if self.account else 0
        search = self.lineEdit_search.text().strip() if role in (2, 3) else None
        sup_id = self.comboBox_supplier.currentData() if role in (2, 3) else None
        sort_map = {0: None, 1: "asc", 2: "desc"}
        sort = sort_map[self.comboBox_sort.currentIndex()] if role in (2, 3) else None
        products = db.all_products(supplier_id=sup_id, search=search or None, sort=sort)
        while self.verticalLayout_product.count():
            w = self.verticalLayout_product.takeAt(0).widget()
            if w:
                w.setParent(None)
        for p in products:
            card = CardWindow(p)
            card.clicked.connect(self.select_product)
            self.verticalLayout_product.addWidget(card)

    def load_orders(self):
        orders = db.all_orders()
        self.tableWidget.setColumnCount(6)
        self.tableWidget.setHorizontalHeaderLabels(["ID", "Артикул", "Статус", "Адрес", "Дата заказа", "Дата выдачи"])
        self.tableWidget.setRowCount(len(orders))
        self.tableWidget.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        for i, o in enumerate(orders):
            for j, k in enumerate(['id', 'article', 'status', 'address', 'order_date', 'delivery_date']):
                self.tableWidget.setItem(i, j, QTableWidgetItem(str(o[k])))

    def select_product(self, product):
        if self.selected_card is not None:
            self.selected_card.set_selected(False)
        self.selected = product
        self.selected_card = self.sender()
        self.selected_card.set_selected(True)

    def _open_dialog(self, product=None):
        if self.dialog_open:
            QMessageBox.warning(self, "Внимание", "Сначала закройте текущее окно редактирования")
            return
        self.dialog_open = True
        self.edit_id = product['id'] if product else None
        self.dlg = DialogWindow(dict(product) if product else None)
        self.dlg.finished.connect(self._on_dialog_finished)
        self.dlg.show()

    def _on_dialog_finished(self, result):
        self.dialog_open = False
        if result == QDialog.DialogCode.Accepted:
            data = self.dlg.result_data
            if self.edit_id is not None:
                db.update_product(self.edit_id, *data)
            else:
                db.add_product(*data)
            self.refresh()

    def add_product(self):
        self._open_dialog()

    def edit_product(self):
        if self.selected is None:
            QMessageBox.warning(self, "Ошибка", "Выберите товар (нажмите на карточку)")
            return
        product = self.selected
        self.selected = None
        self.selected_card = None
        self._open_dialog(product)

    def del_product(self):
        if self.selected is None:
            QMessageBox.warning(self, "Ошибка", "Выберите товар (нажмите на карточку)")
            return
        if db.product_in_order(self.selected['id']):
            QMessageBox.warning(self, "Ошибка", "Нельзя удалить товар, который присутствует в заказе")
            return
        if QMessageBox.question(self, "Подтверждение", f"Удалить «{self.selected['name']}»?") == QMessageBox.StandardButton.Yes:
            pid = self.selected['id']
            self.selected = None
            self.selected_card = None
            db.delete_product(pid)
            self.refresh()

    def logout(self):
        from window.authwindow import AuthWindow
        self.auth = AuthWindow()
        self.auth.show()
        self.close()