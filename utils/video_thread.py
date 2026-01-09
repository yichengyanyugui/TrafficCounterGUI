# utils/video_thread.py
from PySide6.QtCore import QThread, Signal
import cv2
import time
from core.detector import TrafficDetector


class VideoProcessingThread(QThread):
    frame_ready = Signal(object)      # np.ndarray
    count_update = Signal(int, int)   # enter, exit
    no_signal = Signal()              # 新增：无信号

    def __init__(self):
        super().__init__()
        self.detector = TrafficDetector()
        self.running = False

    def run(self):
        cap = cv2.VideoCapture(f"udp://127.0.0.1:8554")
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
        self.running = True
        no_frame_count = 0
        max_no_frame = 50  # 连续 50 帧无图像 → 判为无信号

        while self.running and cap.isOpened():
            ret, frame = cap.read()
            if not ret:
                no_frame_count += 1
                if no_frame_count >= max_no_frame:
                    self.no_signal.emit()
                    break
                time.sleep(0.01)
                continue

            # 有帧 → 重置计数
            no_frame_count = 0
            annotated, enter, exit_ = self.detector.process_frame(frame)
            self.frame_ready.emit(annotated)
            self.count_update.emit(enter, exit_)

        cap.release()
        self.streamer.stop()

    def stop(self):
        self.running = False
        self.wait()