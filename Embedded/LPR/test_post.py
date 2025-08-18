import requests

url = "http://i13a207.p.ssafy.io:5000/upload"
data = {"message": "Hello from Raspberry Pi"}
res = requests.post(url, json=data)
print(res.text)

