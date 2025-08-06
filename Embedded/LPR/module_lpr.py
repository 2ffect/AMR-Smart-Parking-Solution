import cv2
import torch
import easyocr

class LPR:
    def __init__(self):
        # Load yolov5n
        self.model = torch.hub.load('ultralytics/yolov5', 'custom', path='yolov5/best.pt', force_reload=False)
        self.model.conf = 0.4
        self.model.iou = 0.45

        # Set EasyOCR
        self.reader = easyocr.Reader(['ko'])

    def getNumber(self):
        # Capture form webCAM
        cap = cv2.VideoCapture(0)
        ret, frame = cap.read()
        cap.release()

        if not ret or frame is None:
            return "[ERROR] Capture failed"

        # yolo : get plate range 
        results = self.model(frame)

        final_result="[INFO] No Number Plate"

        for *xyxy, conf, cls in results.xyxy[0]:
            x1, y1, x2, y2 = map(int, xyxy)

            # padding
            margin = 20  # pixel
            x1 = max(0, x1 - margin)
            y1 = max(0, y1 - margin) 
            x2 = min(frame.shape[1], x2 + margin)
            y2 = min(frame.shape[0], y2 + margin)
            
            # crop
            plate_img = frame[y1:y2, x1:x2]

            height, width = plate_img.shape[:2]
            scale_factor = 3  # x3
            new_width = int(width * scale_factor)
            new_height = int(height * scale_factor)
            enlarged_plate = cv2.resize(plate_img, (new_width, new_height), interpolation=cv2.INTER_CUBIC)

            # Preprocessing
            gray = cv2.cvtColor(enlarged_plate, cv2.COLOR_BGR2GRAY)
            blur = cv2.GaussianBlur(gray, (3, 3), 0)
            equalized = cv2.equalizeHist(blur)

            # OCR
            ocr_result = self.reader.readtext(equalized)
            if ocr_result:
                number_text = ocr_result[0][1]
                final_result = number_text
                label = f"{number_text} ({conf:.2f})"
            else:
                label = f"Conf: {conf:.2f}"
            
            # put box and test on frame
            # cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            # cv2.putText(frame,label, (x1, y1 - 10),
            #             cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        
        # Show result
        # print(f"Result: {final_result}")
        # cv2.imshow("Plate Detection", frame)
        # cv2.waitKey(0)
        # cv2.destroyAllWindows()


        return final_result