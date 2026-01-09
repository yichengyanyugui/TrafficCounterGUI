# gui/realtime_page.py
import os
import cv2
import numpy as np
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QGroupBox, QFrame
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QPixmap, QImage, QFont
from utils.video_thread import VideoProcessingThread


class RealtimeDetectionPage(QWidget):
    """实时检测页面"""
    closed = Signal()  # 关闭信号

    def __init__(self):
        super().__init__()
        self.thread = VideoProcessingThread()
        self.thread.frame_ready.connect(self.display_frame)
        self.thread.count_update.connect(self.update_counter)
        self.thread.no_signal.connect(self.show_no_signal)
        self.init_ui()
        self.start_stream()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)

        # === 标题 ===
        title = QLabel("实时车流量检测系统")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50; margin: 10px;")
        layout.addWidget(title)

        # === 视频显示区 ===
        self.video_frame = QFrame()
        self.video_frame.setMinimumSize(800, 500)
        self.video_frame.setStyleSheet("""
            QFrame {
                background: #1e1e1e;
                border: 3px solid #34495e;
                border-radius: 12px;
            }
        """)
        self.video_label = QLabel()
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setStyleSheet("color: white; font-size: 28px; font-weight: bold;")
        self.show_no_signal()

        video_layout = QVBoxLayout(self.video_frame)
        video_layout.addWidget(self.video_label)
        layout.addWidget(self.video_frame, 1)

        # === 计数面板 ===
        counter_group = QGroupBox("实时统计")
        counter_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                font-size: 16px;
                border: 2px solid #3498db;
                border-radius: 8px;
                margin: 10px;
                padding-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px;
            }
        """)
        counter_layout = QHBoxLayout()
        counter_layout.setSpacing(30)

        self.lbl_enter = self._create_counter_label("进入", "#27ae60")
        self.lbl_exit  = self._create_counter_label("离开", "#e74c3c")
        self.lbl_total = self._create_counter_label("总计", "#3498db")

        counter_layout.addWidget(self.lbl_enter)
        counter_layout.addWidget(self.lbl_exit)
        counter_layout.addWidget(self.lbl_total)
        counter_group.setLayout(counter_layout)
        layout.addWidget(counter_group)

        # === 底部控制栏 ===
        bottom_layout = QHBoxLayout()
        bottom_layout.addStretch()

        self.status_light = QLabel("●")
        self.status_light.setStyleSheet("color: #7f8c8d; font-size: 18px;")
        self.status_label = QLabel("等待信号...")
        self.status_label.setStyleSheet("color: #7f8c8d; font-size: 14px;")

        self.btn_refresh = QPushButton("刷新流")
        self.btn_refresh.setStyleSheet(self._button_style())
        self.btn_refresh.clicked.connect(self.restart_stream)

        self.btn_exit = QPushButton("退出")
        self.btn_exit.setStyleSheet(self._button_style("#e74c3c"))
        self.btn_exit.clicked.connect(self.close)

        bottom_layout.addWidget(self.status_light)
        bottom_layout.addWidget(self.status_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.btn_refresh)
        bottom_layout.addWidget(self.btn_exit)

        layout.addLayout(bottom_layout)

    def _create_counter_label(self, text, color):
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

    def _button_style(self, bg="#3498db"):
        return f"""
            QPushButton {{
                background: {bg};
                color: white;
                border: none;
                padding: 10px 20px;
                border-radius: 8px;
                font-weight: bold;
                min-width: 80px;
            }}
            QPushButton:hover {{ background: {self._lighten(bg)}; }}
            QPushButton:pressed {{ background: {self._darken(bg)}; }}
        """

    def _lighten(self, color): return color if color == "#e74c3c" else "#5dade2"
    def _darken(self, color):  return color if color == "#e74c3c" else "#2980b9"

    # === 视频流控制 ===
    def start_stream(self):
        self.thread.start()
        self.status_label.setText("正在连接...")
        self.status_light.setStyleSheet("color: #f39c12;")

    def restart_stream(self):
        self.thread.stop()
        self.show_no_signal()
        self.thread.start()

    # === 画面更新 ===
    def display_frame(self, cv_img):
        rgb = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb.shape
        qimg = QImage(rgb.data, w, h, ch * w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qimg).scaled(
            self.video_frame.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.video_label.setPixmap(pixmap)
        self.status_light.setStyleSheet("color: #27ae60;")
        self.status_label.setText("运行中")

    def show_no_signal(self):
        self.video_label.setPixmap(QPixmap())
        self.video_label.setText("无信号\n\n等待视频流...")

    def update_counter(self, enter, exit_):
        total = enter + exit_
        self.lbl_enter.setText(f"进入: <font color='#27ae60'>{enter}</font>")
        self.lbl_exit.setText(f"离开: <font color='#e74c3c'>{exit_}</font>")
        self.lbl_total.setText(f"总计: <font color='#3498db'>{total}</font>")

    def closeEvent(self, event):
        self.thread.stop()
        self.closed.emit()
        event.accept()