import requests

url = "http://i13a207.p.ssafy.io:8000/parking/detect"

# 차량번호 + 주차면 코드 (spot_code) 함께 전송
data = {
    "car_number": "664가4567", # OCR으로 확인 된 번호판을 문자열로 보내야함
}

res = requests.post(url, json=data)

print("Status Code:", res.status_code)
try:
    print("Response:", res.json())
except:
    print("Raw Response:", res.text)
