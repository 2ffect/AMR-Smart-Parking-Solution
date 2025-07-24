<template>
  <div class="dashboard-container">
    <SidebarInfo class="sidebar" />

    <div class="main-content">
      <h2 class="title">🅿️ 주차장 평면도</h2>

      <ParkingGrid />

      <SelectedCarInfo class="section-spacer" />

      <CarCardList class="section-spacer" />

      <hr class="divider" />
      <h3 class="log-title">실시간 로그</h3>
      <pre v-for="(log, idx) in store.logs" :key="idx">{{ log }}</pre>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import ParkingGrid from './ParkingGrid.vue'
import CarCardList from './CarCardList.vue'
import SidebarInfo from './SidebarInfo.vue'
import SelectedCarInfo from './SelectedCarInfo.vue'
import '../assets/ParkingDashboard.css'

const store = useParkingStore()
const API_BASE_URL = 'http://i13a207.p.ssafy.io:8000'
const WS_BASE_URL = 'ws://i13a207.p.ssafy.io:8000/ws/parking/'

onMounted(() => {
  store.fetchCars(API_BASE_URL)
  store.fetchSpots(API_BASE_URL)

  const ws = new WebSocket(WS_BASE_URL)

  ws.onopen = () => store.appendLog('웹소켓 연결 성공')
  ws.onmessage = (e) => {
    try {
      const data = JSON.parse(e.data)
      store.appendLog(data.message ?? `수신 데이터: ${e.data}`)
    } catch {
      store.appendLog(`JSON 파싱 실패: ${e.data}`)
    }
    store.fetchCars(API_BASE_URL)
  }
  ws.onclose = () => store.appendLog('웹소켓 연결 종료됨')
  ws.onerror = (err) => store.appendLog(`웹소켓 오류: ${err.message}`)
})
</script>

<style src="../assets/ParkingDashboard.css"></style>
