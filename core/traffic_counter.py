# core/traffic_counter.py
import time

class TrafficFlowRecorder:
    def __init__(self, interval=10):
        self.interval = interval
        self.enter_per_10s = []        # 每 10 秒的进入车辆数（增量）
        self.timestamps = []           # 1, 2, 3...
        self.last_record_time = time.time()
        self.last_enter_count = 0      # 上一次记录时的进入数

    def update(self, current_enter):
        """传入当前累计进入数"""
        now = time.time()
        if now - self.last_record_time >= self.interval:
            # 计算这 10 秒内的增量
            delta = current_enter - self.last_enter_count
            self.enter_per_10s.append(max(delta, 0))
            self.timestamps.append(len(self.timestamps) + 1)

            # 重置
            self.last_enter_count = current_enter
            self.last_record_time = now

    def get_data(self):
        return self.timestamps, self.enter_per_10s