from ultralytics import YOLO
from collections import defaultdict

class TrafficDetector:
    def __init__(self, model_path="./model/yolov8n.pt", line_start=(600, 300), line_end=(1300, 300)):
        self.model = YOLO(model_path)
        self.line_start = line_start
        self.line_end = line_end
        self.track_history = defaultdict(lambda: [])
        self.enter_count = 0
        self.exit_count = 0
        self.crossed_ids = set()
        self.vehicle_classes = [2, 3, 5, 7]  # car, motorcycle, bus, truck

    def is_crossing_line(self, track):
        if len(track) < 2: return False
        p1, p2 = track[-2], track[-1]
        x1, y1 = self.line_start
        x2, y2 = self.line_end

        def cross(o, a, b):
            return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

        d1 = cross(p1, p2, (x1, y1))
        d2 = cross(p1, p2, (x2, y2))
        if d1 * d2 >= 0: return False

        denom = (p2[0] - p1[0]) * (y2 - y1) - (p2[1] - p1[1]) * (x2 - x1)
        if abs(denom) < 1e-6: return False
        t = ((x1 - p1[0]) * (y2 - y1) - (y1 - p1[1]) * (x2 - x1)) / denom
        if 0 <= t <= 1:
            ix = p1[0] + t * (p2[0] - p1[0])
            iy = p1[1] + t * (p2[1] - p1[1])
            if min(x1, x2) <= ix <= max(x1, x2) and min(y1, y2) <= iy <= max(y1, y2):
                return "enter" if p1[1] < p2[1] else "exit"
        return False

    def process_frame(self, frame):
        results = self.model.track(frame, persist=True, classes=self.vehicle_classes, verbose=False)
        annotated = results[0].plot()

        # 画检测线
        import cv2
        cv2.line(annotated, self.line_start, self.line_end, (0, 255, 0), 2)
        cv2.putText(annotated, "TRAFFIC LINE", (self.line_start[0], self.line_start[1] - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        if results[0].boxes.id is not None:
            boxes = results[0].boxes.xyxy.cpu().numpy()
            ids = results[0].boxes.id.cpu().numpy().astype(int)
            for box, tid in zip(boxes, ids):
                x1, y1, x2, y2 = map(int, box)
                cx, cy = (x1 + x2) // 2, (y1 + y2) // 2
                self.track_history[tid].append((cx, cy))
                if len(self.track_history[tid]) > 30:
                    self.track_history[tid].pop(0)

                direction = self.is_crossing_line(self.track_history[tid])
                if direction and tid not in self.crossed_ids:
                    self.crossed_ids.add(tid)
                    if direction == "enter": self.enter_count += 1
                    elif direction == "exit": self.exit_count += 1

                # 画轨迹
                # track = self.track_history[tid]
                # for i in range(1, len(track)):
                #     cv2.line(annotated, track[i-1], track[i], (0, 255, 255), 2)

        return annotated, self.enter_count, self.exit_count