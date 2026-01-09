# gui/realtime_with_chart.py
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QGroupBox, QFrame, QPushButton
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage
import cv2
import numpy as np
from utils.video_thread import VideoProcessingThread
from utils.chart_widget import TrafficChartWidget
from core.traffic_counter import TrafficFlowRecorder

class RealtimeWithChartPage(QWidget):
    def __init__(self):
        super().__init__()
        self.thread = VideoProcessingThread()
        self.recorder = TrafficFlowRecorder(interval=5)
        self.chart = TrafficChartWidget()

        self.thread.frame_ready.connect(self.display_frame)
        self.thread.count_update.connect(self.update_counter)
        self.thread.no_signal.connect(self.show_no_signal)

        self.init_ui()
        self.thread.start()

    def init_ui(self):
        main_layout = QHBoxLayout(self)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(15, 15, 15, 15)

        # === 左侧：视频 + 计数 ===
        left_widget = QVBoxLayout()
        left_widget.setSpacing(15)

        # 视频区域
        self.video_frame = QFrame()
        self.video_frame.setMinimumSize(720, 500)
        self.video_frame.setStyleSheet("background: #1e1e1e; border: 3px solid #34495e; border-radius: 12px;")
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("color: white; font-size: 24px;")
        self.show_no_signal()

        video_layout = QVBoxLayout(self.video_frame)
        video_layout.addWidget(self.video_label)
        left_widget.addWidget(self.video_frame, 1)

        # 实时计数
        count_group = QGroupBox("实时统计")
        count_group.setStyleSheet("font-weight: bold; font-size: 16px; border: 2px solid #3498db; border-radius: 8px;")
        count_layout = QHBoxLayout()
        self.lbl_enter = self._create_count_label("总计", "#27ae60")
        count_layout.addWidget(self.lbl_enter)
        count_group.setLayout(count_layout)
        left_widget.addWidget(count_group)

        # === 右侧：曲线图 ===
        right_widget = QVBoxLayout()
        right_widget.addWidget(self.chart)

        # === 组装 ===
        main_layout.addLayout(left_widget, 2)
        main_layout.addLayout(right_widget, 1)

    def _create_count_label(self, text, color):
        """创建计数标签"""
        label = QLabel(f"{text}: <font color='{color}'>0</font>")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            background: rgba(0,0,0,0.1);
            padding: 12px;
            border-radius: 8px;
            min-width: 120px;
        """)
        return label

    def fearful_count_label(self, text, color):
        label = QLabel(f"{text}: <font color='{color}'>0</font>")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(f"font-size: 20px; font-weight: bold; background: rgba(0,0,0,0.1); padding: 12px; border-radius: 8px;")
        return label

    def display_frame(self, cv_img):
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg).scaled(
            self.video_frame.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.video_label.setPixmap(pixmap)

    def show_no_signal(self):
        self.video_label.setPixmap(QPixmap())
        self.video_label.setText("无信号\n等待视频流...")

    def update_counter(self, enter, exit_):
        self.lbl_enter.setText(f"进入: <font color='#27ae60'>{enter}</font>")

        # 每10秒记录一次
        self.recorder.update(enter)
        times, e_hist = self.recorder.get_data()
        self.chart.update_chart(times, e_hist)