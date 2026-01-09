# utils/chart_widget.py
from PySide6.QtWidgets import QWidget, QVBoxLayout
from pyqtgraph import PlotWidget, mkPen
import numpy as np

class TrafficChartWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumWidth(400)
        layout = QVBoxLayout(self)

        self.plot = PlotWidget()
        self.plot.setBackground('#1e1e1e')
        self.plot.showGrid(x=True, y=True, alpha=0.3)
        self.plot.setLabel('left', '车流量 (辆)')
        self.plot.setLabel('bottom', '时间段 (每10秒)')
        self.plot.setTitle("车流量统计曲线", color='white', size='14pt')

        self.enter_curve = self.plot.plot(pen=mkPen('#27ae60', width=3), name="进入")

        self.plot.addLegend()
        layout.addWidget(self.plot)

    def update_chart(self, times, enter):
        self.enter_curve.setData(times, enter)

        if times:
            self.plot.setXRange(1, max(times) + 1)
            max_y = max(enter or [0]) + 1
            self.plot.setYRange(0, max_y)