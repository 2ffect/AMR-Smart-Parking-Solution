<!-- SelectedCarBox.vue -->
<template>
  <div v-if="store.selectedCar" class="selected-car-box">
    <div class="box-title">선택된 차량 정보</div>
    <div class="car-detail">
      <div><strong>차량번호:</strong> {{ store.selectedCar.car_number }}</div>
      <div><strong>입차시간:</strong> {{ store.selectedCar.entry_time }}</div>
      <div><strong>주차위치:</strong> {{ store.selectedCar.spot_code }}</div>
    </div>
    <div class="button-group">
      <button class="btn move" @click="showMoveTargets = !showMoveTargets">⚙️ 주차면 이동</button>
      <button class="btn exit" @click="exitCar">🚗 출차 요청</button>
    </div>

    <!-- 주차면 이동 선택 영역 -->
    <div v-if="showMoveTargets" class="move-target-container">
      <div class="move-title">이동할 주차면을 선택하세요:</div>
      <div class="move-target-grid">
        <div
          v-for="spot in store.spots"
          :key="spot.id"
          :class="[
            'move-target-item',
            spot.id === store.selectedCar.spot ? 'current-spot'
              : spot.occupied ? 'occupied-spot'
              : 'available-spot'
          ]"
          @click="handleMoveClick(spot)"
        >
          {{ spot.spot_code }}
        </div>
      </div>
    </div>
  </div>

  <div v-else class="no-car-selected">
    🚘 차량을 선택해주세요
  </div>
</template>


<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useParkingStore } from '@/stores/parkingStore'

const store = useParkingStore()
const showMoveTargets = ref(false)
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

// 출차 요청
const exitCar = async () => {
  try {
    // const res = await axios.post(`${API_BASE_URL}/parking/exit`, {
    //   car_number: store.selectedCar.car_number,
    //   spot: store.selectedCar.spot_id
    // })
    
    const spotId =
      store.selectedCar?.spot_id ??
      store.spots.find(
        s =>
          s.id === store.selectedCar?.spot_id ||
          s.spot_code === (store.selectedCar?.spot_code || store.selectedCar?.spot)
      )?.id

    const res = await axios.post(`${API_BASE_URL}/parking/exit`, {
      car_number: store.selectedCar.car_number,
      spot_id: spotId,
    })

    if (res.data.success) {
      alert('출차 요청 성공')
      store.fetchCars()
      store.fetchSpots()
      store.fetchLogs()
      store.selectCar(null)
    } else alert(`출차 실패: ${res.data.error || '알 수 없음'}`)
  } catch (err) {
    console.error('[출차 요청 실패]', err)
    alert('출차 요청 실패: 서버에 연결할 수 없습니다.')
  }
}

// 이동 클릭 핸들러
const handleMoveClick = (spot) => {
  if (spot.id === store.selectedCar.spot || spot.occupied) return
  moveCar(spot.id)
}

// 주차면 이동
const moveCar = async (targetSpot) => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/move`, {
      car_number: store.selectedCar.car_number,
      current_spot: store.selectedCar.spot,
      target_spot: targetSpot
    })
    alert(`이동 요청 전송 완료 → ${targetSpot}`)
    showMoveTargets.value = false
    store.fetchCars()
    store.fetchSpots()
    store.fetchLogs()
  } catch (err) {
    console.error('[이동 요청 실패]', err)
    alert('이동 요청 실패')
  }
}
</script>

<style scoped>
.selected-car-box {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #dee2e6;
}

.box-title {
  font-size: 18px;
  font-weight: bold;
  margin-bottom: 12px;
}

.car-detail {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-size: 15px;
  margin-bottom: 20px;
}

.button-group {
  display: flex;
  gap: 12px;
}

.btn {
  padding: 10px 16px;
  border-radius: 6px;
  border: none;
  color: white;
  font-weight: bold;
  cursor: pointer;
  font-size: 14px;
}

.btn.move {
  background: #228be6;
}

.btn.exit {
  background: #fa5252;
}

.no-car-selected {
  background: white;
  border-radius: 12px;
  padding: 20px;
  border: 1px solid #dee2e6;
  margin-top: 24px;
  font-style: italic;
  color: #868e96;
  font-size: 14px;
}

.move-target-container {
  margin-top: 20px;
  background: #f1f3f5;
  border-radius: 8px;
  padding: 12px;
}

.move-title {
  font-weight: bold;
  margin-bottom: 8px;
  font-size: 14px;
}

.move-target-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.move-target-item {
  padding: 10px 0;
  border-radius: 6px;
  text-align: center;
  font-weight: bold;
  min-height: 40px;
  transition: background 0.2s ease;
  color: white;
  cursor: pointer;
}

.available-spot {
  background-color: #40c057;
}
.available-spot:hover {
  background-color: #2f9e44;
}

.occupied-spot {
  background-color: #868e96;
  cursor: not-allowed;
}

.current-spot {
  background-color: #fa5252;
  cursor: default;
}
</style>
