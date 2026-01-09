# main.py
import sys
import os


from PySide6.QtWidgets import QApplication, QMainWindow
from gui.realtime_with_chart import RealtimeWithChartPage

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = QMainWindow()
    window.setWindowTitle("车流量统计系统")
    window.setGeometry(100, 100, 1400, 750)
    window.setCentralWidget(RealtimeWithChartPage())
    window.show()
    sys.exit(app.exec())