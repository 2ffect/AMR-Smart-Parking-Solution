<template>
  <div>
    <h2>주차 현황</h2>
    <ul>
      <li v-for="car in store.cars" :key="car.car_number">
        {{ car.car_number }} - {{ car.spot }} 번 주차칸 {{ car.status ? '입차' : '출차' }}
        <button v-if="car.status" @click="exitCar(car.car_number)">출차</button>
      </li>
    </ul>
    <hr />
    <h3> 실시간 로그</h3>
    <pre v-for="(log, idx) in store.logs" :key="idx">{{ log }}</pre>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import axios from 'axios'

const store = useParkingStore()

const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
const WS_BASE_URL = 'ws://i13a207.p.ssafy.io:8000/ws/parking/'

onMounted(() => {
  store.fetchCars(API_BASE_URL)

  const ws = new WebSocket(WS_BASE_URL)

  ws.onopen = () => {
    store.appendLog('웹소켓 연결 성공')
  }

  ws.onmessage = (e) => {
    try {
      const data = JSON.parse(e.data)
      if (data.message) {
        store.appendLog(data.message)
      } else {
        store.appendLog(`수신 데이터: ${e.data}`)
      }
    } catch (err) {
      store.appendLog(`JSON 파싱 실패: ${e.data}`)
    }

    store.fetchCars(API_BASE_URL)
  }

  ws.onclose = () => {
    store.appendLog('웹소켓 연결 종료됨')
  }

  ws.onerror = (err) => {
    store.appendLog(`웹소켓 오류: ${err.message}`)
  }
})

const exitCar = async (car_number) => {
  try {
    await axios.post(`${API_BASE_URL}/parking/exit/`, {
      car_number
    })
    store.appendLog(`출차 요청 완료: ${car_number}`)
    await store.fetchCars(API_BASE_URL)
  } catch (err) {
    store.appendLog(`출차 요청 실패: ${err.message}`)
  }
}
</script>
