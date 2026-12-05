import sqlite3

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QComboBox, QLineEdit,
    QPushButton, QMessageBox, QFrame
)

from PyQt5.QtCore import pyqtSignal, Qt

from stock import update_stock


class StockPage(QWidget):

    dashboard_updated = pyqtSignal()

    def __init__(self, movement_type):
        super().__init__()

        self.movement_type = movement_type

        is_in = movement_type == "IN"

        if is_in:
            self.setWindowTitle("ورود کالا به انبار")
            title = "ثبت ورود کالا"
            subtitle = "اطلاعات کالای ورودی به انبار را وارد کنید"
            accent = "#279B78"
            button_text = "ثبت ورود کالا"
        else:
            self.setWindowTitle("خروج کالا از انبار")
            title = "ثبت خروج کالا"
            subtitle = "اطلاعات کالای خروجی از انبار را وارد کنید"
            accent = "#D78A35"
            button_text = "ثبت خروج کالا"

        self.setFixedSize(520, 570 if not is_in else 490)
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
                font-size: 12px;
                font-weight: bold;
                color: #40546A;
                background: transparent;
                border: none;
            }

            QLineEdit, QComboBox {
                background-color: #F8FAFC;
                border: 1px solid #DCE4ED;
                border-radius: 8px;
                padding: 11px;
                font-size: 12px;
                min-height: 20px;
            }

            QLineEdit:focus, QComboBox:focus {
                border: 1px solid #4788BD;
                background-color: white;
            }

            QComboBox::drop-down {
                border: none;
                width: 25px;
            }

            QPushButton#saveButton {
                color: white;
                border: none;
                border-radius: 9px;
                padding: 13px;
                font-size: 13px;
                font-weight: bold;
            }

            QPushButton#saveButton:hover {
                background-color: #285B87;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 22, 25, 22)
        main_layout.setSpacing(15)

        # عنوان صفحه
        header = QVBoxLayout()
        header.setSpacing(7)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            font-size: 22px;
            font-weight: bold;
            color: {accent};
            background: transparent;
        """)

        subtitle_label = QLabel(subtitle)
        subtitle_label.setStyleSheet("""
            font-size: 11px;
            color: #8190A0;
            background: transparent;
        """)

        header.addWidget(title_label)
        header.addWidget(subtitle_label)

        main_layout.addLayout(header)

        # کارت فرم
        form_card = QFrame()
        form_card.setObjectName("formCard")

        form_layout = QVBoxLayout(form_card)
        form_layout.setContentsMargins(22, 22, 22, 22)
        form_layout.setSpacing(12)

        # انتخاب کالا
        product_label = QLabel("انتخاب کالا")
        product_label.setObjectName("fieldLabel")

        self.product_combo = QComboBox()

        form_layout.addWidget(product_label)
        form_layout.addWidget(self.product_combo)

        # تعداد
        quantity_label = QLabel("تعداد کالا")
        quantity_label.setObjectName("fieldLabel")

        self.quantity_input = QLineEdit()
        self.quantity_input.setPlaceholderText(
            "تعداد کالا را وارد کنید"
        )

        form_layout.addWidget(quantity_label)
        form_layout.addWidget(self.quantity_input)
        # علت خروج
        self.reason_combo = None

        if not is_in:

            reason_label = QLabel("علت خروج کالا")
            reason_label.setObjectName("fieldLabel")

            self.reason_combo = QComboBox()

            self.reason_combo.addItems([
                "خرابی کالا",
                "مصرف داخلی",
                "مفقودی",
                "انتقال به انبار دیگر",
                "سایر موارد"
            ])

            form_layout.addWidget(reason_label)
            form_layout.addWidget(self.reason_combo)

        # توضیحات
        note_label = QLabel("توضیحات")
        note_label.setObjectName("fieldLabel")

        self.note_input = QLineEdit()
        self.note_input.setPlaceholderText(
            "توضیحات اختیاری را وارد کنید"
        )

        form_layout.addWidget(note_label)
        form_layout.addWidget(self.note_input)

        main_layout.addWidget(form_card)

        # دکمه ثبت
        save_button = QPushButton(button_text)
        save_button.setObjectName("saveButton")
        save_button.setStyleSheet(f"""
            QPushButton#saveButton {{
                background-color: {accent};
            }}

            QPushButton#saveButton:hover {{
                background-color: #285B87;
            }}
        """)

        save_button.clicked.connect(self.save_movement)

        main_layout.addWidget(save_button)

        footer = QLabel("سامانه هوشمند مدیریت انبار")
        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("""
            color: #9AA7B5;
            font-size: 10px;
            background: transparent;
        """)

        main_layout.addWidget(footer)

        self.load_products()

    def load_products(self):

        connection = sqlite3.connect("inventory.db")
        cursor = connection.cursor()

        try:
            cursor.execute("""
                SELECT id, name, quantity
                FROM products
                ORDER BY name
            """)

            products = cursor.fetchall()

        finally:
            connection.close()

        self.product_combo.clear()

        for product in products:

            product_id, name, quantity = product

            self.product_combo.addItem(
                f"{name} | موجودی: {quantity}",
                product_id
            )

    def save_movement(self):

        product_id = self.product_combo.currentData()

        if product_id is None:
            QMessageBox.warning(
                self, "خطا", "ابتدا یک کالا ثبت کنید."
            )
            return

        try:
            quantity = int(self.quantity_input.text())

            if quantity <= 0:
                raise ValueError

        except ValueError:
            QMessageBox.warning(
                self, "خطا", "تعداد معتبر وارد کنید."
            )
            return

        note = self.note_input.text().strip()

        # اضافه کردن علت خروج به توضیحات
        if self.movement_type == "OUT":

            reason = self.reason_combo.currentText()

            if note:
                note = f"{reason} - {note}"
            else:
                note = reason

        try:

            connection = sqlite3.connect("inventory.db")
            cursor = connection.cursor()

            cursor.execute(
                "SELECT quantity FROM products WHERE id = ?",
                (product_id,)
            )

            product = cursor.fetchone()
            connection.close()

            if product is None:
                QMessageBox.warning(
                    self, "خطا", "کالا پیدا نشد."
                )
                return

            current_quantity = product[0]

            if (
                self.movement_type == "OUT"
                and quantity > current_quantity
            ):
                QMessageBox.warning(
                    self,
                    "موجودی ناکافی",
                    f"موجودی فعلی فقط {current_quantity} عدد است."
                )
                return
            update_stock(
                product_id,
                quantity,
                self.movement_type,
                note
            )

            self.dashboard_updated.emit()

            self.load_products()
            self.quantity_input.clear()
            self.note_input.clear()

            QMessageBox.information(
                self,
                "موفقیت",
                "عملیات با موفقیت ثبت شد."
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "خطا",
                str(error)
            )