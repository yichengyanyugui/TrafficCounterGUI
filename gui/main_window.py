from PySide6.QtWidgets import (
    QMainWindow, QPushButton, QVBoxLayout, QHBoxLayout,
    QWidget, QLabel, QFileDialog, QGroupBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap, QImage
import cv2
import numpy as np
from utils.video_thread import VideoProcessingThread

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("车流量统计系统")
        self.setGeometry(100, 100, 1000, 700)
        self.thread = VideoProcessingThread()
        self.thread.frame_ready.connect(self.update_frame)
        self.thread.count_update.connect(self.update_count)
        # self.thread.no_signal.connect(self.show_no_signal)
        self.init_ui()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)

        # 控制按钮
        btn_layout = QHBoxLayout()
        self.btn_select = QPushButton("选择视频")
        self.btn_start = QPushButton("开始")
        self.btn_stop = QPushButton("停止")
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(False)

        btn_layout.addWidget(self.btn_select)
        btn_layout.addWidget(self.btn_start)
        btn_layout.addWidget(self.btn_stop)
        btn_layout.addStretch()

        self.btn_select.clicked.connect(self.select_video)
        self.btn_start.clicked.connect(self.start)
        self.btn_stop.clicked.connect(self.stop)

        # 视频标签
        self.video_label = QLabel("请先选择视频")
        self.video_label.setAlignment(Qt.AlignCenter)
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("background: #f0f0f0; border: 2px dashed #aaa;")

        # 计数
        count_box = QGroupBox("车流量统计")
        count_layout = QHBoxLayout()
        self.lbl_enter = QLabel("进入: 0")
        self.lbl_exit = QLabel("离开: 0")
        self.lbl_total = QLabel("总计: 0")
        for lbl in [self.lbl_enter, self.lbl_exit, self.lbl_total]:
            lbl.setStyleSheet("font-size: 16px; font-weight: bold;")
        count_layout.addWidget(self.lbl_enter)
        count_layout.addWidget(self.lbl_exit)
        count_layout.addWidget(self.lbl_total)
        count_box.setLayout(count_layout)

        layout.addLayout(btn_layout)
        layout.addWidget(self.video_label, 1)
        layout.addWidget(count_box)

    def show_no_signal(self):
        self.video_label.setText("无信号\n（模拟实时流）")
        self.video_label.setPixmap(QPixmap())

    def select_video(self):
        path, _ = QFileDialog.getOpenFileName(self, "选择视频", "../../res/", "视频 (*.mp4 *.avi)")
        if path:
            self.video_path = path
            self.btn_start.setEnabled(True)
            self.video_label.setText(f"已选择：{__import__('os').path.basename(path)}")

    def start(self):
        self.thread.set_video(self.video_path)
        self.thread.start()
        self.btn_start.setEnabled(False)
        self.btn_stop.setEnabled(True)

    def stop(self):
        self.thread.stop()
        self.btn_start.setEnabled(True)
        self.btn_stop.setEnabled(False)

    def update_frame(self, cv_img):
        h, w, ch = cv_img.shape
        qt_img = QImage(cv_img.data, w, h, ch * w, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_img).scaled(
            self.video_label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation
        )
        self.video_label.setPixmap(pixmap)

    def update_count(self, enter, exit_):
        total = enter + exit_
        self.lbl_enter.setText(f"进入: <font color=green>{enter}</font>")
        self.lbl_exit.setText(f"离开: <font color=red>{exit_}</font>")
        self.lbl_total.setText(f"总计: <font color=blue>{total}</font>")

    def closeEvent(self, event):
        self.thread.stop()
        event.accept()