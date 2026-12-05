from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox,
    QFrame, QScrollArea
)

from PyQt5.QtCore import Qt

from smart_analysis import get_smart_analysis


class SmartAnalysisPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("تحلیل هوشمند انبار")
        self.setMinimumSize(1000, 700)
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

            QLabel#section_title {
                font-size: 15px;
                font-weight: bold;
                color: #1D3047;
            }

            QLabel#section_description {
                font-size: 10px;
                color: #8291A3;
            }

            QFrame#analysis_card {
                background-color: white;
                border: 1px solid #E5EAF0;
                border-radius: 12px;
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
                padding: 10px;
                border: none;
                font-weight: bold;
            }

            QTableWidget::item {
                padding: 7px;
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

            QScrollArea {
                border: none;
                background-color: transparent;
            }

            QScrollBar:vertical {
                background: #E8EDF3;
                width: 9px;
                border-radius: 4px;
                margin: 2px;
            }

            QScrollBar::handle:vertical {
                background: #AAB8C8;
                border-radius: 4px;
                min-height: 30px;
            }

            QScrollBar::handle:vertical:hover {
                background: #8295AA;
            }

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)

        # چیدمان اصلی
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(22, 20, 22, 20)
        outer_layout.setSpacing(15)

        # عنوان و دکمه به‌روزرسانی
        header_layout = QHBoxLayout()

        title_layout = QVBoxLayout()

        title = QLabel("تحلیل هوشمند انبار")
        title.setObjectName("page_title")

        subtitle = QLabel(
            "بررسی وضعیت موجودی، عملکرد فروش و پیشنهادهای هوشمند سفارش"
        )
        subtitle.setObjectName("page_subtitle")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        refresh_button = QPushButton("↻  به‌روزرسانی تحلیل‌ها")
        refresh_button.setObjectName("refresh_button")
        refresh_button.setCursor(Qt.PointingHandCursor)
        refresh_button.clicked.connect(self.load_analysis)

        header_layout.addWidget(refresh_button)
        outer_layout.addLayout(header_layout)

        # ناحیه اسکرول
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(2, 2, 8, 2)
        content_layout.setSpacing(16)

        # کارت کالاهای کم موجودی
        low_stock_card = self.create_section(
            "⚠️  کالاهای کم‌موجودی",
            "کالاهایی که موجودی آن‌ها به حداقل موجودی رسیده یا کمتر از آن است",
            ["نام کالا", "موجودی فعلی", "حداقل موجودی"]
        )

        self.low_stock_table = low_stock_card[1]
        content_layout.addWidget(low_stock_card[0])

        # کارت کالاهای پرفروش
        top_products_card = self.create_section(
            "🏆  ۵ کالای پرفروش",
            "محصولاتی که بیشترین تعداد فروش را داشته‌اند",
            ["نام کالا", "تعداد فروش"]
        )

        self.top_products_table = top_products_card[1]
        content_layout.addWidget(top_products_card[0])

        # کارت کالاهای بدون فروش
        unsold_card = self.create_section(
            "📦  کالاهای بدون فروش",
            "کالاهایی که تاکنون در هیچ فاکتوری فروخته نشده‌اند",
            ["نام کالا"]
        )

        self.unsold_table = unsold_card[1]
        content_layout.addWidget(unsold_card[0])

        # کارت پیشنهاد سفارش مجدد
        reorder_card = self.create_section(
            "🛒  پیشنهاد سفارش مجدد",
            "مقدار پیشنهادی برای تأمین مجدد موجودی کالاها",
            ["نام کالا", "موجودی فعلی", "تعداد پیشنهادی سفارش"]
        )

        self.reorder_table = reorder_card[1]
        content_layout.addWidget(reorder_card[0])

        content_layout.addStretch()

        scroll_area.setWidget(content)
        outer_layout.addWidget(scroll_area)

        self.load_analysis()

    def create_section(self, title_text, description_text, headers):

        card = QFrame()
        card.setObjectName("analysis_card")

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(16, 15, 16, 16)
        card_layout.setSpacing(10)

        title = QLabel(title_text)
        title.setObjectName("section_title")

        description = QLabel(description_text)
        description.setObjectName("section_description")

        card_layout.addWidget(title)
        card_layout.addWidget(description)

        table = QTableWidget()
        table.setColumnCount(len(headers))
        table.setHorizontalHeaderLabels(headers)

        table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        table.setSelectionBehavior(
            QTableWidget.SelectRows
        )

        table.setSelectionMode(
            QTableWidget.SingleSelection
        )

        table.setAlternatingRowColors(True)
        table.verticalHeader().setVisible(False)
        table.verticalHeader().setDefaultSectionSize(36)

        table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        table.setMinimumHeight(100)

        card_layout.addWidget(table)

        return card, table

    def fill_table(self, table, data):

        table.setRowCount(len(data))

        for row, record in enumerate(data):

            for column, value in enumerate(record):

                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)

                table.setItem(row, column, item)

        # تنظیم ارتفاع جدول متناسب با تعداد ردیف‌ها
        header_height = table.horizontalHeader().height()
        row_height = table.verticalHeader().defaultSectionSize()

        total_height = header_height + (len(data) * row_height) + 5

        table.setMinimumHeight(max(100, total_height))

    def load_analysis(self):

        try:

            data = get_smart_analysis()

            self.fill_table(
                self.low_stock_table,
                data["low_stock"]
            )

            self.fill_table(
                self.top_products_table,
                data["top_products"]
            )
            self.fill_table(
                self.unsold_table,
                data["unsold_products"]
            )

            self.fill_table(
                self.reorder_table,
                data["reorder_suggestions"]
            )

        except Exception as error:

            QMessageBox.critical(
                self,
                "خطا در تحلیل",
                str(error)
            )