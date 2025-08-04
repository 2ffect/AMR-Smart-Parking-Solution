<!-- MainSubsection.vue -->
<template>
  <div class="main-subsection">
    <!-- 신규 차량 감지 알림 -->
    <div v-if="showAlert" class="alert-box">{{ alertMessage }}</div>

    <!-- 주차장 평면도 -->
    <div class="parking-section">
      <div class="parking-title">주차장 평면도</div>
      <div class="legend">
        <div><span class="legend-box red"></span> 주차중</div>
        <div><span class="legend-box green"></span> 빈자리</div>
      </div>
      <div class="parking-grid">
        <div
          v-for="spot in store.spots"
          :key="spot.id"
          :class="['parking-cell', spot.occupied ? 'occupied' : 'empty']"
          @click="handleSelect(spot)"
        >
          <template v-if="spot.occupied && spot.car">
            <div class="car-number">{{ spot.car.car_number }}</div>
            <div class="car-type">{{ spot.car.car_type }}</div>
            <div class="entry-time">{{ spot.car.entry_time }}</div>
          </template>
          <template v-else>
            <div class="spot-id">{{ spot.id }}</div>
          </template>
        </div>
      </div>
    </div>

    <!-- 선택된 차량 정보 -->
    <SelectedCarBox />
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'
import { io } from 'socket.io-client'
import axios from 'axios'

const store = useParkingStore()
const alertMessage = ref('')
const showAlert = ref(false)
const socket = io('http://i13a207.p.ssafy.io:8000', {
  transports: ['websocket'],
})

const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

async function handleSelect(spot) {
  if (spot.occupied && spot.car) {
    // 이미 주차된 차량 선택
    store.selectCar(spot.car)
  } else if (!spot.occupied && store.selectedCar) {
    // 빈 자리이고 선택된 차량이 있을 때 → 서버에 주차 요청
    try {
      const res = await axios.post(`${API_BASE_URL}/parking/assign`, {
        car_number: store.selectedCar.car_number,
        spot_code: spot.id,
      })
      console.log('[주차 요청 성공]', res.data)

      store.appendLog(`🚗 ${store.selectedCar.car_number} → ${spot.id} 주차됨`)
      store.selectCar(null)
      await store.fetchCars()
      await store.fetchSpots()
    } catch (err) {
      console.error('[주차 요청 실패]', err)
      store.appendLog('🚫 주차 실패')
    }
  } else {
    // 빈자리지만 선택된 차량이 없거나, 기타 경우
    store.selectCar(null)
  }
}

onMounted(() => {
  socket.on('connect', () => {
    console.log('[SocketIO] 연결됨')
  })

  socket.on('new_car_detected', (car) => {
    console.log('[SocketIO] 신규 차량 감지:', car)

    store.selectCar(car)
    alertMessage.value = `📢 신규 차량 감지: ${car.car_number} - 주차 구역을 선택하세요`
    showAlert.value = true
    store.fetchCars()
    store.fetchSpots()

    setTimeout(() => {
      showAlert.value = false
    }, 10000)
  })

  socket.on('connect_error', (err) => {
    console.error('[SocketIO] 연결 오류]', err)
  })
})
</script>


<style scoped>
.main-subsection {
  flex: 1;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.alert-box {
  background: #fff3bf;
  color: #795548;
  padding: 10px 16px;
  border: 1px solid #ffe066;
  border-radius: 8px;
  font-weight: bold;
  font-size: 15px;
  margin-bottom: 16px;
  animation: fadeInOut 4s ease;
}

@keyframes fadeInOut {
  0% { opacity: 0; transform: translateY(-10px); }
  10% { opacity: 1; transform: translateY(0); }
  90% { opacity: 1; }
  100% { opacity: 0; transform: translateY(-10px); }
}

.parking-section {
  background: white;
  border-radius: 12px;
  padding: 24px;
  border: 1px solid #dee2e6;
}

.parking-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 16px;
}

.legend {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
  font-size: 12px;
  margin-bottom: 12px;
}

.legend-box {
  display: inline-block;
  width: 12px;
  height: 12px;
  margin-right: 4px;
  border-radius: 2px;
}

.legend-box.red { background: #fa5252; }
.legend-box.green { background: #40c057; }

.parking-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.parking-cell {
  height: 100px;
  border-radius: 8px;
  border: 1px solid #ccc;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  text-align: center;
  font-weight: 600;
  cursor: pointer;
}

.occupied {
  background: #fa5252;
  color: white;
}

.empty {
  background: #40c057;
  color: white;
}

.car-number {
  font-size: 15px;
}
.car-type {
  font-size: 12px;
}
.entry-time {
  font-size: 11px;
}
.spot-id {
  font-size: 16px;
}
</style>
