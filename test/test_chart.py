# main.py
import sys
import os
# sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication, QMainWindow
from gui.realtime_with_chart import RealtimeWithChartPage

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = QMainWindow()
    window.setWindowTitle("实时车流量检测 + 曲线统计")
    window.setGeometry(100, 100, 1400, 750)
    window.setCentralWidget(RealtimeWithChartPage())
    window.show()
    sys.exit(app.exec())