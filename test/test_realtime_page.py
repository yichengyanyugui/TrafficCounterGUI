# main.py
import sys
import os
# sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication, QMainWindow
from gui.realtime_page import RealtimeDetectionPage

class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("车流量实时检测系统")
        self.setGeometry(100, 100, 1100, 750)
        self.page = RealtimeDetectionPage()
        self.page.closed.connect(self.close)
        self.setCentralWidget(self.page)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # 现代风格
    window = MainApp()
    window.show()
    sys.exit(app.exec())