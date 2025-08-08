<<<<<<< HEAD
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
          <span class="dot purple"></span>로봇위치
          <span class="legend-current">
            로봇 현재 위치: <strong>{{ store.robotSpotCode ? store.robotSpotCode : '—' }}</strong>
          </span>
        
          <!-- 로봇 위치 임시 테스트 버튼 (개발용) -->
          <!-- <button class="test-btn" @click="testSetRobot">로봇 위치 렌더링</button> -->
          <button class="test-btn ghost" @click="testClearRobot">해제</button>
        
        </div>
      </div>

      <!-- 주차장 평면도 -->
=======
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
>>>>>>> a7cc522 (update:폴더수정)
      <div class="parking-grid">

        <!-- <div
          v-for="spot in store.spots"
          :key="spot.id"
<<<<<<< HEAD
          class="cell"
          :class="spot.occupied ? 'occupied' : 'empty'"
          @click="spot.occupied && spot.car ? store.selectCar(spot.car) : store.selectCar(null)"
        > -->

        <!-- 로봇 위치 테스트용 -->
        <div
          v-for="spot in store.spots"
          :key="spot.id"
          class="cell"
          :class="spot.robot_present ? 'robot' : (spot.occupied ? 'occupied' : 'empty')"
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
=======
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
>>>>>>> a7cc522 (update:폴더수정)
          </template>
        </div>
      </div>
    </div>

<<<<<<< HEAD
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


// // 개발용 임시 버튼 동작
// const testSetRobot = () => {
// // 원하는 스팟코드로 바꿔서 테스트 가능 (A1~C3)
//   store.setRobotByCode('A1')
// }
const testClearRobot = () => {
  store.setRobotByCode(null)
}

const socket = io('http://i13a207.p.ssafy.io:8000', {
  transports: ['websocket']
})

// const socket = io('http://localhost:8000', {
//   transports: ['websocket']
// })

onMounted(async () => {
  socket.on('connect', () => console.log('[SocketIO] 연결됨'))

  // ① 로봇 위치 이벤트 수신: { x, y, spot_code } 형식
  socket.on('robot_position', (payload) => {
    console.log('[SocketIO] robot_position', payload)
    // spot_code === null 이면 스팟 밖 → 보라 제거
    store.setRobotByCode(payload?.spot_code || null)
  })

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
<<<<<<< HEAD
</style>
=======
    <!-- 선택된 차량 정보 -->
    <SelectedCarBox />
  </div>
</template>

<script setup>
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'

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
>>>>>>> a7cc522 (update:폴더수정)
=======

.time {
  font-size: 12px;
  opacity: .9;
  margin-top: 2px;
  line-height: 1.2;
  white-space: pre-line; /* 줄바꿈 적용 */
}

<<<<<<< HEAD
</style>
>>>>>>> a857aff (현재 시간 추가 및 입차 시간 디테일)
=======


/* 로봇버튼 테스트용 */
.dot.purple { background:#8e44ad; }
.legend-current { margin-left: 8px; color:#495057; }
.legend-current strong { margin-left: 4px; color:#8e44ad; }

/* 임시 테스트 버튼 */
.test-btn {
  margin-left: 8px; padding: 4px 8px; border-radius: 6px;
  border: 1px solid #ced4da; background:#fff; color:#495057; font-size:12px; cursor:pointer;
}
.test-btn.ghost { background:#f8f9fa; }

/* 로봇 오버레이 최우선 */
.cell.robot {
  background: #8e44ad;  /* 보라 */
  color: #fff;
  box-shadow: inset 0 0 0 3px rgba(142, 68, 173, 0.25);
  /* 선택: 살짝 펄스 효과 주고 싶으면 아래 주석 해제
  animation: robotPulse 1.4s ease-in-out infinite;
  */
}

/* 선택: 로봇 하이라이트 애니메이션 */
@keyframes robotPulse {
  0%   { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
  50%  { box-shadow: inset 0 0 0 6px rgba(142, 68, 173, 0.12); }
  100% { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
}
</style>
>>>>>>> d76c348 (로봇 현재 위치 테스트 front)
