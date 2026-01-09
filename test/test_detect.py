import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict
import time

# ====================== 配置参数 ======================
MODEL_PATH = "../model/yolov8n.pt"  # YOLOv8 模型（nano版，速度快）
# VIDEO_SOURCE = "../res/video1.mp4"  # 0=摄像头，"video.mp4"=视频文件
# VIDEO_SOURCE = "../res/w-q.wmv"
# VIDEO_SOURCE = "../res/n-x.wmv"
VIDEO_SOURCE = "../res/n-y.wmv"
# VIDEO_SOURCE = "../res/n-q.wmv"
# VIDEO_SOURCE = "udp://127.0.0.1:8554"
LINE_START = (400, 600)          # 检测线起点 (x1, y1)
LINE_END = (700,600)            # 检测线终点 (x2, y1)
LINE_COLOR = (0, 255, 0)          # 绿线
LINE_THICKNESS = 2
desired_width  = 1280
desired_height = 720

# 车辆类别（COCO 数据集中车辆相关 ID）
VEHICLE_CLASSES = [2, 3, 5, 7]  # car, motorcycle, bus, truck
# =====================================================

class TrafficCounter:
    def __init__(self):
        self.nominal_fps = None
        self.model = YOLO(MODEL_PATH)
        self.track_history = defaultdict(lambda: [])
        self.enter_count = 0
        self.exit_count = 0
        self.crossed_ids = set()

    def is_crossing_line(self, track, line_start, line_end):
        """判断轨迹是否从上到下穿过检测线"""
        if len(track) < 2:
            return False
        # 取最后两个点
        p1 = track[-2]
        p2 = track[-1]
        x1, y1 = line_start
        x2, y2 = line_end

        # 计算点到直线的相对位置（使用叉积判断方向）
        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        d1 = cross(p1, p2, (x1, y1))
        d2 = cross(p1, p2, (x2, y2))
        if d1 * d2 >= 0:
            return False  # 同侧

        # 判断是否真的穿过线段（参数方程）
        def on_segment(p, q, r):
            if (min(p[0], q[0]) <= r[0] <= max(p[0], q[0]) and
                min(p[1], q[1]) <= r[1] <= max(p[1], q[1])):
                return True
            return False

        # 求交点
        denom = (p2[0] - p1[0]) * (y2 - y1) - (p2[1] - p1[1]) * (x2 - x1)
        if abs(denom) < 1e-6:
            return False
        t = ((x1 - p1[0]) * (y2 - y1) - (y1 - p1[1]) * (x2 - x1)) / denom
        if 0 <= t <= 1:
            intersect = (p1[0] + t * (p2[0] - p1[0]), p1[1] + t * (p2[1] - p1[1]))
            if on_segment(line_start, line_end, intersect):
                # 判断方向：从上到下为进入（假设线水平，y增大向下）
                if p1[1] < p2[1]:  # 从上往下
                    return "enter"
                else:
                    return "exit"
        return False

    def run(self):
        cap = cv2.VideoCapture(VIDEO_SOURCE)
        if not cap.isOpened():
            print("无法打开视频源！")
            return
        # 获取标称帧率 (用于参考)
        self.nominal_fps = cap.get(cv2.CAP_PROP_FPS)
        print(f"视频标称帧率 (Nominal FPS): {self.nominal_fps:.2f}")

        frame_count = 0

        # ⭐ 开始计时
        start_time = time.time()

        while True:
            ret, frame = cap.read()
            if not ret:
                print("视频结束或无法读取帧")
                break
            frame_count += 1
            frame = cv2.resize(frame, (desired_width, desired_height))
            # YOLO 检测 + 追踪
            results = self.model.track(frame, persist=True, classes=VEHICLE_CLASSES, verbose=False)
            annotated_frame = results[0].plot()

            # 绘制检测线
            cv2.line(annotated_frame, LINE_START, LINE_END, LINE_COLOR, LINE_THICKNESS)
            cv2.putText(annotated_frame, "TRAFFIC LINE", (LINE_START[0], LINE_START[1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, LINE_COLOR, 2)

            # 处理追踪结果
            if results[0].boxes.id is not None:
                boxes = results[0].boxes.xyxy.cpu().numpy()
                track_ids = results[0].boxes.id.cpu().numpy().astype(int)

                for box, track_id in zip(boxes, track_ids):
                    x1, y1, x2, y2 = map(int, box)
                    cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                    self.track_history[track_id].append((cx, cy))

                    # 保持轨迹长度
                    if len(self.track_history[track_id]) > 30:
                        self.track_history[track_id].pop(0)

                    # 检测是否穿过线
                    direction = self.is_crossing_line(self.track_history[track_id], LINE_START, LINE_END)
                    if direction and track_id not in self.crossed_ids:
                        self.crossed_ids.add(track_id)
                        if direction == "enter":
                            self.enter_count += 1
                        elif direction == "exit":
                            self.exit_count += 1

                    # 绘制轨迹
                    track = self.track_history[track_id]
                    for i in range(1, len(track)):
                        cv2.line(annotated_frame, track[i-1], track[i], (0, 255, 255), 2)

            # 显示统计信息
            cv2.putText(annotated_frame, f"Enter: {self.enter_count}", (10, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(annotated_frame, f"Exit: {self.exit_count}", (10, 70),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            cv2.putText(annotated_frame, f"Total: {self.enter_count + self.exit_count}", (10, 110),
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

            # 实时计算当前 FPS 并显示 (可选，会引入额外开销)
            current_time = time.time()
            elapsed_time = current_time - start_time
            if elapsed_time > 0:
                actual_fps = frame_count / elapsed_time
                cv2.putText(annotated_frame, f"Actual FPS: {actual_fps:.2f}", (900, 30),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 0, 255), 2)
            # 显示画面
            cv2.imshow("Traffic Flow Counter", annotated_frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        cap.release()
        cv2.destroyAllWindows()

        # 最终统计
        print("\n" + "="*40)
        print("车流量统计结果")
        print("="*40)
        print(f"进入车辆数: {self.enter_count}")
        print(f"离开车辆数: {self.exit_count}")
        print(f"总车辆数  : {self.enter_count + self.exit_count}")
        print("="*40)

# ====================== 启动 ======================
if __name__ == "__main__":
    counter = TrafficCounter()
    counter.run()