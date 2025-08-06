"""
스마트 주차장 시스템 테스트 스크립트
서버 API 테스트 및 시나리오 시뮬레이션
"""

import requests
import json
import time
from typing import Dict

# 서버 설정
SERVER_URL = "http://localhost:5000"

class ParkingSystemTester:
    def __init__(self, base_url: str = SERVER_URL):
        self.base_url = base_url
        self.session = requests.Session()
    
    def test_status(self) -> Dict:
        """주차장 상태 조회 테스트"""
        try:
            response = self.session.get(f"{self.base_url}/api/status")
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def test_entry(self, license_plate: str) -> Dict:
        """입차 테스트"""
        try:
            data = {"license_plate": license_plate}
            response = self.session.post(
                f"{self.base_url}/api/entry",
                json=data,
                headers={"Content-Type": "application/json"}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def test_exit_by_plate(self, license_plate: str) -> Dict:
        """번호판으로 출차 테스트"""
        try:
            data = {"license_plate": license_plate}
            response = self.session.post(
                f"{self.base_url}/api/exit",
                json=data,
                headers={"Content-Type": "application/json"}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def test_exit_by_position(self, position: list) -> Dict:
        """위치로 출차 테스트"""
        try:
            data = {"position": position}
            response = self.session.post(
                f"{self.base_url}/api/exit",
                json=data,
                headers={"Content-Type": "application/json"}
            )
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def test_reset(self) -> Dict:
        """주차장 초기화 테스트"""
        try:
            response = self.session.post(f"{self.base_url}/api/reset")
            return response.json()
        except Exception as e:
            return {"error": str(e)}

def print_result(title: str, result: Dict):
    """결과 출력"""
    print(f"\n{'='*50}")
    print(f"🧪 {title}")
    print('='*50)
    print(json.dumps(result, ensure_ascii=False, indent=2))

def run_test_scenario():
    """테스트 시나리오 실행"""
    tester = ParkingSystemTester()
    
    print("🚗 스마트 주차장 시스템 테스트 시작")
    
    # 1. 초기 상태 확인
    result = tester.test_status()
    print_result("초기 상태 확인", result)
    
    # 2. 시스템 초기화
    result = tester.test_reset()
    print_result("시스템 초기화", result)
    
    # 3. 입차 테스트 (정상 번호판)
    test_vehicles = ["12가3456", "34나7890", "56다1234", "78라5678"]
    
    for vehicle in test_vehicles:
        result = tester.test_entry(vehicle)
        print_result(f"{vehicle} 입차", result)
        time.sleep(1)  # 시뮬레이션 관찰용
    
    # 4. 중간 상태 확인
    result = tester.test_status()
    print_result("입차 후 상태", result)
    
    # 5. 직접 출차 테스트
    result = tester.test_exit_by_plate("78라5678")
    print_result("78라5678 출차 (번호판)", result)
    time.sleep(2)
    
    # 6. 위치로 출차 테스트
    result = tester.test_exit_by_position([2, 3])  # (2,3) 위치
    print_result("(2,3) 위치 출차", result)
    time.sleep(2)
    
    # 7. 복잡한 출차 테스트 (재배치 필요한 상황)
    result = tester.test_exit_by_plate("12가3456")
    print_result("12가3456 출차 (복잡)", result)
    time.sleep(3)
    
    # 8. 최종 상태 확인
    result = tester.test_status()
    print_result("최종 상태", result)
    
    # 9. 에러 테스트
    print("\n" + "="*50)
    print("🚨 에러 상황 테스트")
    print("="*50)
    
    # 잘못된 번호판
    result = tester.test_entry("invalid")
    print_result("잘못된 번호판", result)
    
    # 없는 차량 출차
    result = tester.test_exit_by_plate("00가0000")
    print_result("없는 차량 출차", result)
    
    # 빈 위치 출차
    result = tester.test_exit_by_position([1, 1])
    print_result("빈 위치 출차", result)
    
    print("\n✅ 모든 테스트 완료!")

def run_continuous_test():
    """연속 테스트 (부하 테스트)"""
    tester = ParkingSystemTester()
    
    print("🔄 연속 테스트 시작 (10회)")
    
    for i in range(10):
        plate = f"{10+i}가{1000+i}"
        
        # 입차
        entry_result = tester.test_entry(plate)
        if entry_result.get('success'):
            print(f"✅ {plate} 입차 성공")
            time.sleep(0.5)
            
            # 출차
            exit_result = tester.test_exit_by_plate(plate)
            if exit_result.get('success'):
                print(f"✅ {plate} 출차 성공")
            else:
                print(f"❌ {plate} 출차 실패: {exit_result.get('message')}")
        else:
            print(f"❌ {plate} 입차 실패: {entry_result.get('message')}")
        
        time.sleep(1)
    
    print("✅ 연속 테스트 완료!")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "continuous":
        run_continuous_test()
    else:
        run_test_scenario()