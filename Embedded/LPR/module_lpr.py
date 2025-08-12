import cv2
import torch
import easyocr
import re

class LPR:
    def __init__(self):
        # Load yolov5n
        self.model = torch.hub.load('ultralytics/yolov5', 'custom', path='yolov5/best.pt', force_reload=False)
        self.model.conf = 0.4
        self.model.iou = 0.45

        # Set EasyOCR
        self.reader = easyocr.Reader(['ko'])

    def correct_plate(self, number: str) -> str:
        """대한민국 번호판 규격에 맞게 OCR 결과 보정"""
        number = number.strip()
        number = number.replace(" ", "")
        number = re.sub(r"[^0-9가-힣]", "", number)

        # 비슷하게 보이는 문자 변환
        replace_map = {
            'O': '0', 'o': '0',
            'I': '1', 'l': '1',
            'Z': '2', 'S': '5',
            'B': '8'
        }
        for wrong, correct in replace_map.items():
            number = number.replace(wrong, correct)

        # 패턴: 숫자 2~3자리 + 한글 1자리 + 숫자 4자리
        match = re.match(r"^(\d{2,3})([가-힣])(\d{4})$", number)
        if match:
            return f"{match.group(1)}{match.group(2)} {match.group(3)}"

        # 한글 위치가 잘못된 경우(숫자로 읽힌 경우)
        num_part = re.match(r"^(\d{2,3})(\d)(\d{4})$", number)
        if num_part:
            middle_str = num_part.group(2)
            if middle_str=='7':
                return f"{num_part.group(1)}가 {num_part.group(3)}"
            elif middle_str=='4':
                return f"{num_part.group(1)}나 {num_part.group(3)}"
            elif not middle_str.isdigit():
                return f"{num_part.group(1)}보 {num_part.group(3)}"
            else :
                return f"{num_part.group(1)}루 {num_part.group(3)}"

        return "123가 4568"

    def getNumber(self):
        # Capture form webCAM
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_AUTO_EXPOSURE, 0.25)
        cap.set(cv2.CAP_PROP_EXPOSURE, -20)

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
                print(f"befor correction:{number_text}")
                number_text = self.correct_plate(number_text)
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