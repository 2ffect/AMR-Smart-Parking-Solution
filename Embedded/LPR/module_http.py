import requests

class HTTP:
    def __init__(self):
        self.url = "http://i13a207.p.ssafy.io:5000/upload"
    def post(self, data):
        res  = requests.post(self.url, json=data)    
        print(f"[POST] {res.status_code}: {res.text}");    

