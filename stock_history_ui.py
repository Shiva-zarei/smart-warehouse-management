import sqlite3

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox,
    QHeaderView, QAbstractItemView, QFrame
)

from PyQt5.QtGui import QColor
from PyQt5.QtCore import Qt


class StockHistoryPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("تاریخچه ورود و خروج کالا")
        self.resize(1050, 650)
        self.setMinimumSize(850, 500)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QWidget {
                background-color: #F2F5F9;
                font-family: Tahoma;
                color: #26374A;
            }

            QFrame#tableCard {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 14px;
            }

            QPushButton {
                background-color: #285B87;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 11px 18px;
                font-size: 12px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #3679B7;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F5F8FB;
                border: none;
                gridline-color: #E9EEF3;
                font-size: 11px;
                selection-background-color: #DCEBFA;
                selection-color: #20364E;
            }

            QHeaderView::section {
                background-color: #EAF0F6;
                color: #304860;
                padding: 13px 8px;
                border: none;
                border-bottom: 2px solid #D8E2EC;
                font-weight: bold;
                font-size: 11px;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 25, 25, 25)
        main_layout.setSpacing(18)

        # عنوان صفحه
        header_layout = QHBoxLayout()

        title_section = QVBoxLayout()
        title_section.setSpacing(7)

        title = QLabel("تاریخچه عملیات انبار")
        title.setStyleSheet("""
            font-size: 23px;
            font-weight: bold;
            color: #20364E;
            background: transparent;
        """)

        subtitle = QLabel(
            "مشاهده سوابق ورود و خروج کالاها و جزئیات عملیات"
        )

        subtitle.setStyleSheet("""
            font-size: 11px;
            color: #8291A1;
            background: transparent;
        """)

        title_section.addWidget(title)
        title_section.addWidget(subtitle)

        header_layout.addLayout(title_section)
        header_layout.addStretch()

        refresh_button = QPushButton("⟳  به‌روزرسانی تاریخچه")
        refresh_button.setMinimumHeight(42)
        refresh_button.clicked.connect(self.load_history)

        header_layout.addWidget(refresh_button)

        main_layout.addLayout(header_layout)

        # کارت جدول
        table_card = QFrame()
        table_card.setObjectName("tableCard")

        card_layout = QVBoxLayout(table_card)
        card_layout.setContentsMargins(15, 18, 15, 15)

        self.table = QTableWidget()
        self.table.setLayoutDirection(Qt.RightToLeft)

        self.table.horizontalHeader().setDefaultAlignment(
            Qt.AlignRight | Qt.AlignVCenter
        )

        self.table.setColumnCount(6)

        self.table.setHorizontalHeaderLabels([
            "شناسه",
            "نام کالا",
            "نوع عملیات",
            "تعداد",
            "توضیحات",
            "تاریخ و ساعت"
        ])

        self.table.setEditTriggers(
            QAbstractItemView.NoEditTriggers
        )

        self.table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        )

        self.table.setSelectionMode(
            QAbstractItemView.SingleSelection
        )

        self.table.setAlternatingRowColors(True)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(42)

        self.table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.table.setShowGrid(False)

        card_layout.addWidget(self.table)

        main_layout.addWidget(table_card)

        # پایین صفحه
        footer = QLabel(
            "سامانه هوشمند مدیریت و تحلیل انبار"
        )

        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("""
            color: #98A5B3;
            font-size: 10px;
            background: transparent;
        """)

        main_layout.addWidget(footer)

        self.load_history()

    def load_history(self):

        connection = None

        try:
            connection = sqlite3.connect("inventory.db")
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    stock_movements.id,
                    products.name,
                    stock_movements.movement_type,
                    stock_movements.quantity,
                    stock_movements.note,
                    stock_movements.created_at
                FROM stock_movements
                JOIN products
                ON stock_movements.product_id = products.id
                ORDER BY stock_movements.id DESC
            """)

            records = cursor.fetchall()

            self.table.setRowCount(len(records))

            for row, record in enumerate(records):

                for column, value in enumerate(record):

                    if value is None:
                        value = ""

                    item = QTableWidgetItem(str(value))

                    item.setTextAlignment(
                        Qt.AlignRight | Qt.AlignVCenter
                    )

                    if column == 2:

                        if value == "IN":
                            item.setText("ورود")
                            item.setForeground(
                                QColor("#16803C")
                            )
                            item.setBackground(
                                QColor("#E5F5E9")
                            )

                        elif value == "OUT":
                            item.setText("خروج")
                            item.setForeground(
                                QColor("#C62828")
                            )
                            item.setBackground(
                                QColor("#FCE8E8")
                            )

                    self.table.setItem(row, column, item)

        except sqlite3.Error as error:

            QMessageBox.critical(
                self,
                "خطای پایگاه داده",
                str(error)
            )

        finally:
            if connection:
                connection.close()
