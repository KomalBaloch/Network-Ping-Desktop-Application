from PyQt6.QtWidgets import QMainWindow, QTabWidget
from .scheduler_tab import SchedulerTab
from .reports_tab import ReportTab
from PyQt6.QtGui import QIcon
import sys,os


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Network Ping Utility")
        # In main_window.py
        self.setWindowTitle("Network Ping Utility")
        # Determine base directory
        if getattr(sys, 'frozen', False):
    # Running in a PyInstaller bundle
           BASE_DIR = sys._MEIPASS
        else:
            BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Build icon path
        icon_path = os.path.join(BASE_DIR, "resources", "icons", "ssgcl.png")

# Set window icon
        self.setWindowIcon(QIcon(icon_path))
        self.resize(1200, 700)  # Width x Height (larger window)


        tabs = QTabWidget()
        tabs.addTab(SchedulerTab(), "Scheduler")
        tabs.addTab(ReportTab(), "Reports")

        self.setCentralWidget(tabs)