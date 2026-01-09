from ultralytics import YOLO
import cv2

# 1. 加载模型
model = YOLO("../model/yolov8n.pt")  # 可换 yolov8s.pt/yolov8m.pt 等

# 2. 读取图片
img_path = "video.jpg"  # 替换为你的图片路径
img = cv2.imread(img_path)

# 3. YOLO 推理
results = model(img)

# 4. 绘制识别结果
annotated_img = results[0].plot()

# 5. 保存
cv2.imwrite("image_detection.jpg", annotated_img)

# 如需显示（可选）
cv2.imshow("YOLOv8 detection", annotated_img)
cv2.waitKey(0)
cv2.destroyAllWindows()
