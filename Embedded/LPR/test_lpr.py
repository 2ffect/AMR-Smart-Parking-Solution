import cv2
import torch
import easyocr

# Load YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'custom', path='yolov5/best.pt', force_reload=False)
model.conf = 0.6
model.iou = 0.45

# EasyOCR reader
reader = easyocr.Reader(['ko', 'en'])

# Load image
img_path = "./plates/plate1.jpg"
frame = cv2.imread(img_path)
if frame is None:
    raise ValueError("이미지를 불러오지 못했습니다.")

# Run YOLOv5
results = model(frame)

# Draw detection and run OCR
for *xyxy, conf, cls in results.xyxy[0]:
    x1, y1, x2, y2 = map(int, xyxy)
    cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)

    plate_img = frame[y1:y2, x1:x2]  # 범위 주의
    gray = cv2.cvtColor(plate_img, cv2.COLOR_BGR2GRAY)
    blur = cv2.GaussianBlur(gray, (3, 3), 0)

    ocr_result = reader.readtext(blur)
    if ocr_result:
        number = ocr_result[0][1]
        print("[OCR 결과] 번호판:", number)
        cv2.putText(frame, number, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX,
                    0.8, (0, 255, 0), 2)

# Show result
cv2.imshow("YOLO + OCR", frame)
cv2.waitKey(0)
cv2.destroyAllWindows()

