import requests

url = "http://i13a207.p.ssafy.io:8000/parking/detect"
data = {"car_number": "557가4587"}

res = requests.post(url, json=data)

print("Status Code:", res.status_code)
try:
    print("Response:", res.json())
except:
    print("Raw Response:", res.text)
