from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QTableWidget, QTableWidgetItem, QFrame
)
from PyQt6.QtGui import QFont
from PyQt6.QtCharts import QChart, QChartView, QPieSeries, QBarSeries, QBarSet, QValueAxis, QBarCategoryAxis
from PyQt6.QtCore import Qt
from app.core.db import Database


class ReportTab(QWidget):
    def __init__(self):
        super().__init__()
        self.db = Database()

        self.setup_ui()
        self.load_dashboard()

    # ---------------------------------------------------
    # UI Setup
    # ---------------------------------------------------
    def setup_ui(self):
        layout = QVBoxLayout()

        # ---- TOP METRICS PANEL ----
        metrics_layout = QHBoxLayout()

        self.lbl_total_ips = self.metric_box("Total IPs", "0")
        self.lbl_total_logs = self.metric_box("Total Logs", "0")

        metrics_layout.addWidget(self.lbl_total_ips)
        metrics_layout.addWidget(self.lbl_total_logs)

        # ---- CHARTS PANEL ----
        charts_layout = QHBoxLayout()

        self.pie_chart_view = QChartView()
        self.bar_chart_view = QChartView()

        charts_layout.addWidget(self.pie_chart_view)
        charts_layout.addWidget(self.bar_chart_view)

        # ---- LOG TABLE ----
        self.table_logs = QTableWidget()
        self.table_logs.setColumnCount(4)
        self.table_logs.setHorizontalHeaderLabels(["IP", "Status", "MS", "Timestamp"])
        self.table_logs.verticalHeader().setVisible(False)

        # Add all to layout
        layout.addLayout(metrics_layout)
        layout.addLayout(charts_layout)
        layout.addWidget(self.table_logs)

        self.setLayout(layout)

    # ---------------------------------------------------
    # Metric Display Box
    # ---------------------------------------------------
    def metric_box(self, title, value):
        box = QFrame()
        box.setStyleSheet("""
            QFrame {
                background: #1B4965;
                border-radius: 10px;
                padding: 15px;
            }
            QLabel {
                color: white;
            }
        """)
        v = QVBoxLayout()

        lbl_title = QLabel(title)
        lbl_title.setFont(QFont("Segoe UI", 11))

        lbl_value = QLabel(value)
        lbl_value.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))

        v.addWidget(lbl_title)
        v.addWidget(lbl_value)

        box.setLayout(v)
        return box

    # ---------------------------------------------------
    # Load Dashboard Data
    # ---------------------------------------------------
    def load_dashboard(self):
        # get counts
        total_ips = self.db.count_ips()
        total_logs = self.db.count_logs()

        self.lbl_total_ips.layout().itemAt(1).widget().setText(str(total_ips))
        self.lbl_total_logs.layout().itemAt(1).widget().setText(str(total_logs))

        # Update charts
        self.load_pie_chart()
        self.load_bar_chart()

        # Update table
        self.load_latest_logs()

    # ---------------------------------------------------
    # Pie Chart - Connected vs Not Connected
    # ---------------------------------------------------
    def load_pie_chart(self):
        connected, not_connected = self.db.count_status()

        series = QPieSeries()
        series.append("Connected", connected)
        series.append("Not Connected", not_connected)

        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Connection Status Distribution")

        self.pie_chart_view.setChart(chart)

    # ---------------------------------------------------
    # Bar Chart - Average Response Time per IP
    # ---------------------------------------------------
    def load_bar_chart(self):
        data = self.db.avg_response_by_ip()

        if not data:
            return

        bar_set = QBarSet("Avg Response (ms)")
        categories = []

        for ip, avg_ms in data:
            categories.append(ip)
            bar_set.append(avg_ms)

        series = QBarSeries()
        series.append(bar_set)

        chart = QChart()
        chart.addSeries(series)
        chart.setTitle("Average Response Time (Last 100 logs)")

        axis_x = QBarCategoryAxis()
        axis_x.append(categories)

        axis_y = QValueAxis()
        axis_y.setRange(0, max(bar_set) + 20)

        chart.addAxis(axis_x, Qt.AlignmentFlag.AlignBottom)
        series.attachAxis(axis_x)

        chart.addAxis(axis_y, Qt.AlignmentFlag.AlignLeft)
        series.attachAxis(axis_y)

        self.bar_chart_view.setChart(chart)

    # ---------------------------------------------------
    # Latest Logs Table
    # ---------------------------------------------------
    def load_latest_logs(self):
        logs = self.db.get_latest_logs()

        self.table_logs.setRowCount(0)

        for row_data in logs:
            row = self.table_logs.rowCount()
            self.table_logs.insertRow(row)

            for col, value in enumerate(row_data):
                self.table_logs.setItem(row, col, QTableWidgetItem(str(value)))

    # Resize columns to fit content
        self.table_logs.resizeColumnsToContents()