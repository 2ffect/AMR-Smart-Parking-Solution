<!-- SelectedCarBox.vue -->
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
      <button class="btn move" @click="moveCar">⚙️ 주차면 이동</button>
      <button class="btn exit" @click="exitCar">🚗 출차 요청</button>
    </div>
  </div>
  <div v-else class="no-car-selected">
    🚘 차량을 선택해주세요
  </div>
</template>

<script setup>
import { useParkingStore } from '@/stores/parkingStore'
import axios from 'axios'

const store = useParkingStore()

</script>

<style scoped>
/* 기존 selected-car-box 스타일 그대로 복사 */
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
