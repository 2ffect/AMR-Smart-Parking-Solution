# import mysql.connector
import requests

class DB:
    # def __init__(self):
    #     self.conn = mysql.connector.connect(
    #         host='i13a207.p.ssafy.io',   
    #         port=3306,
    #         user='root',                
    #         password='1234',            
    #         database='smart_parking'
    #     )
    #     self.cursor = self.conn.cursor()
    
    def send_car_number(self, car_number):
        """차량 번호를 Flask 서버에 전송하여 입차 요청"""
        API_URL = 'http://i13a207.p.ssafy.io:8000/parking/detect'

        try:
            response = requests.post(API_URL, json= {"car_number": car_number, "plan_key":"entry_line1", })
            print(f"[HTTP {response.status_code}] {response.json()}")
        except Exception as e:
            print(f"[ERROR] API 요청 실패: {e}")
    
    # def close(self):
    #     self.conn.close()