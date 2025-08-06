"""
하드웨어 통신 클라이언트
리프트 제어 시스템과 웹소켓/JSON 통신
"""

import json
import logging
import threading
import time
import websocket
from typing import Dict, List, Optional, Callable
from datetime import datetime

logger = logging.getLogger(__name__)

class HardwareClient:
    def __init__(self, hardware_url: str = "ws://localhost:8765"):
        self.hardware_url = hardware_url
        self.ws = None
        self.connected = False
        self.reconnect_attempts = 0
        self.max_reconnect_attempts = 5
        self.reconnect_delay = 5  # 초
        
        # 콜백 함수들
        self.on_connected_callback = None
        self.on_disconnected_callback = None
        self.on_message_callback = None
        
    def connect(self):
        """하드웨어에 연결"""
        try:
            self.ws = websocket.WebSocketApp(
                self.hardware_url,
                on_open=self._on_open,
                on_message=self._on_message,
                on_error=self._on_error,
                on_close=self._on_close
            )
            
            # 백그라운드에서 연결 시작
            wst = threading.Thread(target=self.ws.run_forever)
            wst.daemon = True
            wst.start()
            
            return True
            
        except Exception as e:
            logger.error(f"하드웨어 연결 실패: {e}")
            return False
    
    def disconnect(self):
        """연결 해제"""
        if self.ws:
            self.ws.close()
            self.connected = False
    
    def send_command(self, command_type: str, data: Dict) -> bool:
        """하드웨어에 명령 전송"""
        if not self.connected:
            logger.warning("하드웨어가 연결되지 않음")
            return False
        
        try:
            message = {
                "timestamp": datetime.now().isoformat(),
                "command": command_type,
                "data": data
            }
            
            self.ws.send(json.dumps(message, ensure_ascii=False))
            logger.info(f"하드웨어 명령 전송: {command_type}")
            return True
            
        except Exception as e:
            logger.error(f"명령 전송 실패: {e}")
            return False
    
    def send_vehicle_entry_command(self, vehicle_id: str, path: List[tuple], 
                                 target_position: tuple) -> bool:
        """차량 입차 명령"""
        data = {
            "vehicle_id": vehicle_id,
            "action": "entry",
            "path": path,
            "target_position": target_position,
            "total_moves": len(path) - 1
        }
        return self.send_command("VEHICLE_ENTRY", data)
    
    def send_vehicle_exit_command(self, vehicle_id: str, steps: List[Dict]) -> bool:
        """차량 출차 명령"""
        data = {
            "vehicle_id": vehicle_id,
            "action": "exit",
            "steps": steps,
            "total_moves": sum(len(step.get('path', [])) - 1 for step in steps)
        }
        return self.send_command("VEHICLE_EXIT", data)
    
    def send_emergency_stop(self) -> bool:
        """비상 정지 명령"""
        return self.send_command("EMERGENCY_STOP", {})
    
    def send_reset_command(self) -> bool:
        """시스템 리셋 명령"""
        return self.send_command("SYSTEM_RESET", {})
    
    # ========== 웹소켓 이벤트 핸들러 ==========
    
    def _on_open(self, ws):
        """연결 성공"""
        self.connected = True
        self.reconnect_attempts = 0
        logger.info("하드웨어 연결 성공")
        
        if self.on_connected_callback:
            self.on_connected_callback()
    
    def _on_message(self, ws, message):
        """메시지 수신"""
        try:
            data = json.loads(message)
            logger.info(f"하드웨어 메시지 수신: {data}")
            
            if self.on_message_callback:
                self.on_message_callback(data)
                
        except Exception as e:
            logger.error(f"메시지 처리 오류: {e}")
    
    def _on_error(self, ws, error):
        """에러 발생"""
        logger.error(f"하드웨어 통신 에러: {error}")
    
    def _on_close(self, ws, close_status_code, close_msg):
        """연결 해제"""
        self.connected = False
        logger.warning("하드웨어 연결 해제")
        
        if self.on_disconnected_callback:
            self.on_disconnected_callback()
        
        # 자동 재연결 시도
        self._attempt_reconnect()
    
    def _attempt_reconnect(self):
        """자동 재연결 시도"""
        if self.reconnect_attempts < self.max_reconnect_attempts:
            self.reconnect_attempts += 1
            logger.info(f"재연결 시도 {self.reconnect_attempts}/{self.max_reconnect_attempts}")
            
            time.sleep(self.reconnect_delay)
            self.connect()
        else:
            logger.error("최대 재연결 시도 횟수 초과")
    
    # ========== 콜백 등록 ==========
    
    def set_callbacks(self, on_connected: Callable = None, 
                     on_disconnected: Callable = None,
                     on_message: Callable = None):
        """콜백 함수 등록"""
        self.on_connected_callback = on_connected
        self.on_disconnected_callback = on_disconnected
        self.on_message_callback = on_message


# ========== 시뮬레이션용 하드웨어 클라이언트 ==========

class SimulatedHardwareClient:
    """
    실제 하드웨어가 없을 때 사용하는 시뮬레이션 클라이언트
    콘솔에 명령을 출력하고 가상의 응답을 생성
    """
    
    def __init__(self):
        self.connected = True
        self.simulation_delay = 1.0  # 초
    
    def connect(self):
        print("🔧 [시뮬레이션] 하드웨어 연결됨")
        return True
    
    def disconnect(self):
        print("🔧 [시뮬레이션] 하드웨어 연결 해제")
        self.connected = False
    
    def send_command(self, command_type: str, data: Dict) -> bool:
        """시뮬레이션 명령 전송"""
        print(f"\n🤖 [하드웨어 명령] {command_type}")
        print(f"📋 데이터: {json.dumps(data, ensure_ascii=False, indent=2)}")
        
        # 명령별 시뮬레이션 처리
        if command_type == "VEHICLE_ENTRY":
            self._simulate_entry(data)
        elif command_type == "VEHICLE_EXIT":
            self._simulate_exit(data)
        
        return True
    
    def _simulate_entry(self, data):
        """입차 시뮬레이션"""
        vehicle_id = data.get('vehicle_id')
        path = data.get('path', [])
        target_position = data.get('target_position')
        
        print(f"🚗 {vehicle_id} 입차 시작")
        print(f"📍 경로: {' → '.join(map(str, path))}")
        print(f"🎯 목표 위치: {target_position}")
        
        # 이동 시뮬레이션
        for i, pos in enumerate(path):
            time.sleep(self.simulation_delay)
            print(f"   📍 현재 위치: {pos} ({i+1}/{len(path)})")
        
        print(f"✅ {vehicle_id} 입차 완료")
    
    def _simulate_exit(self, data):
        """출차 시뮬레이션"""
        vehicle_id = data.get('vehicle_id')
        steps = data.get('steps', [])
        
        print(f"🚗 {vehicle_id} 출차 시작")
        
        for i, step in enumerate(steps):
            action = step.get('action')
            step_vehicle = step.get('vehicle_id')
            path = step.get('path', [])
            
            if action == 'reposition':
                print(f"🔄 재배치: {step_vehicle}")
            else:
                print(f"🚪 출차: {step_vehicle}")
            
            print(f"📍 경로: {' → '.join(map(str, path))}")
            
            # 이동 시뮬레이션
            for pos in path:
                time.sleep(self.simulation_delay * 0.5)  # 빠른 시뮬레이션
                print(f"   📍 위치: {pos}")
        
        print(f"✅ {vehicle_id} 출차 완료")
    
    # HardwareClient와 동일한 인터페이스
    def send_vehicle_entry_command(self, vehicle_id: str, path: List[tuple], 
                                 target_position: tuple) -> bool:
        return self.send_command("VEHICLE_ENTRY", {
            "vehicle_id": vehicle_id,
            "path": path,
            "target_position": target_position
        })
    
    def send_vehicle_exit_command(self, vehicle_id: str, steps: List[Dict]) -> bool:
        return self.send_command("VEHICLE_EXIT", {
            "vehicle_id": vehicle_id,
            "steps": steps
        })
    
    def send_emergency_stop(self) -> bool:
        print("🚨 [하드웨어] 비상 정지!")
        return True
    
    def send_reset_command(self) -> bool:
        print("🔄 [하드웨어] 시스템 리셋")
        return True