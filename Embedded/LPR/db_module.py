import mysql.connector

class DB:
    def __init__(self):
        self.conn = mysql.connector.connect(
            host='localhost',
            port=3306,
            user='testuser',
            password='1234',
            database='smart_parking'
        )
        self.cursor = self.conn.cursor()
    
    def save(self, car_number):
        """차량 번호 저장"""
        query = "INSERT INTO test (carnum) VALUES (%s)"
        self.cursor.execute(query, (car_number,))
        self.conn.commit()
        print(f"Saved: {car_number}")
    
    def close(self):
        self.conn.close()