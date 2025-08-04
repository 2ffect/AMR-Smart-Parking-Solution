<template>
  <div v-if="store.selectedCar" class="selected-car-box">
    <div class="box-title">선택된 차량 정보</div>
    <div class="car-detail">
      <div><strong>차량번호:</strong> {{ store.selectedCar.car_number }}</div>
      <div><strong>차종:</strong> {{ store.selectedCar.car_type }}</div>
      <div><strong>입차시간:</strong> {{ store.selectedCar.entry_time }}</div>
      <div><strong>주차위치:</strong> {{ store.selectedCar.spot }}</div>
    </div>

    <div class="button-group">
      <button class="btn move" @click="showMoveTargets = !showMoveTargets">⚙️ 주차면 이동</button>
      <button class="btn exit" @click="exitCar">🚗 출차 요청</button>
    </div>

    <!-- 🔽 주차면 이동 선택 영역 -->
    <div v-if="showMoveTargets" class="move-target-container">
      <div class="move-title">이동할 주차면을 선택하세요:</div>
      <div class="move-target-grid">
        <div
          v-for="spot in emptySpots"
          :key="spot.id"
          class="move-target-item"
          @click="moveCar(spot.id)"
        >
          {{ spot.id }}
        </div>
      </div>
    </div>
  </div>

  <div v-else class="no-car-selected">
    🚘 차량을 선택해주세요
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import axios from 'axios'
import { useParkingStore } from '@/stores/parkingStore'

const store = useParkingStore()
const showMoveTargets = ref(false)

const emptySpots = computed(() =>
  store.spots.filter(s => !s.occupied && s.id !== store.selectedCar.spot)
)

const API_BASE_URL = 'http://localhost:8000'

// 🚗 출차 요청
const exitCar = async () => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/exit`, {
      car_number: store.selectedCar.car_number,
      spot: store.selectedCar.spot
    })
    console.log('[출차 응답]', res.data)
    alert('출차 요청이 전송되었습니다.')
  } catch (err) {
    console.error('[출차 요청 실패]', err)
    alert('출차 요청 실패')
  }
}

// ⚙️ 주차면 이동
const moveCar = async (targetSpot) => {
  try {
    const res = await axios.post(`${API_BASE_URL}/parking/move`, {
      car_number: store.selectedCar.car_number,
      current_spot: store.selectedCar.spot,
      target_spot: targetSpot
    })
    console.log('[이동 응답]', res.data)
    alert(`이동 요청 전송 완료 → ${targetSpot}`)
    showMoveTargets.value = false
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

/* 🔽 이동 대상 선택 영역 스타일 */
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
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.move-target-item {
  background: #40c057;
  color: white;
  padding: 6px 12px;
  border-radius: 6px;
  cursor: pointer;
  font-weight: bold;
  min-width: 50px;
  text-align: center;
  transition: background 0.2s ease;
}

.move-target-item:hover {
  background: #2f9e44;
}
</style>
