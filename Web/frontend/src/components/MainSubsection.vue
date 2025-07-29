// MainSubsection.vue - 중앙 주차장 평면도 및 선택 차량 정보
<template>
  <div class="main-subsection">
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
          <template v-if="spot.occupied">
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
    <div v-if="store.selectedCar" class="selected-car-box">
      <div class="box-title">선택된 차량 정보</div>
      <div class="car-detail">
        <div><strong>차량번호:</strong> {{ store.selectedCar.car_number }}</div>
        <div><strong>차종:</strong> {{ store.selectedCar.car_type }}</div>
        <div><strong>입차시간:</strong> {{ store.selectedCar.entry_time }}</div>
        <div><strong>주차위치:</strong> {{ store.selectedCar.spot }}</div>
      </div>
      <div class="button-group">
        <button class="btn move">⚙️ 주차면 이동</button>
        <button class="btn exit">🚗 출차 요청</button>
      </div>
    </div>

    <div v-else class="no-car-selected">
      🚘 차량을 선택해주세요
    </div>
    
  </div>
</template>

<script setup>
import { useParkingStore } from '@/stores/parkingStore'
const store = useParkingStore()

function handleSelect(spot) {
  store.selectCar(spot.car ?? null)
}
</script>

<style scoped>
.main-subsection {
  flex: 1;
  padding: 24px;
  display: flex;
  flex-direction: column;
  gap: 32px;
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
  grid-template-columns: repeat(4, 1fr);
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

</style>
