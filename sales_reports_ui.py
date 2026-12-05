import sqlite3

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QMessageBox, QHeaderView,
    QFrame
)

from PyQt5.QtCore import Qt


class SalesReportsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("گزارش فروش و فاکتورها")
        self.setMinimumSize(950, 650)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QWidget {
                background-color: #F3F6FA;
                font-family: Tahoma;
                font-size: 12px;
                color: #26384A;
            }

            QLabel#page_title {
                font-size: 23px;
                font-weight: bold;
                color: #1D3047;
            }

            QLabel#page_subtitle {
                font-size: 11px;
                color: #8291A3;
            }

            QFrame#stat_card {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 12px;
            }

            QLabel#stat_title {
                color: #8291A3;
                font-size: 12px;
            }

            QLabel#stat_value {
                font-size: 23px;
                font-weight: bold;
                color: #1D3047;
            }

            QFrame#table_card {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 12px;
            }

            QLabel#section_title {
                font-size: 15px;
                font-weight: bold;
                color: #1D3047;
            }

            QTableWidget {
                background-color: white;
                border: none;
                gridline-color: #EDF1F5;
                alternate-background-color: #F7F9FC;
                selection-background-color: #DCEBFA;
                selection-color: #1D3047;
                border-radius: 8px;
            }

            QHeaderView::section {
                background-color: #1D3047;
                color: white;
                padding: 11px;
                border: none;
                font-weight: bold;
            }

            QTableWidget::item {
                padding: 8px;
            }

            QPushButton#refresh_button {
                background-color: #2878B5;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }

            QPushButton#refresh_button:hover {
                background-color: #1F6398;
            }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(25, 22, 25, 22)
        main_layout.setSpacing(16)

        # عنوان صفحه
        header_layout = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("گزارش فروش و فاکتورها")
        title.setObjectName("page_title")

        subtitle = QLabel(
            "بررسی آمار فروش و مشاهده جزئیات فاکتورهای ثبت‌شده"
        )
        subtitle.setObjectName("page_subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        refresh_button = QPushButton("↻  به‌روزرسانی گزارش‌ها")
        refresh_button.setObjectName("refresh_button")
        refresh_button.setCursor(Qt.PointingHandCursor)
        refresh_button.clicked.connect(self.load_reports)

        header_layout.addWidget(refresh_button)

        main_layout.addLayout(header_layout)

        # کارت‌های آماری
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(14)

        self.invoice_label = QLabel("0")
        self.sales_label = QLabel("0")
        self.average_label = QLabel("0")

        stats = [
            ("تعداد فاکتورهای ثبت‌شده", self.invoice_label, "#2878B5"),
            ("مجموع مبلغ فروش", self.sales_label, "#21966B"),
            ("میانگین مبلغ هر فاکتور", self.average_label, "#D68A28")
        ]
        for name, value_label, accent in stats:

            card = QFrame()
            card.setObjectName("stat_card")

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 16, 18, 16)
            card_layout.setSpacing(12)

            name_label = QLabel(name)
            name_label.setObjectName("stat_title")

            value_label.setObjectName("stat_value")
            value_label.setStyleSheet(
                f"color: {accent}; font-size: 23px; font-weight: bold;"
            )

            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)
            card_layout.addStretch()

            stats_layout.addWidget(card)

        main_layout.addLayout(stats_layout)

        # کارت فهرست فاکتورها
        invoice_card = QFrame()
        invoice_card.setObjectName("table_card")

        invoice_layout = QVBoxLayout(invoice_card)
        invoice_layout.setContentsMargins(16, 15, 16, 16)
        invoice_layout.setSpacing(12)

        invoice_title = QLabel("فهرست فاکتورها")
        invoice_title.setObjectName("section_title")

        invoice_layout.addWidget(invoice_title)

        self.invoice_table = QTableWidget()
        self.invoice_table.setColumnCount(4)

        self.invoice_table.setHorizontalHeaderLabels([
            "شماره فاکتور",
            "تاریخ ثبت",
            "تعداد اقلام",
            "مبلغ کل"
        ])

        self.invoice_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.invoice_table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        self.invoice_table.setSelectionMode(
            QTableWidget.SingleSelection
        )

        self.invoice_table.setAlternatingRowColors(True)
        self.invoice_table.verticalHeader().setVisible(False)
        self.invoice_table.verticalHeader().setDefaultSectionSize(38)

        self.invoice_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.invoice_table.cellClicked.connect(
            self.load_invoice_details
        )

        invoice_layout.addWidget(self.invoice_table)

        main_layout.addWidget(invoice_card, 3)

        # کارت جزئیات فاکتور
        details_card = QFrame()
        details_card.setObjectName("table_card")

        details_layout = QVBoxLayout(details_card)
        details_layout.setContentsMargins(16, 15, 16, 16)
        details_layout.setSpacing(12)

        details_title = QLabel("جزئیات فاکتور انتخاب‌شده")
        details_title.setObjectName("section_title")

        details_layout.addWidget(details_title)

        self.details_table = QTableWidget()
        self.details_table.setColumnCount(4)

        self.details_table.setHorizontalHeaderLabels([
            "نام کالا",
            "تعداد",
            "قیمت واحد",
            "مبلغ نهایی"
        ])

        self.details_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.details_table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        self.details_table.setAlternatingRowColors(True)
        self.details_table.verticalHeader().setVisible(False)
        self.details_table.verticalHeader().setDefaultSectionSize(36)

        self.details_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        details_layout.addWidget(self.details_table)

        main_layout.addWidget(details_card, 2)

        self.load_reports()

    def load_reports(self):

        connection = None

        try:
            connection = sqlite3.connect("inventory.db")
            cursor = connection.cursor()

            cursor.execute("""
                SELECT COUNT(*), COALESCE(SUM(total_amount), 0)
                FROM sales
            """)

            invoice_count, total_sales = cursor.fetchone()

            average = (
                total_sales / invoice_count
                if invoice_count > 0 else 0
            )
            self.invoice_label.setText(str(invoice_count))
            self.sales_label.setText(f"{total_sales:,.0f}")
            self.average_label.setText(f"{average:,.0f}")

            cursor.execute("""
                SELECT
                    sales.id,
                    sales.invoice_number,
                    sales.created_at,
                    COUNT(sale_items.id),
                    COALESCE(SUM(sale_items.quantity), 0),
                    sales.total_amount
                FROM sales
                LEFT JOIN sale_items
                    ON sales.id = sale_items.sale_id
                GROUP BY sales.id
                ORDER BY sales.id DESC
            """)

            invoices = cursor.fetchall()

            self.invoice_table.setRowCount(len(invoices))

            for row, invoice in enumerate(invoices):

                invoice_id = invoice[0]

                values = [
                    invoice[1],
                    invoice[2],
                    invoice[4],
                    f"{invoice[5]:,.0f}"
                ]

                for column, value in enumerate(values):

                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)

                    if column == 0:
                        item.setData(Qt.UserRole, invoice_id)

                    self.invoice_table.setItem(
                        row, column, item
                    )

            self.details_table.setRowCount(0)

        except sqlite3.Error as error:
            QMessageBox.critical(
                self,
                "خطای پایگاه داده",
                str(error)
            )

        finally:
            if connection:
                connection.close()

    def load_invoice_details(self, row, column):

        item = self.invoice_table.item(row, 0)

        if item is None:
            return

        invoice_id = item.data(Qt.UserRole)

        connection = None

        try:
            connection = sqlite3.connect("inventory.db")
            cursor = connection.cursor()

            cursor.execute("""
                SELECT
                    products.name,
                    sale_items.quantity,
                    sale_items.unit_price
                FROM sale_items
                JOIN products
                    ON products.id = sale_items.product_id
                WHERE sale_items.sale_id = ?
            """, (invoice_id,))

            details = cursor.fetchall()

            self.details_table.setRowCount(len(details))

            for row_index, detail in enumerate(details):

                name, quantity, price = detail

                values = [
                    name,
                    quantity,
                    f"{price:,.0f}",
                    f"{price * quantity:,.0f}"
                ]

                for col_index, value in enumerate(values):

                    table_item = QTableWidgetItem(str(value))
                    table_item.setTextAlignment(Qt.AlignCenter)

                    self.details_table.setItem(
                        row_index,
                        col_index,
                        table_item
                    )

        except sqlite3.Error as error:
            QMessageBox.critical(
                self,
                "خطای پایگاه داده",
                str(error)
            )

        finally:
            if connection:
                connection.close()