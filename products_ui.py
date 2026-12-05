import sqlite3

from PyQt5.QtWidgets import (
    QWidget, QLabel, QLineEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QFormLayout,
    QTableWidget, QTableWidgetItem, QMessageBox,
    QAbstractItemView, QFrame, QHeaderView
)
from PyQt5.QtCore import Qt

class ProductsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("مدیریت کالاها")
        self.resize(1000, 750)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QWidget {
                background-color: #F3F6FA;
                font-family: Tahoma;
                color: #263445;
            }

            QLabel {
                color: #263445;
            }

            QLineEdit {
                background-color: white;
                border: 1px solid #D5DEE8;
                border-radius: 7px;
                padding: 9px;
                font-size: 13px;
            }

            QLineEdit:focus {
                border: 1px solid #3182B8;
            }

            QPushButton {
                background-color: #263B53;
                color: white;
                border: none;
                border-radius: 7px;
                padding: 11px 18px;
                font-size: 13px;
            }

            QPushButton:hover {
                background-color: #385D80;
            }

            QTableWidget {
                background-color: white;
                border: 1px solid #E0E6ED;
                border-radius: 8px;
                gridline-color: #E8EDF2;
                selection-background-color: #DCEAF5;
                selection-color: #263445;
                font-size: 12px;
            }

            QHeaderView::section {
                background-color: #263B53;
                color: white;
                padding: 10px;
                border: none;
                font-weight: bold;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(15)

        title = QLabel("مدیریت کالاها")
        title.setStyleSheet("""
            font-size: 24px;
            font-weight: bold;
            color: #1F4E79;
        """)
        main_layout.addWidget(title)

        # فرم ثبت و ویرایش کالا
        form_frame = QFrame()
        form_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 10px;
            }
        """)

        form_layout_container = QVBoxLayout(form_frame)
        form_layout_container.setContentsMargins(20, 18, 20, 18)

        form_title = QLabel("اطلاعات کالا")
        form_title.setStyleSheet(
            "font-size: 16px; font-weight: bold; color: #263B53;"
        )
        form_layout_container.addWidget(form_title)

        form = QFormLayout()
        form.setSpacing(12)
        form.setLabelAlignment(Qt.AlignRight)

        self.name_input = QLineEdit()
        self.sku_input = QLineEdit()
        self.purchase_input = QLineEdit()
        self.sale_input = QLineEdit()
        self.quantity_input = QLineEdit()
        self.minimum_input = QLineEdit()

        self.name_input.setPlaceholderText("نام کالا را وارد کنید")
        self.sku_input.setPlaceholderText("کد کالا را وارد کنید")
        self.purchase_input.setPlaceholderText("قیمت خرید")
        self.sale_input.setPlaceholderText("قیمت فروش")
        self.quantity_input.setPlaceholderText("موجودی اولیه")
        self.minimum_input.setPlaceholderText("حداقل موجودی")

        form.addRow("نام کالا:", self.name_input)
        form.addRow("کد کالا:", self.sku_input)
        form.addRow("قیمت خرید:", self.purchase_input)
        form.addRow("قیمت فروش:", self.sale_input)
        form.addRow("موجودی اولیه:", self.quantity_input)
        form.addRow("حداقل موجودی:", self.minimum_input)

        form_layout_container.addLayout(form)

        buttons_form_layout = QHBoxLayout()
        self.add_button = QPushButton("ثبت کالای جدید")
        self.add_button.setStyleSheet(
            "background-color: #279B78; color: white; border-radius: 8px; padding: 10px;"
        )
        self.add_button.clicked.connect(self.add_product)

        self.save_edit_button = QPushButton("ذخیره تغییرات")
        self.save_edit_button.setStyleSheet(
            "background-color: #3182B8; color: white; border-radius: 8px; padding: 10px;"
        )
        self.save_edit_button.clicked.connect(self.save_edit)

        buttons_form_layout.addWidget(self.add_button)
        buttons_form_layout.addWidget(self.save_edit_button)

        form_layout_container.addLayout(buttons_form_layout)
        main_layout.addWidget(form_frame)

        # جست‌وجو
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "جست‌وجو بر اساس نام یا کد کالا..."
        )
        self.search_input.textChanged.connect(self.search_products)
        main_layout.addWidget(self.search_input)

        # جدول کالاها
        self.table = QTableWidget()
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.setAlternatingRowColors(True)
        self.table.setColumnCount(5)

        self.table.setHorizontalHeaderLabels([
            "شناسه", "نام کالا", "کد کالا",
            "قیمت فروش", "موجودی"
        ])

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.verticalHeader().setDefaultSectionSize(35)

        self.table.setStyleSheet("""
            QTableWidget {
                alternate-background-color: #F5F8FB;
            }
        """)

        main_layout.addWidget(self.table)

        # دکمه‌های ویرایش و حذف
        buttons_layout = QHBoxLayout()

        self.edit_button = QPushButton("ویرایش کالا")
        self.delete_button = QPushButton("حذف کالا")

        self.edit_button.setStyleSheet(
            "background-color: #D58B25;"
        )

        self.delete_button.setStyleSheet(
            "background-color: #C0392B;"
        )

        buttons_layout.addWidget(self.edit_button)
        buttons_layout.addWidget(self.delete_button)

        main_layout.addLayout(buttons_layout)

        self.edit_button.clicked.connect(self.edit_product)
        self.delete_button.clicked.connect(self.delete_product)

        self.load_products()

    def load_products(self):

        connection = sqlite3.connect("inventory.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, name, sku, sale_price, quantity
            FROM products
        """)

        products = cursor.fetchall()
        connection.close()

        self.table.setRowCount(len(products))

        for row, product in enumerate(products):
            for column, value in enumerate(product):
                self.table.setItem(
                    row, column,
                    QTableWidgetItem(str(value))
                )

    def edit_product(self):

        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "خطا", "ابتدا یک کالا از جدول انتخاب کنید."
            )
            return

        product_id = self.table.item(row, 0).text()

        connection = sqlite3.connect("inventory.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT name, sku, purchase_price, sale_price,
                   quantity, min_quantity
            FROM products
            WHERE id = ?
        """, (product_id,))

        product = cursor.fetchone()
        connection.close()

        if product:
            self.name_input.setText(str(product[0]))
            self.sku_input.setText(str(product[1]))
            self.purchase_input.setText(str(product[2]))
            self.sale_input.setText(str(product[3]))
            self.quantity_input.setText(str(product[4]))
            self.minimum_input.setText(str(product[5]))
        else:
            QMessageBox.warning(
                self, "خطا",
                "اطلاعات این کالا در دیتابیس پیدا نشد."
            )

    def save_edit(self):

        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "خطا",
                "ابتدا کالای موردنظر را انتخاب کنید."
            )
            return

        product_id = self.table.item(row, 0).text()

        name = self.name_input.text().strip()
        sku = self.sku_input.text().strip()

        try:
            purchase_price = float(self.purchase_input.text())
            sale_price = float(self.sale_input.text())
            quantity = int(self.quantity_input.text())
            min_quantity = int(self.minimum_input.text())

            if not name or not sku:
                raise ValueError(
                    "نام و کد کالا الزامی هستند."
                )

            if min(
                purchase_price, sale_price,
                quantity, min_quantity
            ) < 0:
                raise ValueError(
                    "مقادیر نمی‌توانند منفی باشند."
                )

            connection = sqlite3.connect("inventory.db")
            cursor = connection.cursor()

            cursor.execute("""
                UPDATE products
                SET name = ?, sku = ?, purchase_price = ?,
                    sale_price = ?, quantity = ?, min_quantity = ?
                WHERE id = ?
            """, (
                name, sku, purchase_price, sale_price,
                quantity, min_quantity, product_id
            ))

            connection.commit()
            connection.close()

            self.load_products()
            self.clear_form()

            QMessageBox.information(
                self, "موفقیت", "اطلاعات کالا ویرایش شد."
            )

        except ValueError as error:
            QMessageBox.warning(self, "خطا", str(error))

        except sqlite3.Error as error:
            QMessageBox.critical(
                self, "خطای پایگاه داده", str(error)
            )

    def delete_product(self):

        row = self.table.currentRow()

        if row < 0:
            QMessageBox.warning(
                self, "خطا",
                "ابتدا یک کالا از جدول انتخاب کنید."
            )
            return

        product_id = self.table.item(row, 0).text()

        reply = QMessageBox.question(
            self,
            "تأیید حذف",
            "آیا از حذف این کالا مطمئن هستید؟",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply == QMessageBox.Yes:

            connection = sqlite3.connect("inventory.db")
            cursor = connection.cursor()

            try:
                cursor.execute(
                    "DELETE FROM products WHERE id = ?",
                    (product_id,)
                )

                connection.commit()
                self.load_products()

                QMessageBox.information(
                    self, "موفقیت", "کالا حذف شد."
                )

            except sqlite3.Error as error:
                connection.rollback()
                QMessageBox.warning(
                    self, "خطا",
                    "حذف کالا امکان‌پذیر نیست: " + str(error)
                )

            finally:
                connection.close()

    def search_products(self):

        search_text = self.search_input.text().strip()

        connection = sqlite3.connect("inventory.db")
        cursor = connection.cursor()

        cursor.execute("""
            SELECT id, name, sku, sale_price, quantity
            FROM products
            WHERE name LIKE ? OR sku LIKE ?
        """, (
            f"%{search_text}%",
            f"%{search_text}%"
        ))

        products = cursor.fetchall()
        connection.close()

        self.table.setRowCount(len(products))

        for row, product in enumerate(products):
            for column, value in enumerate(product):
                self.table.setItem(
                    row, column,
                    QTableWidgetItem(str(value))
                )
    def add_product(self):

        try:
            name = self.name_input.text().strip()
            sku = self.sku_input.text().strip()

            purchase_price = float(self.purchase_input.text())
            sale_price = float(self.sale_input.text())

            quantity = int(self.quantity_input.text())
            min_quantity = int(self.minimum_input.text())

            if not name or not sku:
                raise ValueError(
                    "نام و کد کالا الزامی هستند."
                )

            if purchase_price < 0 or sale_price < 0:
                raise ValueError(
                    "قیمت نمی‌تواند منفی باشد."
                )

            if quantity < 0 or min_quantity < 0:
                raise ValueError(
                    "موجودی نمی‌تواند منفی باشد."
                )

            from products import add_product

            add_product(
                name, sku, purchase_price,
                sale_price, quantity, min_quantity
            )

            QMessageBox.information(
                self, "موفقیت",
                "کالا با موفقیت ثبت شد."
            )

            self.clear_form()
            self.load_products()

        except ValueError as error:
            QMessageBox.warning(self, "خطا", str(error))

        except sqlite3.IntegrityError:
            QMessageBox.warning(
                self, "خطا",
                "این کد کالا قبلاً ثبت شده است."
            )

        except sqlite3.Error as error:
            QMessageBox.critical(
                self, "خطای پایگاه داده", str(error)
            )

    def clear_form(self):

        self.name_input.clear()
        self.sku_input.clear()
        self.purchase_input.clear()
        self.sale_input.clear()
        self.quantity_input.clear()
        self.minimum_input.clear()