import easyocr
import cv2
import matplotlib.pyplot as plt

reader = easyocr.Reader(["ko", "en"])

img_path = "./plates/plate3.jpg"
img = cv2.imread(img_path)
plt.figure(figsize=(8, 8))
plt.imshow(img[:, :, ::-1])
plt.axis("off")
plt.show()

result = reader.readtext(img_path)
number = result[0][1]
print(number)
