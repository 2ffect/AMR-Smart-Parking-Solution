<template>
  <div class="selected-car-info" v-if="car">
    <h3 class="info-title">선택된 차량 정보</h3>
    <p><strong>차량번호:</strong> {{ car.car_number }}</p>
    <p><strong>차종:</strong> {{ car.car_type }}</p>
    <p><strong>주차위치:</strong> {{ car.spot }}번</p>
    <p><strong>입차시간:</strong> {{ car.entry_time }}</p>

    <div class="action-buttons">
      <button class="move-button">이동</button>
      <button class="exit-button">출차</button>
    </div>
  </div>
</template>

<script setup>
import { useParkingStore } from '@/stores/parkingStore'
import '@/assets/SelectedCarInfo.css'

const store = useParkingStore()
const car = store.selectedCar
</script>
