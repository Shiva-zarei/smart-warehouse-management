import sqlite3

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QLineEdit,
    QPushButton, QMessageBox, QFrame,
    QFormLayout
)

from PyQt5.QtCore import Qt, pyqtSignal

from sales import create_sale


class SalesPage(QWidget):

    dashboard_updated = pyqtSignal()

    def __init__(self):
        super().__init__()

        self.setWindowTitle("فروش و صدور فاکتور")
        self.setFixedSize(600, 580)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QWidget {
                background-color: #F2F5F9;
                font-family: Tahoma;
                color: #26374A;
            }

            QFrame#formCard {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 15px;
            }

            QLabel#fieldLabel {
                color: #40546A;
                font-size: 12px;
                font-weight: bold;
                background: transparent;
            }

            QComboBox, QLineEdit {
                background-color: #F8FAFC;
                border: 1px solid #DCE4ED;
                border-radius: 8px;
                padding: 11px;
                font-size: 12px;
                min-height: 20px;
            }

            QComboBox:focus, QLineEdit:focus {
                border: 1px solid #4788BD;
                background-color: white;
            }

            QLabel#infoValue {
                color: #285B87;
                font-size: 14px;
                font-weight: bold;
                background: transparent;
            }

            QFrame#totalCard {
                background-color: #E5F5EC;
                border: 1px solid #C5E8D2;
                border-radius: 12px;
            }

            QPushButton#saleButton {
                background-color: #279B78;
                color: white;
                border: none;
                border-radius: 9px;
                padding: 14px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton#saleButton:hover {
                background-color: #218563;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 22, 25, 22)
        main_layout.setSpacing(15)

        # عنوان
        title = QLabel("ثبت فروش و صدور فاکتور")
        title.setStyleSheet("""
            font-size: 22px;
            font-weight: bold;
            color: #20364E;
            background: transparent;
        """)

        subtitle = QLabel(
            "اطلاعات فروش را وارد و فاکتور جدید صادر کنید"
        )

        subtitle.setStyleSheet("""
            color: #8291A1;
            font-size: 11px;
            background: transparent;
        """)

        main_layout.addWidget(title)
        main_layout.addWidget(subtitle)

        # کارت اطلاعات فروش
        form_card = QFrame()
        form_card.setObjectName("formCard")

        form_layout = QFormLayout(form_card)
        form_layout.setContentsMargins(22, 22, 22, 22)
        form_layout.setVerticalSpacing(16)
        form_layout.setHorizontalSpacing(15)
        form_layout.setLabelAlignment(
            Qt.AlignRight | Qt.AlignVCenter
        )

        self.product_combo = QComboBox()
        self.product_combo.setMinimumHeight(42)

        product_label = QLabel("انتخاب کالا")
        product_label.setObjectName("fieldLabel")

        form_layout.addRow(product_label, self.product_combo)

        self.quantity_input = QLineEdit()
        self.quantity_input.setPlaceholderText("تعداد فروش را وارد کنید")

        quantity_label = QLabel("تعداد فروش")
        quantity_label.setObjectName("fieldLabel")

        form_layout.addRow(quantity_label, self.quantity_input)

        self.price_label = QLabel("0")
        self.price_label.setObjectName("infoValue")

        price_label = QLabel("قیمت واحد")
        price_label.setObjectName("fieldLabel")

        form_layout.addRow(price_label, self.price_label)
        self.stock_label = QLabel("0")
        self.stock_label.setObjectName("infoValue")

        stock_label = QLabel("موجودی فعلی")
        stock_label.setObjectName("fieldLabel")

        form_layout.addRow(stock_label, self.stock_label)

        main_layout.addWidget(form_card)

        # کارت مبلغ کل
        total_card = QFrame()
        total_card.setObjectName("totalCard")

        total_layout = QVBoxLayout(total_card)
        total_layout.setContentsMargins(20, 15, 20, 15)
        total_layout.setSpacing(8)

        total_title = QLabel("مبلغ کل فاکتور")
        total_title.setStyleSheet("""
            color: #327653;
            font-size: 12px;
            background: transparent;
        """)

        self.total_label = QLabel("0")
        self.total_label.setStyleSheet("""
            color: #16803C;
            font-size: 27px;
            font-weight: bold;
            background: transparent;
        """)

        total_layout.addWidget(total_title)
        total_layout.addWidget(self.total_label)

        main_layout.addWidget(total_card)

        # دکمه ثبت
        self.sale_button = QPushButton(
            "🧾  ثبت فروش و صدور فاکتور"
        )

        self.sale_button.setObjectName("saleButton")
        self.sale_button.setMinimumHeight(48)
        self.sale_button.clicked.connect(self.save_sale)

        main_layout.addWidget(self.sale_button)

        footer = QLabel(
            "سامانه هوشمند مدیریت و تحلیل انبار"
        )

        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("""
            color: #98A5B3;
            font-size: 10px;
            background: transparent;
        """)

        main_layout.addStretch()
        main_layout.addWidget(footer)

        self.product_combo.currentIndexChanged.connect(
            self.update_total
        )

        self.quantity_input.textChanged.connect(
            self.update_total
        )

        self.load_products()

    def load_products(self):

        connection = sqlite3.connect("inventory.db")

        try:
            cursor = connection.cursor()

            cursor.execute("""
                SELECT id, name, sale_price, quantity
                FROM products
                ORDER BY name
            """)

            products = cursor.fetchall()

        finally:
            connection.close()

        self.product_combo.clear()

        for product in products:

            product_id, name, price, quantity = product

            self.product_combo.addItem(
                name,
                (product_id, price, quantity)
            )

        self.update_total()

    def update_total(self):

        product = self.product_combo.currentData()

        if product is None:
            self.price_label.setText("0")
            self.stock_label.setText("0")
            self.total_label.setText("0")
            return

        product_id, price, stock = product

        self.price_label.setText(f"{price:,.0f}")
        self.stock_label.setText(str(stock))

        try:
            quantity_text = self.quantity_input.text().strip()

            quantity = int(quantity_text) if quantity_text else 0

            if quantity < 0:
                quantity = 0

            total = price * quantity

            self.total_label.setText(f"{total:,.0f}")

        except ValueError:
            self.total_label.setText("0")

    def save_sale(self):

        product = self.product_combo.currentData()

        if product is None:
            QMessageBox.warning(
                self, "خطا", "ابتدا یک کالا ثبت کنید."
            )
            return

        product_id = product[0]

        try:
            quantity_text = self.quantity_input.text().strip()

            if not quantity_text:
                raise ValueError("تعداد فروش را وارد کنید.")

            quantity = int(quantity_text)

            result = create_sale(product_id, quantity)
            QMessageBox.information(
                self,
                "فروش موفق",
                f"فروش با موفقیت ثبت شد.\n\n"
                f"شماره فاکتور: {result['invoice_number']}\n"
                f"نام کالا: {result['product_name']}\n"
                f"تعداد: {result['quantity']}\n"
                f"قیمت واحد: {result['unit_price']:,.0f}\n"
                f"مبلغ کل: {result['total']:,.0f}\n"
                f"موجودی باقی‌مانده: {result['remaining_stock']}"
            )

            self.quantity_input.clear()
            self.load_products()
            self.dashboard_updated.emit()

        except ValueError as error:
            QMessageBox.warning(
                self, "خطا", str(error)
            )

        except sqlite3.Error as error:
            QMessageBox.critical(
                self, "خطای پایگاه داده", str(error)
            )

        except Exception as error:
            QMessageBox.critical(
                self, "خطا", str(error)
            )
