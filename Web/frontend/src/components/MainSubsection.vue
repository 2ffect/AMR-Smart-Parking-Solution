<!-- src/components/MainSubsection.vue -->
<template>
  <section class="main">
    <!-- 신규 차량 알림 -->
    <div v-if="showAlert" class="alert-box">{{ alertMessage }}</div>

    <div class="card">
      <div class="card-head">
        <div class="title">주차장 평면도</div>
        <div class="legend">
          <span class="dot red"></span>주차중
          <span class="dot green"></span>빈자리
        </div>
      </div>

      <!-- 주차장 평면도 -->
      <div class="parking-grid">
        <div
          v-for="spot in store.spots"
          :key="spot.id"
          class="cell"
          :class="spot.occupied ? 'occupied' : 'empty'"
          @click="spot.occupied && spot.car ? store.selectCar(spot.car) : store.selectCar(null)"
        >
          <template v-if="spot.occupied && spot.car">
            <div class="car">{{ spot.car.car_number }}</div>
            <div class="time">
              입차 :
              {{ spot.car.entry_date }} / 
              {{ spot.car.entry_hhmm }}
            </div>
          </template>
          <template v-else>
            <div class="code">{{ spot.spot_code }}</div>
          </template>
        </div>
      </div>
    </div>

    <!-- 선택 차량 영역 -->
    <SelectedCarBox />
  </section>
</template>


<script setup>
import { onMounted, ref } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'
import { io } from 'socket.io-client'

const store = useParkingStore()
const alertMessage = ref('')
const showAlert = ref(false)

const socket = io('http://i13a207.p.ssafy.io:8000', {
  transports: ['websocket']
})

// const socket = io('http://localhost:8000', {
//   transports: ['websocket']
// })

onMounted(async () => {
  socket.on('connect', () => console.log('[SocketIO] 연결됨'))

  socket.on('new_car_detected', async (car) => {
    await store.fetchCars()
    await store.fetchSpots()
    await store.fetchLogs()

    const normalized =
      store.cars.find(c => c.car_number === car.car_number) || {
        car_number: car.car_number,
        entry_time: car.entry_time,
        spot_code: car.spot,
        spot_id: store.spots.find(s => s.spot_code === car.spot)?.id,
        spot: car.spot,
      }

    store.selectCar(normalized)

    alertMessage.value = `📢 차량 ${normalized.car_number} 자동 입차 완료 (${normalized.spot_code || normalized.spot || '미지정'})`
    showAlert.value = true

    setTimeout(() => (showAlert.value = false), 10000)
  })

  socket.on('connect_error', (err) => console.error('[SocketIO] 연결 오류', err))
})

</script>

<style scoped>
.main { display: flex; flex-direction: column; gap: 14px; }

.card {
  background: #fff; border: 1px solid #e9ecef;
  border-radius: 12px; padding: 14px;
}

.card-head {
  display: flex; align-items: center; justify-content: space-between;
  margin-bottom: 10px;
}
.title { font-weight: 700; font-size: 15px; }
.legend { display: flex; align-items: center; gap: 12px; color:#868e96; font-size: 12px; }
.dot { width:10px; height:10px; border-radius:50%; display:inline-block; margin-right:4px; }
.dot.red { background:#fa5252; }
.dot.green { background:#40c057; }

.parking-grid {
  display:grid;
   grid-template-columns: repeat(3, 1fr);
  gap:12px;
  max-width:780px;
  margin:8px auto 0;
}

.cell {
  border-radius: 12px;
  border: 1px solid #e9ecef;
  padding: 10px;
  aspect-ratio: 2.8 / 1; 
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  user-select: none; transition: transform .05s ease;
}
.cell:hover { transform: translateY(-1px); }

.cell.empty { background: #38d9a9; color:#fff; }
.cell.occupied { background: #fa5252; color:#fff; }

.code { font-weight: 700; font-size: 18px; letter-spacing: .3px; }
.car { font-weight: 700; font-size: 16px; }
.time { font-size: 12px; opacity: .9; margin-top: 2px; }

.alert-box {
  background: #e7f5ff; border: 1px solid #d0ebff; color:#1864ab;
  padding: 10px 12px; border-radius: 10px; font-size: 13px;
}

@media (max-width: 1120px) {
  .parking-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .parking-grid { grid-template-columns: 1fr; }
}

.time {
  font-size: 12px;
  opacity: .9;
  margin-top: 2px;
  line-height: 1.2;
  white-space: pre-line; /* 줄바꿈 적용 */
}

</style>