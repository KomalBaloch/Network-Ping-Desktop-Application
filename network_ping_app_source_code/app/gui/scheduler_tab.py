from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QSpinBox, QComboBox, QTableWidget,
    QTableWidgetItem, QMessageBox
)
from PyQt6.QtCore import QThread, pyqtSignal, QObject
from PyQt6.QtGui import QIcon

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.core.db import Database
from app.core.ping import ping_ip

import os,sys


# ------------------------
# Worker Thread
# ------------------------
class PingWorker(QObject):
    progress = pyqtSignal(int, str, str, float, object)
    finished = pyqtSignal()

    def __init__(self, ip_list):
        super().__init__()
        self.ip_list = ip_list

    def run(self):
        for ip_id, ip in self.ip_list:
            status, ms, timestamp = ping_ip(ip)
            self.progress.emit(ip_id, ip, status, ms, timestamp)
        self.finished.emit()


# ------------------------
# SchedulerTab GUI
# ------------------------
class SchedulerTab(QWidget):
    def __init__(self):
        super().__init__()

        self.db = Database()
        self.scheduler = BackgroundScheduler()
        self.scheduler.start()
        self.job_id = "ping_job"

        self.thread = None
        self.worker = None
        if getattr(sys, 'frozen', False):
            BASE_DIR = sys._MEIPASS
        else:
            BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

        self.icon_path = os.path.join(BASE_DIR, "resources", "icons")
        # self.icon_path = os.path.join("resources", "icons")
        # print(BASE_DIR)
        # print(self.icon_path)

        self.setup_ui()
        self.apply_styles()

    # ------------------------------------------
    # UI Setup
    # ------------------------------------------
    def setup_ui(self):
        layout = QVBoxLayout()
        header_layout = QHBoxLayout()
        controls_layout = QHBoxLayout()

        # ---------- Header Icon ----------
        header_icon = QLabel()
        header_icon.setPixmap(QIcon(os.path.join(self.icon_path, "clock.png")).pixmap(32, 32))
        header_label = QLabel("<h2 style='color:;'>Scheduler</h2>")
        header_layout.addWidget(header_icon)
        header_layout.addWidget(header_label)
        header_layout.addStretch()

        # ---------- Interval Section ----------
        interval_icon = QLabel()
        interval_icon.setPixmap(QIcon(os.path.join(self.icon_path, "clock.png")).pixmap(20, 20))

        self.interval_spin = QSpinBox()
        self.interval_spin.setMinimum(1)
        self.interval_spin.setMaximum(1440)

        self.interval_unit = QComboBox()
        self.interval_unit.addItems(["Minutes", "Hours", "Days"])

        controls_layout.addWidget(interval_icon)
        controls_layout.addWidget(QLabel("Run every:"))
        controls_layout.addWidget(self.interval_spin)
        controls_layout.addWidget(self.interval_unit)

        # ---------- Buttons with Icons ----------
        self.btn_start = QPushButton("Start")
        self.btn_start.setIcon(QIcon(os.path.join(self.icon_path, "start.png")))

        self.btn_stop = QPushButton("Stop")
        self.btn_stop.setIcon(QIcon(os.path.join(self.icon_path, "stop.png")))

        self.btn_delete = QPushButton("Delete")
        self.btn_delete.setIcon(QIcon(os.path.join(self.icon_path, "delete.png")))

        self.btn_run_now = QPushButton("Run Now")
        self.btn_run_now.setIcon(QIcon(os.path.join(self.icon_path, "run.png")))

        for btn in [self.btn_start, self.btn_stop, self.btn_delete, self.btn_run_now]:
            controls_layout.addWidget(btn)

        # ---------- Table ----------
        self.table_ips = QTableWidget()
        self.table_ips.setColumnCount(5) 
        self.table_ips.setHorizontalHeaderLabels(["IP ID", "IP Address", "Status", "Response (ms)", "Timestamp"])
        self.table_ips.verticalHeader().setVisible(False)
        self.table_ips.setStyleSheet("background:white;")

        # Combine layouts
        layout.addLayout(header_layout)
        layout.addLayout(controls_layout)
        layout.addWidget(self.table_ips)

        self.setLayout(layout)

        # Button connections
        self.btn_run_now.clicked.connect(self.run_once_manual)
        self.btn_start.clicked.connect(self.start_scheduler)
        self.btn_stop.clicked.connect(self.stop_scheduler)
        self.btn_delete.clicked.connect(self.delete_job)

    # ------------------------------------------
    # Styling
    # ------------------------------------------
    def apply_styles(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #F5F7FA;
                font-size: 14px;
                font-family: Segoe UI;
            }

            QPushButton {
                padding: 6px 12px;
                border-radius: 6px;
                background-color: #1B4965;
                color: white;
                font-weight: bold;
            }

            QPushButton:hover {
                background-color: #023E8A;
            }

            QPushButton:disabled {
                background-color: #9CA3AF;
            }

            QTableWidget {
                border: 1px solid #D0D5DD;
            }

            QHeaderView::section {
                padding: 2px;
                background: #1B4965;
                color: white;
                font-weight: bold;
            }
        """)

    # ------------------------------------------
    # Fetch IPs
    # ------------------------------------------
    def fetch_ips(self):
        try:
            return self.db.get_all_ips()
        except Exception as e:
            QMessageBox.critical(self, "DB Error", str(e))
            return []

    # ------------------------------------------
    # Run Once (Manual)
    # ------------------------------------------
    def run_once_manual(self):
        ip_list = self.fetch_ips()
        if not ip_list:
            return

        self.table_ips.setRowCount(0)
        self.start_ping_thread(ip_list)

    # ------------------------------------------
    # Scheduled Run
    # ------------------------------------------
    def run_once_scheduled(self):
        ip_list = self.fetch_ips()
        if not ip_list:
            return

        self.start_ping_thread(ip_list, clear=False)

    # ------------------------------------------
    # Start Worker Thread
    # ------------------------------------------
    def start_ping_thread(self, ip_list, clear=True):
        if clear:
            self.table_ips.setRowCount(0)

        self.thread = QThread()
        self.worker = PingWorker(ip_list)
        self.worker.moveToThread(self.thread)

        self.worker.progress.connect(self.update_table)
        self.worker.finished.connect(self.thread.quit)

        self.thread.started.connect(self.worker.run)
        self.thread.start()

    # ------------------------------------------
    # Scheduler Controls
    # ------------------------------------------
    def start_scheduler(self):
        if self.scheduler.get_job(self.job_id):
            QMessageBox.information(self, "Info", "Scheduler already running.")
            return

        interval = self.interval_spin.value()
        unit = self.interval_unit.currentText()

        if unit == "Minutes":
            trigger = IntervalTrigger(minutes=interval)
        elif unit == "Hours":
            trigger = IntervalTrigger(hours=interval)
        else:
            trigger = IntervalTrigger(days=interval)

        self.scheduler.add_job(self.run_once_scheduled, trigger, id=self.job_id)
        QMessageBox.information(self, "Success", "Scheduler started.")

    def stop_scheduler(self):
        job = self.scheduler.get_job(self.job_id)
        if job:
            job.pause()
            QMessageBox.information(self, "Info", "Scheduler paused.")
        else:
            QMessageBox.warning(self, "Warning", "No active scheduler.")

    def delete_job(self):
        job = self.scheduler.get_job(self.job_id)
        if job:
            job.remove()
            QMessageBox.information(self, "Info", "Scheduler deleted.")
        else:
            QMessageBox.warning(self, "Warning", "No scheduler job found.")

    # ------------------------------------------
    # Table Update
    # ------------------------------------------
    def update_table(self, ip_id, ip, status, ms, timestamp):
        row = self.table_ips.rowCount()
        self.table_ips.insertRow(row)

        self.table_ips.setItem(row, 0, QTableWidgetItem(str(ip_id)))
        self.table_ips.setItem(row, 1, QTableWidgetItem(ip))
        self.table_ips.setItem(row, 2, QTableWidgetItem(status))
        self.table_ips.setItem(row, 3, QTableWidgetItem(str(ms)))
        self.table_ips.setItem(row, 4, QTableWidgetItem(timestamp.strftime("%Y-%m-%d %H:%M:%S")))  # format for display only

         # Save to database logs
        self.db.insert_log(ip_id, status, ms, timestamp)
      
      # Resize columns to fit content
        self.table_ips.resizeColumnsToContents()