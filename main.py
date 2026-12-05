import sys

from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel,
    QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QGridLayout, QButtonGroup, QDialog,
    QScrollArea
)
from PyQt5.QtCore import Qt

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg
from matplotlib.figure import Figure

import arabic_reshaper
from bidi.algorithm import get_display

from reports import get_dashboard_stats
from smart_analysis import get_inventory_status

from products_ui import ProductsPage
from stock_ui import StockPage
from stock_history_ui import StockHistoryPage
from sales_ui import SalesPage
from sales_reports_ui import SalesReportsPage
from smart_analysis_ui import SmartAnalysisPage
from inventory_reports_ui import InventoryReportsPage


# =====================================
# اصلاح نمایش متن فارسی در نمودار
# =====================================

def fa(text):
    return get_display(arabic_reshaper.reshape(str(text)))


# =====================================
# پنجره انتخاب ورود یا خروج کالا
# =====================================

class StockMenuDialog(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setWindowTitle("ثبت ورود و خروج کالا")
        self.setFixedSize(400, 250)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QDialog {
                background-color: #F2F5F9;
            }

            QLabel {
                color: #26374A;
                font-family: Tahoma;
            }

            QPushButton {
                border: none;
                border-radius: 10px;
                padding: 14px;
                font-family: Tahoma;
                font-size: 13px;
                font-weight: bold;
            }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        title = QLabel("نوع عملیات را انتخاب کنید")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            padding: 10px;
        """)

        layout.addWidget(title)

        self.in_button = QPushButton("📥  ثبت ورود کالا")
        self.in_button.setMinimumHeight(55)
        self.in_button.setStyleSheet("""
            QPushButton {
                background-color: #279B78;
                color: white;
            }
            QPushButton:hover {
                background-color: #218765;
            }
        """)

        self.out_button = QPushButton("📤  ثبت خروج کالا")
        self.out_button.setMinimumHeight(55)
        self.out_button.setStyleSheet("""
            QPushButton {
                background-color: #D78A35;
                color: white;
            }
            QPushButton:hover {
                background-color: #BE7628;
            }
        """)

        layout.addWidget(self.in_button)
        layout.addWidget(self.out_button)

        self.in_button.clicked.connect(self.open_stock_in)
        self.out_button.clicked.connect(self.open_stock_out)

    def open_stock_in(self):
        self.stock_window = StockPage("IN")

        if hasattr(self.parent(), "refresh_dashboard"):
            self.stock_window.dashboard_updated.connect(
                self.parent().refresh_dashboard
            )

        self.stock_window.show()
        self.hide()

    def open_stock_out(self):
        self.stock_window = StockPage("OUT")

        if hasattr(self.parent(), "refresh_dashboard"):
            self.stock_window.dashboard_updated.connect(
                self.parent().refresh_dashboard
            )

        self.stock_window.show()
        self.hide()


# =====================================
# پنجره اصلی برنامه
# =====================================

class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()

        self.dashboard_values = {}
        self.setWindowTitle("سامانه هوشمند مدیریت انبار")
        self.setGeometry(150, 100, 1250, 800)
        self.setMinimumSize(1050, 700)
        self.setLayoutDirection(Qt.RightToLeft)

        self.setStyleSheet("""
            QMainWindow {
                background-color: #F2F5F9;
            }

            QWidget {
                font-family: Tahoma;
            }

            QLabel {
                color: #26374A;
            }

            QPushButton {
                font-size: 13px;
                border: none;
                border-radius: 9px;
            }

            QFrame#statCard {
                background-color: white;
                border: 1px solid #E7ECF2;
                border-radius: 14px;
            }

            QFrame#quickCard {
                background-color: white;
                border: 1px solid #E7ECF2;
                border-radius: 13px;
            }
        """)

        central = QWidget()
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # -------------------------
        # منوی کناری
        # -------------------------

        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(235)

        sidebar.setStyleSheet("""
            QFrame#sidebar {
                background-color: #1D3047;
                border: none;
            }
        """)

        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(13, 20, 13, 20)
        side_layout.setSpacing(9)

        logo = QLabel("📦  انبار هوشمند")
        logo.setAlignment(Qt.AlignCenter)

        logo.setStyleSheet("""
            color: white;
            font-size: 19px;
            font-weight: bold;
            padding: 20px 5px;
        """)

        side_layout.addWidget(logo)

        subtitle = QLabel("سیستم مدیریت و تحلیل موجودی")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("""
            color: #AFC1D4;
            font-size: 10px;
            padding-bottom: 20px;
        """)

        side_layout.addWidget(subtitle)

        menu_items = [
            "🏠  صفحه اصلی",
            "📦  مدیریت کالاها",
            "📦  ثبت ورود و خروج کالا",
            "📋  تاریخچه ورود و خروج",
            "🧾  فروش و فاکتور",
            "📊  گزارش‌های انبار",
            "📈  گزارش فروش و فاکتورها",
            "🧠  تحلیل هوشمند",
        ]

        self.button_group = QButtonGroup(self)
        self.button_group.setExclusive(True)

        for item in menu_items:

            button = QPushButton(item)
            button.setCheckable(True)
            button.setMinimumHeight(45)

            button.setStyleSheet("""
                QPushButton {
                    background-color: transparent;
                    color: #D5DFEA;
                    text-align: right;
                    padding: 10px 13px;
                    border-radius: 8px;
                    font-size: 12px;
                }

                QPushButton:hover {
                    background-color: #304B68;
                    color: white;
                }

                QPushButton:checked {
                    background-color: #3679B7;
                    color: white;
                    font-weight: bold;
                    border-right: 4px solid #8CC8FF;
                }
            """)

            self.button_group.addButton(button)

            if "صفحه اصلی" in item:
                button.setChecked(True)

            if "مدیریت کالاها" in item:
                button.clicked.connect(self.open_products_page)

            elif "ثبت ورود و خروج کالا" in item:
                button.clicked.connect(self.open_stock_menu)

            elif "تاریخچه ورود و خروج" in item:
                button.clicked.connect(self.open_stock_history)

            elif "گزارش فروش و فاکتورها" in item:
                button.clicked.connect(self.open_sales_reports)
                
            elif "فروش و فاکتور" in item:
                button.clicked.connect(self.open_sales_page)

            elif "گزارش‌های انبار" in item:
                button.clicked.connect(self.open_inventory_reports)

            elif "تحلیل هوشمند" in item:
                button.clicked.connect(self.open_smart_analysis)

            side_layout.addWidget(button)

        side_layout.addStretch()

        version = QLabel("WAREHOUSE SYSTEM\nVersion 1.0")
        version.setAlignment(Qt.AlignCenter)
        version.setStyleSheet("""
            color: #8297AD;
            font-size: 10px;
            padding: 15px;
        """)

        side_layout.addWidget(version)

        # -------------------------
        # بخش اصلی داشبورد
        # -------------------------

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(32, 27, 32, 25)
        content_layout.setSpacing(18)

        # عنوان صفحه

        header_layout = QHBoxLayout()

        title = QLabel("داشبورد اصلی")
        title.setStyleSheet("""
            font-size: 25px;
            font-weight: bold;
            color: #20364E;
        """)

        header_layout.addWidget(title)
        header_layout.addStretch()

        header_tag = QLabel("●  سامانه فعال")
        header_tag.setStyleSheet("""
            background-color: #E4F5EC;
            color: #258653;
            border-radius: 10px;
            padding: 8px 13px;
            font-size: 11px;
            font-weight: bold;
        """)

        header_layout.addWidget(header_tag)

        content_layout.addLayout(header_layout)

        # -------------------------
        # بنر خوشامدگویی
        # -------------------------

        welcome_banner = QFrame()
        welcome_banner.setMinimumHeight(135)

        welcome_banner.setStyleSheet("""
            QFrame {
                background-color: #285B87;
                border-radius: 15px;
            }
        """)

        banner_layout = QVBoxLayout(welcome_banner)
        banner_layout.setContentsMargins(25, 20, 25, 20)
        banner_layout.setSpacing(10)

        welcome_title = QLabel(
            "به سامانه هوشمند مدیریت انبار خوش آمدید"
        )

        welcome_title.setStyleSheet("""
            color: white;
            font-size: 20px;
            font-weight: bold;
        """)

        welcome_text = QLabel(
            "مدیریت کالاها، کنترل موجودی و تحلیل عملکرد انبار"
        )

        welcome_text.setStyleSheet("""
            color: #D9E9F7;
            font-size: 12px;
        """)

        banner_layout.addWidget(welcome_title)
        banner_layout.addWidget(welcome_text)

        content_layout.addWidget(welcome_banner)

        # -------------------------
        # کارت های آماری
        # -------------------------

        stats_title = QLabel("نمای کلی انبار")
        stats_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #263B53;
        """)

        content_layout.addWidget(stats_title)

        grid = QGridLayout()
        grid.setSpacing(16)

        stats = get_dashboard_stats()

        cards = [
            ("📦", "تعداد کالاها", "product_count", "#3182B8"),
            ("📊", "مجموع موجودی", "total_quantity", "#279B78"),
            ("🧾", "تعداد فاکتورها", "invoice_count", "#8967B3"),
            ("⚠️", "هشدار کمبود کالا", "low_stock_count", "#D78A35"),
        ]

        for index, (icon, name, key, color) in enumerate(cards):

            card = QFrame()
            card.setObjectName("statCard")
            card.setMinimumHeight(135)

            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(18, 15, 18, 15)
            card_layout.setSpacing(9)

            icon_label = QLabel(icon)
            icon_label.setStyleSheet("""
                font-size: 23px;
                background-color: #F0F5FA;
                border-radius: 9px;
                padding: 5px;
            """)
            name_label = QLabel(name)
            name_label.setStyleSheet("""
                color: #718096;
                font-size: 12px;
            """)

            value_label = QLabel(str(stats[key]))
            value_label.setStyleSheet(f"""
                color: {color};
                font-size: 27px;
                font-weight: bold;
            """)

            self.dashboard_values[key] = value_label

            card_layout.addWidget(icon_label)
            card_layout.addWidget(name_label)
            card_layout.addWidget(value_label)

            grid.addWidget(card, index // 2, index % 2)

        content_layout.addLayout(grid)

        # -------------------------
        # نمودار وضعیت موجودی
        # -------------------------

        chart_title = QLabel("وضعیت موجودی کالاها")
        chart_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #263B53;
            padding-top: 5px;
        """)

        content_layout.addWidget(chart_title)

        chart_frame = QFrame()
        chart_frame.setStyleSheet("""
            QFrame {
                background-color: white;
                border: 1px solid #E7ECF2;
                border-radius: 14px;
            }
        """)

        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.setContentsMargins(15, 10, 15, 10)

        self.dashboard_figure = Figure(figsize=(7, 2.5), dpi=100)
        self.dashboard_canvas = FigureCanvasQTAgg(
            self.dashboard_figure
        )
        self.dashboard_canvas.setMinimumHeight(230)

        chart_layout.addWidget(self.dashboard_canvas)
        content_layout.addWidget(chart_frame)

        # -------------------------
        # دسترسی سریع
        # -------------------------

        quick_title = QLabel("دسترسی سریع")
        quick_title.setStyleSheet("""
            font-size: 17px;
            font-weight: bold;
            color: #263B53;
        """)

        content_layout.addWidget(quick_title)

        quick_layout = QHBoxLayout()
        quick_layout.setSpacing(12)

        quick_actions = [
            ("➕  مدیریت کالاها", self.open_products_page, "#3182B8"),
            ("📦  ثبت ورود و خروج کالا", self.open_stock_menu, "#279B78"),
            ("🧾  ثبت فروش", self.open_sales_page, "#8967B3"),
        ]

        for text, callback, color in quick_actions:

            quick_button = QPushButton(text)
            quick_button.setMinimumHeight(58)

            quick_button.setStyleSheet(f"""
                QPushButton {{
                    background-color: white;
                    color: {color};
                    border: 1px solid #E2E9F0;
                    border-radius: 10px;
                    font-size: 12px;
                    font-weight: bold;
                    padding: 10px;
                }}

                QPushButton:hover {{
                    background-color: #EDF4FA;
                    border: 1px solid {color};
                }}
            """)

            quick_button.clicked.connect(callback)
            quick_layout.addWidget(quick_button)

        content_layout.addLayout(quick_layout)

        content_layout.addStretch()

        # -------------------------
        # پایین صفحه
        # -------------------------

        footer = QLabel(
            "سامانه هوشمند مدیریت و تحلیل انبار  |  نسخه 1.0"
        )

        footer.setAlignment(Qt.AlignCenter)
        footer.setStyleSheet("""
            color: #91A0AF;
            font-size: 10px;
            padding-top: 8px;
        """)

        content_layout.addWidget(footer)

        # -------------------------
        # اسکرول بخش اصلی
        # -------------------------

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)

        main_layout.addWidget(sidebar)
        main_layout.addWidget(scroll)

        self.setCentralWidget(central)

        # رسم نمودار در شروع برنامه
        self.refresh_inventory_chart()
        # =====================================
    # به روزرسانی نمودار وضعیت موجودی
    # =====================================

    def refresh_inventory_chart(self):

        data = get_inventory_status()

        self.dashboard_figure.clear()

        ax = self.dashboard_figure.add_subplot(111)

        labels = [
            fa("ناموجود"),
            fa("کم موجودی"),
            fa("موجودی مناسب")
        ]

        values = [
            data["out_of_stock"],
            data["low_stock"],
            data["normal_stock"]
        ]

        colors = ["#D9534F", "#E6A23C", "#279B78"]

        if sum(values) == 0:
            ax.text(
                0.5, 0.5,
                fa("هنوز کالایی ثبت نشده است"),
                ha="center",
                va="center",
                fontsize=13
            )
        else:
            ax.pie(
                values,
                labels=labels,
                colors=colors,
                autopct="%1.1f%%",
                startangle=90,
                wedgeprops={
                    "edgecolor": "white",
                    "linewidth": 2
                },
                textprops={
                    "fontsize": 10
                 }
            )

            ax.set_title(
                fa("سهم وضعیت موجودی کالاها"),
                fontsize=13,
                pad=15
            )

            ax.axis("equal")

        self.dashboard_figure.tight_layout()
        self.dashboard_canvas.draw()

    # -------------------------
    # مدیریت کالاها
    # -------------------------

    def open_products_page(self):
        self.products_page = ProductsPage()
        self.products_page.setWindowTitle("مدیریت کالاها")
        self.products_page.resize(900, 650)
        self.products_page.show()

    # -------------------------
    # انتخاب ورود یا خروج کالا
    # -------------------------

    def open_stock_menu(self):
        self.stock_menu_window = StockMenuDialog(self)
        self.stock_menu_window.show()

    # -------------------------
    # تاریخچه ورود و خروج
    # -------------------------

    def open_stock_history(self):
        self.history_window = StockHistoryPage()
        self.history_window.show()

    # -------------------------
    # فروش و فاکتور
    # -------------------------

    def open_sales_page(self):
        self.sales_window = SalesPage()

        self.sales_window.dashboard_updated.connect(
            self.refresh_dashboard
        )

        self.sales_window.show()

    # -------------------------
    # به روزرسانی آمار داشبورد
    # -------------------------

    def refresh_dashboard(self):

        stats = get_dashboard_stats()

        for key, label in self.dashboard_values.items():
            label.setText(str(stats[key]))

        self.refresh_inventory_chart()

    # -------------------------
    # گزارش فروش
    # -------------------------

    def open_sales_reports(self):
        self.sales_reports_window = SalesReportsPage()
        self.sales_reports_window.show()

    # -------------------------
    # تحلیل هوشمند
    # -------------------------

    def open_smart_analysis(self):
        self.smart_analysis_window = SmartAnalysisPage()
        self.smart_analysis_window.show()

    # -------------------------
    # گزارش های انبار
    # -------------------------

    def open_inventory_reports(self):
        self.inventory_reports_window = InventoryReportsPage()
        self.inventory_reports_window.show()


# =====================================
# اجرای برنامه
# =====================================

app = QApplication(sys.argv)

window = MainWindow()
window.show()

sys.exit(app.exec_())
