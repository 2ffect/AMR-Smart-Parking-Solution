<template>
  <div class="parking-grid">
    <div
      v-for="car in store.cars"
      :key="car.car_number"
      @click="store.selectCar(car)"
      class="parking-cell"
      :class="car.status === '입차' ? 'entered' : 'exited'"
    >
      {{ car.car_number }}<br />
      <span class="status">{{ car.status }}</span>
    </div>
  </div>
</template>

<script setup>
import { useParkingStore } from '@/stores/parkingStore'
import '@/assets/ParkingGrid.css'

const store = useParkingStore()
</script>
