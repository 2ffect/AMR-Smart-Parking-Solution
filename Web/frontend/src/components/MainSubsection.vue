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
        </div>
      </div>

      <!-- 주차장 평면도 -->
      <div class="parking-grid">
        <div
          v-for="item in orderedItems"
          :key="item.key || item.code"
          class="cell"
          :class="{
            // 가상 칸
            entry: item.kind==='entry',
            exit:  item.kind==='exit',
            blank: item.kind==='blank',

            // 일반 스팟 상태
            occupied: item.kind==='spot' && (
              (item.spot && item.spot.occupied && !item.spot.robot_present) ||
              (!!store.movingCar && store.robotSpotCode === item.code)
            ),
            empty: item.kind==='spot' && (
              (!item.spot || !item.spot.occupied) &&
              !item.spot?.robot_present &&
              !(!!store.movingCar && store.robotSpotCode === item.code)
            ),

            // 로봇 표시 (ENTRY/EXIT 포함)
            robot:
              (item.kind==='spot'  && item.spot && item.spot.robot_present) ||
              (item.kind==='entry' && store.robotSpotCode === 'ENTRY')      ||
              (item.kind==='exit'  && store.robotSpotCode === 'EXIT')
          }"
          @click="handleCellClick(item)"
        >
          <!-- 스팟 셀 -->
          <template v-if="item.kind==='spot'">
            <template v-if="(item.spot && item.spot.occupied && item.spot.car)
                            || (store.movingCar && store.robotSpotCode === item.code)">
              <div class="car">
                {{ (item.spot?.car?.car_number) || store.movingCar?.car_number }}
              </div>
              <div class="time">
                입차 :
                {{ item.spot?.car?.entry_date || (store.movingCar ? '—' : '') }} /
                {{ item.spot?.car?.entry_hhmm || (store.movingCar ? '이동중' : '') }}
              </div>
            </template>

            <template v-else>
              <div class="code">{{ item.code }}</div>
            </template>
          </template>

          <!-- ENTRY/EXIT 라벨 -->
          <template v-else-if="item.kind==='entry'">
            <div class="code">ENTRY</div>
            <div v-if="store.movingCar && store.robotSpotCode === 'ENTRY'" class="car moving">
              {{ store.movingCar.car_number }}
            </div>
          </template>
          <template v-else-if="item.kind==='exit'">
            <div class="code">EXIT</div>
            <div v-if="store.movingCar && store.robotSpotCode === 'EXIT'" class="car moving">
              {{ store.movingCar.car_number }}
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- 선택 차량 영역 -->
    <SelectedCarBox />
  </section>
</template>

<script setup>
import { onMounted, onUnmounted, ref, computed } from 'vue'
import { useParkingStore } from '@/stores/parkingStore'
import SelectedCarBox from './SelectedCarBox.vue'
import { io } from 'socket.io-client'

const store = useParkingStore()
const alertMessage = ref('')
const showAlert = ref(false)

const socket = io('http://i13a207.p.ssafy.io:8000', {
  transports: ['websocket']
})

onMounted(async () => {
  // 초기 데이터
  await store.fetchCars()
  await store.fetchSpots()
  await store.fetchLogs()
  await store.fetchRobot()       // 1회 보정
  store.startRobotPolling()      // 소켓 백업용 폴링

  // 로봇 위치 이벤트 수신: { x, y, spot_code }
  socket.on('robot_position', (payload) => {
    console.log('[SocketIO] 로봇 위치', payload)
    store.setRobotByCode(payload?.spot_code || null)
  })

  // 입차 플랜 생성 → 이동 시작
  socket.on('plan_created', (p) => {
    if (p?.mode === 'entry' && p?.car_number && p?.spot_code) {
      store.startMovingCar({ car_number: p.car_number, target: p.spot_code })
    }
  })

  // 도착 커밋 → 이동 종료 후 최신 상태 동기화
  socket.on('entry_committed', async (p) => {
    if (store.movingCar && p?.car_number === store.movingCar.car_number) {
      store.finishMovingCar()
      await store.fetchCars()
      await store.fetchSpots()
      await store.fetchLogs()
      await store.fetchRobot()
    }
  })

  // 기존 이벤트 (이동 연출 중인 동일 차량이면 스킵)
  socket.on('new_car_detected', async (car) => {
    if (store.movingCar && store.movingCar.car_number === car?.car_number) return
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

onUnmounted(() => {
  store.stopRobotPolling()
  store.fetchRobot()

})
// 렌더링 배치 하드코딩
const layoutRows = [
  ['ENTRY', 'A1', 'A2', 'A3'],
  ['BLANK', 'B1', 'B2', 'B3'],
  ['EXIT',  'C1', 'C2', 'C3'],
]

const spotByCode = computed(() => {
  const m = {}
  for (const s of (store.spots || [])) m[s.spot_code] = s
  return m
})

// ENTRY/EXIT/BLANK 포함한 렌더용 아이템 배열
const orderedItems = computed(() =>
  layoutRows.flat().map(code => {
    if (code === 'BLANK') return { kind: 'blank', key: 'blank-' + Math.random() }
    if (code === 'ENTRY') return { kind: 'entry', code: 'ENTRY' }
    if (code === 'EXIT')  return { kind: 'exit',  code: 'EXIT' }
    return { kind: 'spot', code, spot: spotByCode.value[code] }
  })
)

const handleCellClick = (item) => {
  if (item.kind !== 'spot') return
  const s = item.spot
  if (!s) return
  s.occupied && s.car ? store.selectCar(s.car) : store.selectCar(null)
}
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
  grid-template-columns: repeat(4, 1fr);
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

.cell.entry, .cell.exit {
  background: #38d9a9;
  color: #fff;
}
.cell.blank {
  background: transparent;
  border-color: transparent;
  pointer-events: none;
}

.code { font-weight: 700; font-size: 18px; letter-spacing: .3px; }
.car { font-weight: 700; font-size: 16px; }
.car.moving { opacity: .95; font-weight: 800; }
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
  white-space: pre-line;
}

/* 로봇버튼 테스트용 */
.dot.purple { background:#8e44ad; }
.legend-current { margin-left: 8px; color:#495057; }
.legend-current strong { margin-left: 4px; color:#8e44ad; }

/* 로봇 오버레이 최우선 */
.cell.robot {
  background: #8e44ad;
  color: #fff;
  box-shadow: inset 0 0 0 3px rgba(142, 68, 173, 0.25);
}

/* 선택: 로봇 하이라이트 애니메이션 */
@keyframes robotPulse {
  0%   { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
  50%  { box-shadow: inset 0 0 0 6px rgba(142, 68, 173, 0.12); }
  100% { box-shadow: inset 0 0 0 0 rgba(142, 68, 173, 0.30); }
}
</style>
