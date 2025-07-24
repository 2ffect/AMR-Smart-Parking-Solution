<template>
  <div class="car-card-list">
    <div
      v-for="car in parkedCars"
      :key="car.car_number"
      class="car-card"
      @click="store.selectCar(car)"
    >
      <h3 class="car-title">🚗 {{ car.car_number }}</h3>
      <p><strong>차종:</strong> {{ car.car_type }}</p>
      <p><strong>주차칸:</strong> {{ car.spot }} 번</p>
      <button
        @click.stop="exitCar(car.car_number)"
        class="exit-button"
      >출차</button>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import axios from 'axios'
import '../assets/CarCardList.css'

const store = useParkingStore()
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'

const parkedCars = computed(() =>
  store.cars.filter(car => car.status === '입차')
)

const exitCar = async (car_number) => {
  try {
    await axios.post(`${API_BASE_URL}/parking/exit/`, { car_number })
    store.appendLog(`출차 요청 완료: ${car_number}`)
    await store.fetchCars(API_BASE_URL)
  } catch (err) {
    store.appendLog(`출차 요청 실패: ${err.message}`)
  }
}
</script>

<style src="../assets/CarCardList.css"></style>
