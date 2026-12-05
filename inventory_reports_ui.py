from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMessageBox,
    QFrame, QScrollArea
)

from PyQt5.QtCore import Qt

from inventory_reports import get_inventory_reports

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

import arabic_reshaper
from bidi.algorithm import get_display


def fa(text):
    return get_display(arabic_reshaper.reshape(str(text)))


class InventoryReportsPage(QWidget):

    def __init__(self):
        super().__init__()

        self.setWindowTitle("گزارش‌های انبار")
        self.setMinimumSize(1100, 750)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QWidget {
                background-color: #F3F6FA;
                font-family: Tahoma;
                color: #26364A;
            }

            QLabel {
                background: transparent;
            }

            QPushButton {
                background-color: #2878B5;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 11px 20px;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #1B5D91;
            }

            QTableWidget {
                background-color: white;
                alternate-background-color: #F1F6FA;
                border: 1px solid #DCE5EE;
                border-radius: 10px;
                gridline-color: #E8EEF4;
                padding: 5px;
                selection-background-color: #D6EAF8;
                selection-color: #1B3550;
            }

            QHeaderView::section {
                background-color: #263F5B;
                color: white;
                padding: 12px;
                border: none;
                font-weight: bold;
            }
        """)

        # صفحه قابل اسکرول
        outer_layout = QVBoxLayout(self)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        content = QWidget()
        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(22, 20, 22, 20)
        main_layout.setSpacing(18)

        scroll.setWidget(content)
        outer_layout.addWidget(scroll)

        # عنوان اصلی
        header_layout = QHBoxLayout()

        title = QLabel("داشبورد مدیریت انبار")
        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #263F5B;
        """)

        subtitle = QLabel("گزارش و تحلیل وضعیت موجودی")
        subtitle.setStyleSheet("""
            font-size: 12px;
            color: #8191A3;
        """)

        title_layout = QVBoxLayout()
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        refresh_button = QPushButton("↻  به‌روزرسانی گزارش‌ها")
        refresh_button.clicked.connect(self.load_reports)

        header_layout.addWidget(refresh_button)
        main_layout.addLayout(header_layout)

        # کارت‌های آماری
        stats_layout = QGridLayout()
        stats_layout.setSpacing(14)

        self.product_label = QLabel("0")
        self.quantity_label = QLabel("0")
        self.purchase_label = QLabel("0")
        self.sale_label = QLabel("0")

        stats = [
            ("تعداد کالاها", self.product_label, "#2878B5"),
            ("مجموع موجودی", self.quantity_label, "#239B80"),
            ("ارزش خرید موجودی", self.purchase_label, "#8E67B2"),
            ("ارزش فروش موجودی", self.sale_label, "#D58B36")
        ]

        for index, (name, value, color) in enumerate(stats):

            card = QFrame()
            card.setStyleSheet(f"""
                QFrame {{
                    background-color: white;
                    border-radius: 12px;
                    border-right: 5px solid {color};
                }}
            """)
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(16, 15, 16, 15)

            name_label = QLabel(name)
            name_label.setStyleSheet("""
                font-size: 13px;
                color: #8493A5;
                border: none;
            """)

            value.setStyleSheet(f"""
                font-size: 22px;
                font-weight: bold;
                color: {color};
                border: none;
            """)

            card_layout.addWidget(name_label)
            card_layout.addWidget(value)

            stats_layout.addWidget(card, 0, index)

        main_layout.addLayout(stats_layout)

        # ورود و خروج کالا
        movement_frame = QFrame()
        movement_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 10px;
            }
        """)

        movement_layout = QHBoxLayout(movement_frame)
        movement_layout.setContentsMargins(20, 12, 20, 12)

        self.in_label = QLabel("ورود کالا: 0")
        self.out_label = QLabel("خروج کالا: 0")

        self.in_label.setStyleSheet(
            "color: #239B80; font-weight: bold; font-size: 14px;"
        )

        self.out_label.setStyleSheet(
            "color: #D35454; font-weight: bold; font-size: 14px;"
        )

        movement_layout.addWidget(self.in_label)
        movement_layout.addStretch()
        movement_layout.addWidget(self.out_label)

        main_layout.addWidget(movement_frame)

        # عنوان نمودارها
        chart_title = QLabel("تحلیل گرافیکی انبار")
        chart_title.setStyleSheet("""
            font-size: 19px;
            font-weight: bold;
            color: #263F5B;
            padding-top: 5px;
        """)

        main_layout.addWidget(chart_title)

        # پنل نمودارها
        chart_frame = QFrame()
        chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border-radius: 12px;
            }
        """)

        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(12, 12, 12, 12)

        self.figure = Figure(figsize=(12, 8), dpi=100)
        self.canvas = FigureCanvasQTAgg(self.figure)

        self.canvas.setMinimumHeight(650)

        chart_layout.addWidget(self.canvas)
        main_layout.addWidget(chart_frame)

        # جدول کالاها
        table_title = QLabel("جزئیات موجودی کالاها")
        table_title.setStyleSheet("""
            font-size: 19px;
            font-weight: bold;
            color: #263F5B;
            padding-top: 5px;
        """)

        main_layout.addWidget(table_title)

        self.product_table = QTableWidget()
        self.product_table.setColumnCount(6)

        self.product_table.setHorizontalHeaderLabels([
            "نام کالا",
            "موجودی",
            "قیمت خرید",
            "قیمت فروش",
            "ارزش خرید موجودی",
            "ارزش فروش موجودی"
        ])

        self.product_table.setEditTriggers(
            QTableWidget.NoEditTriggers
        )

        self.product_table.setAlternatingRowColors(True)
        self.product_table.verticalHeader().setVisible(False)

        self.product_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch
        )

        self.product_table.setMinimumHeight(220)

        main_layout.addWidget(self.product_table)

        self.load_reports()

    # =====================================
    # نمودارهای گزارش انبار
    # =====================================

    def update_charts(self, data):

        self.figure.clear()

        products = data["product_details"]

        names = [fa(item[0]) for item in products]
        quantities = [item[1] for item in products]

        # نمودار اول: موجودی کالاها
        ax1 = self.figure.add_subplot(221)

        if products:
            ax1.bar(names, quantities, color="#2878B5")

            ax1.set_title(fa("موجودی کالاها"))
            ax1.set_ylabel(fa("تعداد موجودی"))
            ax1.tick_params(
                axis="x",
                rotation=30,
                labelsize=8
            )

        else:
            ax1.set_title(fa("کالایی ثبت نشده است"))

        # نمودار دوم: ورود و خروج
        ax2 = self.figure.add_subplot(222)

        total_in = data["total_in"]
        total_out = data["total_out"]

        if total_in + total_out > 0:

            ax2.pie(
                [total_in, total_out],
                labels=[
                    fa("ورود کالا"),
                    fa("خروج کالا")
                ],
                autopct="%1.1f%%",
                startangle=90,
                colors=["#2878B5", "#D97745"],
                wedgeprops={
                    "edgecolor": "white",
                    "linewidth": 2
                }
            )

            ax2.set_title(fa("نسبت ورود و خروج کالا"))

        else:
            ax2.set_title(fa("هنوز حرکتی ثبت نشده است"))

        # نمودار سوم: مقایسه ارزش خرید و فروش کالاها
        # این نمودار فضای دو ردیف پایین را اشغال می‌کند

        ax3 = self.figure.add_subplot(212)

        if products:

            x = range(len(products))
            width = 0.35

            purchase_values = [item[4] for item in products]
            sale_values = [item[5] for item in products]

            ax3.bar(
                [i - width / 2 for i in x],
                purchase_values,
                width,
                label=fa("خرید"),
                color="#2878B5"
            )

            ax3.bar(
                [i + width / 2 for i in x],
                sale_values,
                width,
                label=fa("فروش"),
                color="#D97745"
            )

            ax3.set_xticks(list(x))
            ax3.set_xticklabels(names, rotation=30, fontsize=8)

            ax3.legend()

        ax3.set_title(fa("مقایسه ارزش خرید و فروش کالاها"))
        ax3.set_ylabel(fa("ارزش ریالی"))

        self.figure.tight_layout(pad=3)
        self.canvas.draw()

    # =====================================
    # بارگذاری و به‌روزرسانی گزارش‌ها
    # =====================================

    def load_reports(self):

        try:
            data = get_inventory_reports()

            self.product_label.setText(
                str(data["product_count"])
            )

            self.quantity_label.setText(
                str(data["total_quantity"])
            )

            self.purchase_label.setText(
                f'{data["purchase_value"]:,.0f}'
            )

            self.sale_label.setText(
                f'{data["sale_value"]:,.0f}'
            )

            self.in_label.setText(
                f'ورود کالا: {data["total_in"]:,}'
            )

            self.out_label.setText(
                f'خروج کالا: {data["total_out"]:,}'
            )

            products = data["product_details"]

            self.product_table.setRowCount(len(products))

            for row, product in enumerate(products):

                for column, value in enumerate(product):

                    if column >= 2:
                        value = f"{value:,.0f}"

                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter)

                    self.product_table.setItem(
                        row, column, item
                    )

            self.update_charts(data)

        except Exception as error:

            QMessageBox.critical(
                self,
                "خطا در گزارش‌گیری",
                str(error)
            )
